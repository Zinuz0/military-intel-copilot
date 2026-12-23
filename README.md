# Military Intelligence Copilot

An AI-powered intelligence analysis and decision-support platform for research and information retrieval. Analysts can upload PDF intelligence reports, perform semantic search, examine satellite imagery, explore entity relationships across documents, and generate evidence-backed intelligence briefs through a conversational AI interface.

> **Intended use:** Synthetic, simulated, and publicly available non-sensitive datasets only. The system is designed for research, information retrieval, and human-reviewed analysis — not for autonomous targeting or operational military decisions.

---

## Table of Contents

- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Modules and Build Status](#modules-and-build-status)
- [API Reference](#api-reference)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Data Flow](#data-flow)

---

## Architecture

```
User / Frontend
      │
      ▼
FastAPI Backend  ◄──────────────────────►  MCP Server
      │                                        │
      ├── Document Ingestion Pipeline           └── MCP Tools (search, summarize,
      │       PDF → OCR → Clean → Chunk               extract, brief generation)
      │       → Embed → FAISS + MongoDB
      │
      ├── RAG Pipeline
      │       Query → Embed → FAISS Search
      │       → MongoDB Fetch → LLM → Answer
      │
      ├── Computer Vision Pipeline              
      │       Image → Preprocess → YOLO
      │       → Segmentation → Change Detection
      │
      ├── Knowledge Graph                       
      │       spaCy NER → NetworkX Graph
      │       → Entity / Relationship Queries
      │
      └── Agentic AI (LangGraph)                (planned)
              Document Agent
              Vision Agent
              Research Agent
              Report Agent
```

---

## Technology Stack

### Backend
| Layer | Technology |
| :--- | :--- |
| API framework | FastAPI + Uvicorn |
| Data validation | Pydantic |
| Database | MongoDB (Motor async driver) |
| Vector store | FAISS (`IndexIDMap2` + `IndexFlatIP`) |

### AI / ML
| Capability | Technology |
| :--- | :--- |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| LLM reasoning | OpenAI API (`gpt-4o-mini` by default) |
| Named Entity Recognition | spaCy |
| ML tracking | MLflow, DVC, Evidently AI |

### Document Processing
| Capability | Technology |
| :--- | :--- |
| PDF extraction | PyMuPDF (`fitz`) |
| OCR fallback | PaddleOCR |
| Text cleaning | Custom pipeline |

### Computer Vision *(planned)*
| Capability | Technology |
| :--- | :--- |
| Preprocessing | OpenCV |
| Object detection | YOLO |
| Change detection | Image differencing + segmentation |

### Agentic AI *(planned)*
- LangGraph for multi-agent workflow orchestration
- MCP Python SDK (FastMCP) for tool exposure

### Frontend *(planned)*
- React + Tailwind CSS
- Leaflet (geospatial maps)
- Recharts (charts and timelines)

### Infrastructure
- Docker + Docker Compose
- GitHub Actions CI/CD

---

## Project Structure

```
military-intelligence-copilot/
│
├── backend/
│   ├── api/
│   │   ├── documents.py        # Document upload, list, fetch, delete endpoints
│   │   └── query.py            # POST /query/ask RAG endpoint
│   │
│   ├── ingestion/
│   │   ├── pdf_extractor.py    # Page-by-page PDF text extraction (PyMuPDF)
│   │   ├── ocr.py              # PaddleOCR fallback for scanned pages
│   │   ├── text_cleaner.py     # Whitespace normalisation
│   │   ├── metadata.py         # Date / location / NER extraction (spaCy)
│   │   ├── chunking.py         # Overlapping word-window chunking
│   │   └── embedding_service.py# Sentence Transformer embeddings
│   │
│   ├── rag/
│   │   ├── retriever.py        # FAISS cosine similarity search
│   │   ├── context_builder.py  # Chunk fetching and context formatting
│   │   └── generator.py        # OpenAI-grounded answer generation
│   │
│   ├── computer_vision/        
│   │   ├── image_processor.py
│   │   ├── object_detection.py
│   │   ├── segmentation.py
│   │   ├── change_detection.py
│   │   └── vision_pipeline.py
│   │
│   ├── knowledge_graph/        
│   │   ├── entity_extractor.py
│   │   ├── relationship_extractor.py
│   │   ├── graph_builder.py
│   │   └── graph_queries.py
│   │
│   ├── database/
│   │   ├── mongodb.py          # Async Motor client, document and chunk CRUD
│   │   ├── vector_store.py     # FAISS index management with disk persistence
│   │   └── schemas.py          # Pydantic models (DocumentRecord, ChunkRecord)
│   │
│   └── main.py                 # FastAPI app entry point
│
├── agents/                     # (planned — Phase 5)
│   ├── document_agent.py
│   ├── vision_agent.py
│   ├── research_agent.py
│   └── report_agent.py
│
├── mcp_server/                 # (planned — Phase 5)
│   ├── server.py
│   └── tools/
│
├── mlops/                      # (planned — Phase 7)
│   ├── training/
│   ├── evaluation/
│   └── monitoring/
│
├── frontend/                   # (planned — Phase 6)
├── datasets/
├── models/
├── docker-compose.yml
└── README.md
```

---

## Modules and Build Status

| Phase | Module | Status |
| :---: | :--- | :--- |
| 1 | FastAPI setup + MongoDB connection | ✅ Complete |
| 1 | PDF extraction (PyMuPDF) | ✅ Complete |
| 1 | Text cleaning | ✅ Complete |
| 1 | Overlapping chunking (page-aware) | ✅ Complete |
| 1 | Sentence Transformer embeddings | ✅ Complete |
| 1 | FAISS storage (`IndexIDMap2`, disk persistence) | ✅ Complete |
| 1 | SHA-256 duplicate detection | ✅ Complete |
| 1 | Document CRUD endpoints | ✅ Complete |
| 1 | Metadata extraction (spaCy NER, dates, locations) | ✅ Complete |
| 1 | Pydantic schemas (`DocumentRecord`, `ChunkRecord`) |✅ Complete |
| 2 | FAISS semantic retriever (cosine, threshold) | ✅ Complete |
| 2 | Context builder (chunk fetch + citation format) | ✅ Complete |
| 2 | OpenAI grounded answer generator | ✅ Complete |
| 2 | `POST /query/ask` endpoint | ✅ Complete |
| 3 | Computer Vision pipeline | ✅ Complete |
| 4 | Knowledge Graph |✅ Complete |
| 5 | Agentic AI (LangGraph) + MCP server | ⬜ Planned |
| 6 | React frontend | ⬜ Planned |
| 7 | MLOps (MLflow, DVC, Evidently, Docker, CI/CD) | ⬜ Planned |

---

## API Reference

### Documents — `/documents`

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/documents/upload` | Upload a PDF report. Validates type, size, deduplicates by SHA-256, extracts text, chunks, embeds, and stores in MongoDB + FAISS. |
| `GET` | `/documents/` | List all uploaded documents. |
| `GET` | `/documents/{document_id}` | Fetch a single document record by ID. |
| `DELETE` | `/documents/{document_id}` | Delete a document and all its chunks from MongoDB and FAISS. |

### Query — `/query`

| Method | Path | Description |
| :--- | :--- | :--- |
| `POST` | `/query/ask` | Ask a natural-language question. Returns a grounded answer with document and page citations. |

**Request body for `/query/ask`:**
```json
{
  "question": "Summarize findings related to the northern region.",
  "k": 5,
  "min_score": 0.3
}
```

**Response:**
```json
{
  "question": "Summarize findings related to the northern region.",
  "answer": "According to report_01.pdf (pages 3–4), ..."
}
```

---

## Getting Started

### Prerequisites
- Python 3.11+
- MongoDB running locally or via Atlas
- OpenAI API key
- (Optional) FAISS data directory

### Install dependencies

```bash
cd military-intelligence-copilot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Configure environment

```bash
cp .env.example .env
# Edit .env and fill in your values
```

### Run the backend

```bash
uvicorn backend.main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### Run with Docker Compose *(once fully configured)*

```bash
docker compose up --build
```

---

## Environment Variables

Create a `.env` file in the project root:

```env
# MongoDB
MONGODB_URI=mongodb://localhost:27017

# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# FAISS
FAISS_INDEX_PATH=data/faiss.index
```

> **Never commit your `.env` file.** It is listed in `.gitignore`.

---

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
## Data Flow

### Document Upload

```
POST /documents/upload
        │
        ▼
Validate (type, size, SHA-256 dedup)
        │
        ▼
PyMuPDF  →  page text
        │
        ├── scanned page? → PaddleOCR fallback
        │
        ▼
text_cleaner  →  normalised text
        │
        ▼
metadata.py  →  dates, locations, orgs, persons (spaCy)
        │
        ▼
chunking.py  →  overlapping word-window chunks (page-aware)
        │
        ▼
embedding_service  →  384-dim normalised vectors
        │
        ├── FAISS IndexIDMap2  →  vector search index (disk-persisted)
        └── MongoDB            →  chunk text + metadata + vector_ids
```

### Query / RAG

```
POST /query/ask  { question }
        │
        ▼
embedding_service  →  query vector
        │
        ▼
FAISS search  →  top-k vector IDs (cosine similarity ≥ min_score)
        │
        ▼
MongoDB fetch  →  chunk text + filename + page refs
        │
        ▼
context_builder  →  formatted context string
        │
        ▼
OpenAI gpt-4o-mini  →  grounded answer with citations
```
