# Animus CS: Database (v1.0)

Schema file: `db/schema.sql` (PostgreSQL, plain SQL, safe to re-run). Apply with `psql "$DATABASE_URL" -f db/schema.sql`.

## Tables
| Table | Meaning | Written by | Read by |
|---|---|---|---|
| `students` | Who exists (ID only, no login) | Backend, on first request | All |
| `questions` | Every generated question with its rubric (`body` holds the full `Question`) | Question Generator | Grader |
| `attempts` | Each submitted answer and its grading result | Grader | Progress, Planner |
| `attempt_misconceptions` | One row per misconception tag found in an attempt | Grader | Progress, Planner |
| `topic_mastery` | Mastery (0 to 1) per student and topic | Planner | Progress, next activity |
| `ask_log` | History of `/ask` questions and answers | Explainer | UI, evaluation |

## API to database
| API call | Database effect |
|---|---|
| `POST /ask` | Insert into `ask_log` |
| `POST /quiz/generate` | Insert each new question into `questions` |
| `POST /quiz/submit` | Load rubric from `questions`, grade, insert into `attempts` and `attempt_misconceptions`, then the Planner updates `topic_mastery` |
| `GET /students/{id}/progress` | Read `topic_mastery`; count tags from `attempt_misconceptions` |
| `GET /students/{id}/next-activity` | Planner reads `topic_mastery` and recent `attempts` |

## Mastery formula (reference: `contracts/mastery.py`)
After each graded attempt, per student and topic:

    new_mastery = old_mastery + 0.3 * (score / max_score - old_mastery)

- A new student-topic pair starts at 0.5, so one attempt cannot jump to 0 or 1.
- Recent attempts count more than old ones (exponentially weighted average).
- `alpha` (0.3) is a single constant. Tune it after testing with real attempts.

## Rules
- Topic, difficulty, type and tag lists in the SQL must match `contracts/models.py`. `tests/test_schema.py` checks this.
- `attempts.score` is between 0 and `max_score`; tags outside the fixed list are rejected by the database.
- Database tests run when `DATABASE_URL` is set (use a PostgreSQL service in CI); otherwise they are skipped.
