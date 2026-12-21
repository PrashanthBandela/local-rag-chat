import os
from typing import Literal

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from llama_index.core import (
    VectorStoreIndex,
    Settings,
    Document,
)

from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding


# --------------------------------------------------
# Configuration
# --------------------------------------------------

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)


# --------------------------------------------------
# Ollama LLM
# --------------------------------------------------

Settings.llm = Ollama(
    model="qwen2.5:latest",
    base_url=OLLAMA_URL,
    request_timeout=300,
)


# --------------------------------------------------
# Ollama Embedding Model
# --------------------------------------------------

Settings.embed_model = OllamaEmbedding(
    model_name="nomic-embed-text:latest",
    base_url=OLLAMA_URL,
)


# --------------------------------------------------
# Documents
# --------------------------------------------------

documents = [
    Document(
        text="Ollama runs local large language models."
    ),

    Document(
        text="LlamaIndex helps build RAG applications."
    ),

    Document(
        text="RAG stands for Retrieval-Augmented Generation."
    ),

    Document(
        text=(
            "A vector database stores embeddings and allows "
            "semantic similarity search."
        )
    ),
]


# --------------------------------------------------
# Create in-memory RAG index
# --------------------------------------------------

print("Creating RAG index...")

index = VectorStoreIndex.from_documents(documents)

query_engine = index.as_query_engine(streaming=True)

print("RAG index created.")


# --------------------------------------------------
# FastAPI
# --------------------------------------------------

app = FastAPI(
    title="Local RAG Chat API",
    description="RAG using LlamaIndex, in-memory vectors and Ollama",
    version="1.0.0",
)


# --------------------------------------------------
# Static Chat UI
# --------------------------------------------------

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static",
)


@app.get("/")
def home():
    return FileResponse(
        "static/index.html"
    )


# --------------------------------------------------
# Request Model
# --------------------------------------------------

class ChatMessage(BaseModel):
    role: Literal["Client", "AI Assistant"]
    text: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = Field(default_factory=list)


# --------------------------------------------------
# Chat Endpoint
# --------------------------------------------------

@app.post("/chat")
def chat(request: ChatRequest):

    print(f"Question: {request.message}")

    context = ""
    if request.history:
        context = "Previous conversation:\n"
        for msg in request.history:
            context += f"{msg.role}: {msg.text}\n"
        context += "\nCurrent question:\n"

    response = query_engine.query(
        context + request.message
    )

    def stream_response():
        response_text = ""

        if hasattr(response, "response_gen") and response.response_gen is not None:
            for token in response.response_gen:
                text = str(token)
                response_text += text
                yield text
        else:
            response_text = str(response)
            yield response_text

        print(f"Answer: {response_text}")

    return StreamingResponse(
        stream_response(),
        media_type="text/plain; charset=utf-8",
    )


# --------------------------------------------------
# Health Check
# --------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "ok",
        "ollama": OLLAMA_URL,
    }