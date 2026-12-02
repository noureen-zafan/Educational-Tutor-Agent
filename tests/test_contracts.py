import json, pathlib, pytest
from contracts.models import (Question, GraderOutput, ProgressResponse, NextActivityResponse, to_student_view)

EX = pathlib.Path(__file__).parent.parent / "contracts" / "examples"
MAP = {"question.json": Question, "grader_output.json": GraderOutput,
       "progress_response.json": ProgressResponse, "next_activity_response.json": NextActivityResponse}


def load(name):
    return json.loads((EX / name).read_text())


@pytest.mark.parametrize("fname,model", MAP.items())
def test_examples_are_valid(fname, model):
    model.model_validate(load(fname))


def test_student_view_hides_answers():
    view = to_student_view(Question.model_validate(load("question.json"))).model_dump()
    assert not {"rubric", "reference_answer", "misconception_hints"} & set(view)


def test_rubric_points_must_add_up():
    bad = load("question.json")
    bad["rubric"]["criteria"][0]["points"] = 5
    with pytest.raises(ValueError):
        Question.model_validate(bad)


def test_mcq_needs_options():
    bad = load("question.json")
    bad["type"] = "mcq"
    with pytest.raises(ValueError):
        Question.model_validate(bad)


def test_score_must_match_criteria():
    bad = load("grader_output.json")
    bad["score"] = 9
    with pytest.raises(ValueError):
        GraderOutput.model_validate(bad)


def test_unknown_tag_rejected():
    bad = load("grader_output.json")
    bad["misconception_tags"] = ["made_up_tag"]
    with pytest.raises(ValueError):
        GraderOutput.model_validate(bad)
