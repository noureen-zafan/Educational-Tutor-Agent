# Educational-Tutor-Agent
Animus CS is an AI study companion for computer science students. Trained on tutoring examples and grounded in trusted course material, it explains concepts, asks practice questions, gives feedback and suggests what to study next. The system also supports interactive algorithm visualizations and AI-generated course-grounded flowcharts.

## Repository layout

| Path | Owner | What it is |
|---|---|---|
| `contracts/` | team | Shared Pydantic models, JSON schemas and examples. Source of truth for every API shape. |
| `db/schema.sql` | Mohamed Atef | PostgreSQL schema for the student profile. |
| `docs/api-contracts.md` | team | The contract explained: endpoints, rules, misconception tags. |
| `docs/backend.md` | Mohamed Samir | The FastAPI + LangGraph backend, its adapter contracts and configuration. |
| `backend/` | Mohamed Samir | API, LangGraph orchestration, agents, stores, tests. |
| `rag_service/` | Hana Nasser | Course ingestion, TF-IDF/dense/hybrid retrieval, vision, evaluation. |
| `quiz_service/` | Noureen Zafan | LLM question generator and rubric grader, wired through `QUESTION_GENERATOR_BASE_URL` and `GRADER_BASE_URL`. |
| `frontend/` | Reem Gamal | Student UI, course library, visual learning. |
| `fine_tuning/`, `deploy/`, `docker-compose.full.yml` | Hana Nasser | QLoRA experiments, full stack, monitoring and experiment-tracking scripts. |

## Backend quick start

```bash
pip install -r backend/requirements.txt
bash backend/run_local.sh          # http://127.0.0.1:8000/docs
docker compose up --build          # API + Postgres
python -m pytest tests backend/tests
bash backend/scripts/smoke_test.sh # full student journey against a live server
```

No database, model server or network is needed for the local run: the backend
falls back to an in-memory store, a demo fixture corpus and a deterministic
grader, and every fallback is labelled in `docs/backend.md`.

Two features do need a model: the LLM question generator and grader service
(`quiz_service/`) and the dynamic flowchart endpoint (`POST /api/v1/visualize`).
Without one, quizzes fall back to the local bank and `/visualize` returns
"Visual generation requires an LLM". The five-service stack with a real model is
`docker-compose.full.yml`; it needs Docker Desktop, Ollama with `gemma3:4b` on the
host, and `ANIMUS_DATA_DIR` set. See `docs/full-deployment.md`.

## Multimodal RAG - Hana Nasser

- Multi-course PDF and PowerPoint ingestion.
- TF-IDF, Ollama dense embeddings and hybrid retrieval.
- Source document and page tracking.
- Local vision analysis using Gemma 3.
- Reviewed visual descriptions for grounded retrieval.
- FastAPI retrieval endpoint compatible with the backend.

## Retrieval Evaluation

| Metric | Result |
|---|---:|
| University Lectures | 9 |
| PDF Pages | 239 |
| Total Chunks | 245 |
| Hit@1 | 81.25% |
| Hit@3 | 93.75% |
| MRR@5 | 85.42% |
| Visual Hit@3 | 80% |

These are preliminary results from a small pilot benchmark.
Private lecture materials are not included in this public repository.

## Team Members

| Member | Responsibility |
|---|---|
| Mohamed Samir | Backend and LangGraph |
| Hana Nasser | Dataset, RAG, Vision and Evaluation |
| Reem Gamal | Frontend and Visual Learning |
| Noureen Lotfy | Question Generation and Grading |
| Mohamed Atef | MLOps and Database |

## RAG Service

Install dependencies:

    pip install -r rag_service/requirements.txt

Run the retrieval API:

    python -m uvicorn rag_service.api:app --port 8001

See docs/multimodal-setup.md for integration instructions.

## Future Work

- Larger independent multi-course evaluation.
- Improved evidence and visual-description validation.
- Independent evaluation of the question generator and grader.
- Additional dynamic visualization types.
- Continuous monitoring and alerting; the current monitoring is a local snapshot.


## Dynamic Course Library

- Add new courses directly from the student interface.
- Upload PDF and PowerPoint lectures.
- Automatically extract and index course content.
- Update retrieval without restarting the server.
- Select newly added courses in the AI Tutor.
- Detect duplicate uploads and validate lecture files.

Dynamic course chat is supported, and since contracts v1.2 so are quizzes, grading
and mastery: for a course with no template bank the backend builds questions from the
retrieved course material and grades them by keyword coverage. Both are labelled in the
response (`origin: course_retrieval`, `graded_by: course_retrieval_overlap`) because that
fallback is weaker than the LLM generator and grader in `quiz_service/`. See `docs/backend.md`.


## Project Status

See [Implementation Status](IMPLEMENTATION_STATUS.md)
for completed features, current limitations and remaining work.



## Additional Implemented Features

- Dense and hybrid retrieval evaluation.
- QLoRA V1 and V2 training and evaluation experiments.
- Grounded Gemma 3 4B answer generation.
- Citation validation.
- AI-generated interactive flowcharts.

## Experimental Documentation

- [Retrieval Evaluation](docs/retrieval-evaluation.md)
- [Grounded LLM Evaluation](docs/grounded-llm-evaluation.md)
- [Dynamic Visual Learning](docs/dynamic-visual-learning.md)
- [QLoRA V1](fine_tuning/README.md)
- [QLoRA V2](fine_tuning/v2/README.md)

Experimental results are preliminary. The QLoRA adapters
are not deployed in the current tutor.

## Full Local Docker Deployment

The project supports an integrated five-service Docker
configuration with PostgreSQL, persistent checkpoints,
RAG, LLM-based quizzes and the frontend.

See [Full Deployment Guide](docs/full-deployment.md).
