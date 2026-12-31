# Animus CS
 
**A course-grounded AI study companion for computer science students.**
 
Animus explains concepts from your lectures, generates practice questions, grades answers with feedback, tracks mastery and recommends what to study next.
 
> Academic prototype for local demonstration. It is not a production deployment.
 
## Features
 
| Area | What you get |
|---|---|
| AI Tutor | Answers grounded in course material, with document and page sources |
| Course Library | Upload PDF or PowerPoint lectures, indexed without a restart |
| Quizzes | Questions by topic and difficulty, rubric grading and feedback |
| Progress | Mastery per topic and a recommended next activity |
| Visual learning | Algorithm visualizations and AI-generated flowcharts |
 
## Architecture
 
```mermaid
flowchart LR
    UI[React frontend] --> API[FastAPI + LangGraph]
    UI --> RAG[Retrieval service]
    API --> RAG
    API --> QUIZ[Question generator and grader]
    API --> DB[(PostgreSQL)]
    QUIZ --> RAG
    QUIZ --> LLM[Gemma 3 4B via Ollama]
    API --> LLM
```
 
A LangGraph supervisor routes each request to one of four agents: **Explainer**, **Question Generator**, **Grader** or **Planner**.
 
## Quick start
 
### Backend only (no model or database needed)
 
```bash
pip install -r backend/requirements.txt
bash backend/run_local.sh        # http://127.0.0.1:8000/docs
```
 
This mode uses local stand-ins: template questions, a keyword grader, demo notes and in-memory storage.
 
### Full stack
 
Requires Docker Desktop, Ollama with `gemma3:4b`, and `ANIMUS_DATA_DIR` pointing to your course data folder.
 
```bash
docker compose -f docker-compose.full.yml up -d --build
```
 
Open http://localhost:5180. See the [deployment guide](docs/full-deployment.md).
 
## API
 
Base path: `/api/v1`
 
| Method | Path | Purpose |
|---|---|---|
| POST | `/ask` | Ask the tutor |
| POST | `/quiz/generate` | Generate questions |
| POST | `/quiz/submit` | Grade an answer |
| GET | `/students/{id}/progress` | View mastery |
| GET | `/students/{id}/next-activity` | Get a recommendation |
| POST | `/visualize` | Generate a flowchart |
| GET | `/health` | Health check |
 
Details: [API contracts](docs/api-contracts.md).
 
## Evaluation
 
These are small pilot experiments, not general accuracy claims.
 
| Experiment | Result | Sample |
|---|---|---|
| Retrieval (TF-IDF) | Hit@1 81.25%, Hit@3 93.75% | 16 questions |
| Tutor without vs. with RAG | 66.67% vs. 75% (AI-assisted scoring) | 6 questions |
| QLoRA V1, base vs. tuned | 38.33% vs. 40.00% | 20 questions |
| QLoRA V2, base vs. tuned | 51.67% vs. 32.50% | 40 questions |
| LLM grader, expected-range cases | 5 of 6 | 1 question |
 
The fine-tuned adapters are **not used** in the application. V1 and V2 used different benchmarks.
 
## Tests
 
```bash
python -m pytest tests backend/tests
node --test frontend/tests/*.test.js
```
 
Latest recorded run: 98 passed, 2 database tests skipped. See [implementation status](IMPLEMENTATION_STATUS.md).
 
## Repository layout
 
| Path | Contents |
|---|---|
| `contracts/` | Shared request and response models |
| `backend/` | API, orchestration, agents, storage |
| `rag_service/` | Ingestion, retrieval, vision |
| `quiz_service/` | LLM question generator and grader |
| `frontend/` | Student interface |
| `fine_tuning/` | QLoRA experiments |
| `db/` | PostgreSQL schema and migrations |
| `deploy/` | Monitoring and experiment tracking |
 
## Team
 
| Member | Responsibility | Main files |
|---|---|---|
| Mohamed Samir | Backend, API and LangGraph orchestration | `backend/app/` (`main.py`, `runtime.py`, `config.py`, `errors.py`, `graph/`, `store/`, `rag/`, `agents/explainer.py`, `agents/planner.py`, `agents/llm.py`), `backend/tests/`, `backend/scripts/`, `docs/backend.md` |
| Hana Nasser | Dataset, RAG, vision, fine-tuning and evaluation | `rag_service/`, `fine_tuning/`, `deploy/`, `docker-compose.full.yml`, `backend/app/agents/visual_generator.py`, `backend/tests/test_visual_generator.py`, `backend/tests/test_citation_validation.py` |
| Reem Gamal | Frontend and visual learning | `frontend/` |
| Noureen Zafan | Question generation and AI grading | `quiz_service/`, `tests/test_quiz_service.py`, `backend/app/agents/question_generator.py`, `grader.py`, `course_questions.py`, `question_bank.py` |
| Mohamed Atef | MLOps and database | `db/`, `docs/database.md`, `tests/test_schema.py` |
 
**Shared by the team:** `contracts/`, `docs/api-contracts.md`, `.github/workflows/ci.yml`.
 
The table shows areas of responsibility, not commit authorship. The current `quiz_service/` implementation was written by Hana Nasser. The question and grading files under `backend/app/agents/` are local fallbacks and connectors to that service.
 
## Limitations
 
- No production authentication or authorization.
- Generated questions, grades and explanations need verification.
- The LLM grader can over-score partial answers.
- Specific misconception tags come only from the local rule-based grader for the three core topics.
- A healthy container does not guarantee that the LLM is reachable.
 
## Documentation
 
[Backend](docs/backend.md) · [Database](docs/database.md) · [Quiz service](quiz_service/README.md) · [Retrieval evaluation](docs/retrieval-evaluation.md) · [Grounded LLM evaluation](docs/grounded-llm-evaluation.md)
 
