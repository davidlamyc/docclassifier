# Document Classification System

A full-stack PDF document classifier that uses GPT-4o + pgvector for few-shot classification and structured field extraction.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React + Vite + Ant Design |
| Backend | FastAPI (Python) |
| Database | PostgreSQL + pgvector |
| Embeddings | OpenAI text-embedding-3-small |
| Classification Engine | GPT-4o (JSON mode) |
| PDF Parsing | pdfplumber |

## Quick Start

### 1. Set your OpenAI API key

Edit `backend/.env`:
```
OPENAI_API_KEY=sk-your-key-here
```

Or set it in your environment and the docker-compose will pick it up:
```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 2. Start everything

```bash
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Usage Flow

### Step 1 — Define Classifications (Classifications page)
Create document classes (e.g. "Invoice", "Contract") with:
- Keywords that identify the document type
- Fields to extract (e.g. `vendor_name`, `total_amount`, `due_date`)

### Step 2 — Ingest Training Documents (Training page)
Upload labeled PDFs for each classification. The system will:
- Parse PDF text
- Generate embeddings via OpenAI
- Store in PostgreSQL + pgvector

### Step 3 — Classify New Documents (Classify Document page)
Upload any PDF. The system will:
1. Extract text and embed the document
2. Find similar training examples via vector similarity
3. Build a few-shot prompt with your classifications + examples
4. Call GPT-4o to classify and extract fields
5. Return structured JSON results

## Project Structure

```
docclassifier/
├── docker-compose.yml
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry
│   │   ├── core/config.py       # Settings
│   │   ├── db/database.py       # DB + pgvector setup
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── services/
│   │   │   ├── pdf_service.py         # PDF parsing & storage
│   │   │   ├── embedding_service.py   # OpenAI embeddings
│   │   │   └── classification_service.py  # Core LLM engine
│   │   └── api/                 # Route handlers
└── frontend/
    └── src/
        ├── services/api.js      # Axios API client
        ├── components/layout/   # App shell
        └── pages/               # 4 main pages
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET/POST | `/api/classifications/` | List / Create classifications |
| DELETE | `/api/classifications/{id}` | Delete classification |
| POST | `/api/training/ingest` | Ingest labeled PDFs |
| GET | `/api/training/documents` | List training docs |
| POST | `/api/inference/classify` | Classify a new PDF |
| GET | `/api/inference/results` | List all results |

## How the Classification Engine Works

1. **Ingestion**: PDFs are parsed → embedded via `text-embedding-3-small` → stored with their label in pgvector
2. **Inference**: New PDF is embedded → **cosine similarity search** finds top-3 similar training docs → a structured prompt is built containing:
   - All classification definitions + keywords + field schemas
   - Few-shot examples from the similar docs
   - The new document text
3. GPT-4o returns a JSON object with `predicted_classification`, `confidence_reasoning`, and `extracted_fields`
