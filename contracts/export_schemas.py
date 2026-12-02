"""Regenerate JSON Schemas: python contracts/export_schemas.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from contracts import models as m

out = pathlib.Path(__file__).parent / "schemas"
out.mkdir(exist_ok=True)
for name in ["Question", "StudentQuestion", "GraderOutput", "AskRequest", "AskResponse", "QuizGenerateRequest",
             "QuizGenerateResponse", "QuizSubmitRequest", "ProgressResponse", "NextActivityResponse",
             "HealthResponse", "ErrorResponse"]:
    (out / f"{name}.json").write_text(json.dumps(getattr(m, name).model_json_schema(), indent=2) + "\n")
(out / "misconception_tags.json").write_text(json.dumps(m.TAGS_BY_TOPIC, indent=2) + "\n")
print("schemas written to", out)
