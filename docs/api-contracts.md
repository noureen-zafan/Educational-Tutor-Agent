# Animus CS: API and Data Contracts (v1.0)

Shared agreements between backend, UI, grader, model and database work. The code in `contracts/models.py` is the source of truth; this page explains it.

## Decisions
| Decision | Value |
|---|---|
| Topics | `sorting`, `graph_traversal`, `gradient_descent` |
| Scoring | 0 to 10 per question (`max_score` = 10) |
| Question types | `mcq`, `short_answer`, `explain`, `trace_steps` |
| Difficulty | `easy`, `medium`, `hard` |
| Student ID | plain string (for example `s_001`), no login in the MVP |
| Mastery score | 0 to 1, computed by the Planner (Samir) from the stored attempts |
| `is_correct` | true when score is at least 70% of `max_score` |

## Conventions
- Base path `/api/v1`, JSON only, `snake_case` field names.
- Every response has a `trace_id` for monitoring and debugging.
- Errors use one shape: `{"error": {"code": "INVALID_INPUT", "message": "..."}}`.
- Every stored document carries `schema_version`.

## Endpoints
| Method | Path | Request model | Response model | Main users |
|---|---|---|---|---|
| POST | `/ask` | `AskRequest` | `AskResponse` | UI, Explainer |
| POST | `/quiz/generate` | `QuizGenerateRequest` | `QuizGenerateResponse` | UI, Question Generator |
| POST | `/quiz/submit` | `QuizSubmitRequest` | `GraderOutput` | UI, Grader, profile DB |
| GET | `/students/{student_id}/progress` | none | `ProgressResponse` | UI, profile DB |
| GET | `/students/{student_id}/next-activity` | none | `NextActivityResponse` | UI, Planner |
| GET | `/health` | none | `HealthResponse` | Docker, CI |

## Rules enforced by the models
1. Rubric criteria points add up to `max_score`.
2. `mcq` questions have at least 2 options; other types have `options: null`.
3. The UI only receives `StudentQuestion`. Reference answers, rubrics and hints stay on the server.
4. Grader `score` equals the sum of `points_awarded`, and never exceeds `max_score`.
5. Misconception tags come only from the fixed list below. The orchestrator validates Grader output and retries on failure.

## Misconception tags
| Topic | Tags |
|---|---|
| Sorting | `wrong_pass_count`, `confuses_best_worst_case`, `swaps_vs_comparisons`, `confuses_merge_and_quick` |
| Graph traversal | `queue_stack_mixup`, `wrong_visit_order`, `assumes_dfs_shortest_path`, `ignores_visited_set` |
| Gradient descent | `wrong_lr_effect`, `wrong_gradient_direction`, `momentum_misunderstood`, `sgd_vs_batch_confused` |
| Any | `other` |

## Working with the contracts
```bash
pip install -r contracts/requirements.txt
python contracts/export_schemas.py   # regenerates contracts/schemas/*.json
pytest                                # validates examples and rules
```
Samples live in `contracts/examples/`. To change a contract: open a pull request, announce it in the group chat, update the examples and bump `SCHEMA_VERSION`.
