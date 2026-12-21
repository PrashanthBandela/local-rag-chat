# Local RAG Chat

A basic local RAG (Retrieval-Augmented Generation) chat app with streaming responses. Ask questions against a set of built-in sample documents — everything runs on your machine, no cloud required.

**Stack:** FastAPI · LlamaIndex · Ollama (`qwen2.5`, `nomic-embed-text`) · Python 3.14

![Python 3.14](https://img.shields.io/badge/Python-3.14-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Ollama](https://img.shields.io/badge/Models-Ollama-black)

## Prerequisites

- **Docker setup:** Docker Desktop (or Docker Engine) with Docker Compose v2, plus internet access on first startup to download the Ollama models.
- **Local setup:** Python 3.14 and [Ollama](https://ollama.com/download) installed and running. Pull `qwen2.5:latest` and `nomic-embed-text:latest` before starting the app.

> **Model quality and performance:** `qwen2.5` is the basic default model. A higher-end LLM may produce better results, but can use more system resources and slow response times. Performance depends on the model and its parameter values.

## Technologies and tools

| Technology or tool | Use |
| --- | --- |
| Python 3.14 and FastAPI | Application language and HTTP API. |
| LlamaIndex | Document indexing and retrieval-augmented generation. |
| Ollama (`qwen2.5`, `nomic-embed-text`) | Local answer generation and embeddings. |
| Docker and Docker Compose | Container builds and local service orchestration. |
| Uvicorn | ASGI application server. |
| HTML, CSS, and JavaScript | Browser chat interface. |
| Python script | Optional Ollama/LlamaIndex connectivity smoke test (`test_rag.py`). |

---

## 🏗️ Architecture

### 🐳 Docker Architecture

```mermaid
graph TD
    Browser["🌐 Browser\nhttp://localhost:8001"]

    subgraph Docker Network
        RAG["🐍 RAG App\nFastAPI · LlamaIndex\n:8000 (internal)"]
        Ollama["🦙 Ollama\nqwen2.5 · nomic-embed-text\n:11434 (internal)"]
        Init["⚙️ ollama-init\nPulls models on first start\n(exits after)"]

        subgraph Volumes
            OllamaVol[("ollama_data\nLLM models")]
        end
    end

    Browser -->|"HTTP :8001"| RAG
    RAG -->|"Embed · Query LLM"| Ollama
    Init -->|"ollama pull"| Ollama
    Ollama --- OllamaVol
```

---

### 💻 Local Architecture

```mermaid
graph TD
    Browser["🌐 Browser\nhttp://localhost:8000"]

    subgraph Your Machine
        RAG["🐍 RAG App\nFastAPI · LlamaIndex\nlocalhost:8000"]
        Ollama["🦙 Ollama\nqwen2.5 · nomic-embed-text\nlocalhost:11434"]

        subgraph Storage
            Models["📂 ~/.ollama/\nLLM models on disk"]
            Memory["💾 In-memory\nvector index"]
        end
    end

    Browser -->|"HTTP :8000"| RAG
    RAG -->|"Embed · Query LLM"| Ollama
    Ollama --- Models
    RAG --- Memory
```

---

### 🚀 App Startup Flow

```mermaid
sequenceDiagram
    participant App as RAG App (startup)
    participant Ollama

    App->>Ollama: Configure qwen2.5 + nomic-embed-text
    App->>App: Load 4 sample documents
    App->>Ollama: Embed 4 sample documents (nomic-embed-text)
    Ollama-->>App: Vectors
    App->>App: Build in-memory VectorStoreIndex
    App->>App: Create query_engine
    Note over App: Ready to serve requests
```

---

### 💬 Chat & Streaming Flow

```mermaid
sequenceDiagram
    participant User
    participant RAG as RAG App
    participant Ollama

    User->>RAG: POST /chat {message}
    RAG->>Ollama: Embed question (nomic-embed-text)
    Ollama-->>RAG: Query vector
    RAG->>RAG: Search in-memory vector index
    RAG->>RAG: Build context from matching chunks
    RAG->>Ollama: Prompt with context (qwen2.5)
    Ollama-->>RAG: Stream answer chunks
    RAG-->>User: Live text updates
```

---

## 🐳 Option 1 — Docker Setup (Recommended)

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### Steps

```bash
# 1. Change to the project directory
cd local-rag-chat

# 2. Validate the compose configuration
docker compose config

# 3. Build the images
docker compose build

# 4. Start all services
docker compose up --build
```

> On first run, Docker will automatically pull the `qwen2.5:latest` and `nomic-embed-text` models via the `ollama-init` service. This may take a few minutes depending on your internet connection.

### Services & Ports

| Service | URL |
|---|---|
| RAG App (Frontend + API) | http://localhost:8001 |
| Ollama | http://localhost:11435 |

### Useful Commands

```bash
# Start services
docker compose up

# Rebuild after code changes
docker compose up --build

# Stop services
docker compose down

# Check running containers
docker ps

# View logs for a specific service
docker compose logs -f rag
docker compose logs -f ollama
```

---

## 💻 Option 2 — Local Setup

### Prerequisites

- [Python 3.14](https://www.python.org/downloads/)
- [Ollama](https://ollama.com/download) installed and running locally

### Steps

```bash
# 1. Change to the project directory
cd local-rag-chat

# 2. Create and activate a virtual environment
python -m venv .venv

#bypass ExecutionPolicy for PowerShell if needed
set-ExecutionPolicy -ExecutionPolicy Bypass -scope Process

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Pull required Ollama models
ollama pull qwen2.5:latest
ollama pull nomic-embed-text

# 5. Run the app
python -m uvicorn app:app --reload

# Why `python -m uvicorn` instead of `uvicorn` directly?
# Using `python -m uvicorn` ensures uvicorn runs from the currently active
# Python environment, avoiding PATH issues — especially on Windows where
# virtual environment executables may not be on the system PATH.
```

The app will be available at **http://localhost:8000**

> **Note:** For local setup, the app connects to `http://localhost:11434` (Ollama) by default. Update the `OLLAMA_URL` variable in `app.py` if your Ollama service runs on a different address.

---

## 📖 Usage

1. Open the app in your browser
2. Type a question in the chat box
3. The app answers using the built-in sample knowledge base

---

## 🔌 API Endpoints

### `GET /` — Serve Frontend

```mermaid
flowchart TD
    A([Browser]) -->|GET /| B[FastAPI]
    B --> C[FileResponse]
    C --> D([static/index.html])
```

---

### `GET /static/{path}` — Serve Static Files

```mermaid
flowchart TD
    A([Browser]) -->|GET /static/path| B[FastAPI]
    B --> C[StaticFiles middleware]
    C --> D([static/ directory])
```

---

### `POST /chat` — RAG Chat

```mermaid
flowchart TD
    A([Client]) -->|POST /chat message| B[FastAPI]
    B --> C[query_engine.query]
    C --> D[OllamaEmbedding\nnomic-embed-text]
    D -->|query vector| E[In-memory vector search]
    E -->|matching chunks| F[Build context]
    F --> G[Ollama LLM\nqwen2.5]
    G -->|stream tokens| H([StreamingResponse])
```

**Request body:**
```json
{
  "message": "What is RAG?",
  "history": [
    { "role": "Client", "text": "What does this app use?" },
    { "role": "AI Assistant", "text": "It uses LlamaIndex and Ollama." }
  ]
}
```

`history` is optional. The browser stores conversation history locally; the server does not persist chats.

**Response:**
```text
RAG stands for Retrieval-Augmented Generation...
```

The UI shows a typing indicator first, then streams the answer live as it arrives.

---

---

### `GET /health` — Health Check

```mermaid
flowchart TD
    A([Client]) -->|GET /health| B[FastAPI]
    B --> C([Return JSON\nstatus + config])
```

**Response:**
```json
{
  "status": "ok",
  "ollama": "http://localhost:11434"
}
```

---

## 📁 Project Structure

```
local-rag-chat/
├── app.py                    # Main FastAPI application
├── app-docker.py             # Older Docker-specific app variant (not used by current Docker build)
├── demo-script.txt           # Manual demo notes
├── docker-compose.yml        # Docker multi-service orchestration
├── Dockerfile                # Docker image definition for the RAG app
├── requirements.txt          # Full Python dependencies (local development)
├── requirements-docker.txt   # Minimal Python dependencies (Docker image)
├── test_rag.py               # Standalone RAG smoke test script
├── .gitignore                # Git ignore rules
└── static/
    └── index.html            # Frontend chat UI
```

### File descriptions

| File | Description |
|---|---|
| `app.py` | Core of the application. Defines four endpoints (`GET /`, `GET /static/{path}`, `POST /chat`, `GET /health`), configures Ollama models at startup, indexes four hardcoded sample documents into an **in-memory** vector store, and streams answers back to the UI as they are generated. Serves the frontend via `GET /`. |
| `docker-compose.yml` | Orchestrates three services: `ollama` (LLM server), `ollama-init` (one-shot model puller), and `rag` (this app). See detailed breakdown below. |
| `Dockerfile` | Builds the RAG app Docker image. See detailed breakdown below. |
| `requirements.txt` | Python dependencies for local development and the connectivity smoke test. |
| `requirements-docker.txt` | Minimal slim dependencies used inside the Docker image — only what the app strictly needs to run, keeping the image size small. |
| `test_rag.py` | A standalone integration smoke test (requires Ollama and both models); it is not an automated pytest test suite. |
| `static/index.html` | Single-page frontend with a chat interface. Communicates with the FastAPI backend via the browser fetch API. No framework — pure HTML/CSS/JS. |
| `.gitignore` | Excludes `.venv/`, `.idea/`, and `uploads/` from version control. |

---

### 🐳 docker-compose.yml — Detailed Breakdown

The compose file defines **3 services** and **1 persistent volume**:

#### Services

**`ollama`**
- Runs the Ollama LLM server using the official `ollama/ollama:latest` image
- Exposes port `11435` on the host (mapped from internal port `11434`)
- Persists all downloaded models in the `ollama_data` named volume so models survive container restarts
- Restarts automatically unless manually stopped

**`ollama-init`**
- A one-shot helper container that runs **once** on startup (`restart: "no"`)
- Waits in a loop until Ollama is ready, then pulls both required models:
  - `qwen2.5:latest` — the LLM used for answering questions
  - `nomic-embed-text` — the embedding model used to vectorize text
- Uses `OLLAMA_HOST` env var to point at the `ollama` service inside the Docker network
- Once models are pulled the container exits — it does not run permanently

**`rag`**
- Builds the FastAPI app from the local `Dockerfile`
- Exposes port `8001` on the host (mapped from internal port `8000`)
- Connects to `ollama` via Docker's internal network using service name as hostname
- Configured via environment variable:
  - `OLLAMA_URL` — points to the Ollama service
- Starts only after `ollama-init` successfully downloads both models

#### Volumes
- `ollama_data` — persists Ollama models across restarts (avoids re-downloading)

---

### 🐋 Dockerfile — Detailed Breakdown

```dockerfile
FROM python:3.14-slim
```
Uses the official Python 3.14 slim image as the base — minimal OS footprint, no unnecessary system packages.

```dockerfile
WORKDIR /app
```
Sets `/app` as the working directory inside the container. All subsequent commands run from here.

```dockerfile
COPY requirements-docker.txt .
RUN pip install --no-cache-dir -r requirements-docker.txt
```
Copies only the slim requirements file first and installs dependencies. Doing this **before** copying app code means Docker caches this layer — if only `app.py` changes, dependencies are not reinstalled on rebuild.

```dockerfile
COPY app.py .
COPY static ./static
```
Copies the application code and the frontend HTML into the container.

```dockerfile
EXPOSE 8000
```
Documents that the container listens on port `8000` (mapped to `8001` on the host via compose).

```dockerfile
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```
Starts the FastAPI app with uvicorn, binding to all interfaces so Docker can route traffic into the container.

---

### 🐍 Python Files — Detailed Breakdown

#### `app.py` — Main Application

The heart of the project. A FastAPI application that wires together Ollama and LlamaIndex and exposes the following endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Serves the frontend `index.html` |
| `/health` | GET | Returns Ollama URL and status |
| `/chat` | POST | Accepts a question and streams back the answer |

**Startup flow:**
1. Configures `qwen2.5:latest` as the LLM and `nomic-embed-text:latest` as the embedding model via Ollama
2. Loads four hardcoded sample documents into an in-memory `VectorStoreIndex`
3. Creates a streaming `query_engine` ready to answer questions

**Chat flow:**
1. User sends a question via `POST /chat`
2. LlamaIndex embeds the question and searches the in-memory index for relevant chunks
3. The matching context is passed to `qwen2.5` to generate an answer
4. The response is streamed back to the browser as text chunks

**Sample documents (hardcoded):**
- "Ollama runs local large language models."
- "LlamaIndex helps build RAG applications."
- "RAG stands for Retrieval-Augmented Generation."
- "A vector database stores embeddings and allows semantic similarity search."

---

#### `test_rag.py` — Connectivity Smoke Test

A standalone script (not part of the FastAPI app) used to quickly verify that Ollama and LlamaIndex are correctly set up. It:
- Connects to Ollama using `OLLAMA_URL` from the environment (defaults to `http://localhost:11434`)
- Configures `qwen2.5:latest` as the LLM and `nomic-embed-text` as the embedding model
- Creates a tiny **in-memory** `VectorStoreIndex` with two sample documents
- Runs a test query: `"What is LlamaIndex used for?"`
- Prints the response to stdout

Run it before starting the full app to confirm your Ollama setup is working:
```bash
python test_rag.py
```

---

## 🗺️ Roadmap

### Now
- Improve chat polish and accessibility
- Fix dark mode, input, and send-button behavior
- Keep startup and model loading reliable
- Streaming responses

### Next
- Add conversation memory
- Improve prompt quality and response formatting
- Add model selection and tuning controls

### Later
- Add optional file upload and document mode
- Add usage/status indicators and basic analytics
