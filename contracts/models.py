"""Animus CS shared contracts (v1.0). Single source of truth for API and Grader formats.
Change via pull request, announce in the group chat, and bump SCHEMA_VERSION."""
from typing import Literal, Optional
from pydantic import BaseModel, Field, model_validator

SCHEMA_VERSION = "1.0"
PASS_THRESHOLD = 0.7  # is_correct is true when score >= 70% of max_score

Topic = Literal["sorting", "graph_traversal", "gradient_descent"]
Difficulty = Literal["easy", "medium", "hard"]
QuestionType = Literal["mcq", "short_answer", "explain", "trace_steps"]

TAGS_BY_TOPIC = {
    "sorting": ["wrong_pass_count", "confuses_best_worst_case", "swaps_vs_comparisons", "confuses_merge_and_quick"],
    "graph_traversal": ["queue_stack_mixup", "wrong_visit_order", "assumes_dfs_shortest_path", "ignores_visited_set"],
    "gradient_descent": ["wrong_lr_effect", "wrong_gradient_direction", "momentum_misunderstood", "sgd_vs_batch_confused"],
    "any": ["other"],
}
ALL_TAGS = tuple(t for tags in TAGS_BY_TOPIC.values() for t in tags)
MisconceptionTag = Literal[ALL_TAGS]


class SourceRef(BaseModel):
    doc: str
    page: int


# ---------- Question and rubric (stored, full version) ----------
class Criterion(BaseModel):
    id: str
    description: str
    points: int = Field(ge=0)


class Rubric(BaseModel):
    max_score: int = Field(default=10, ge=1)
    criteria: list[Criterion] = Field(min_length=1)

    @model_validator(mode="after")
    def points_match_max(self):
        if sum(c.points for c in self.criteria) != self.max_score:
            raise ValueError("criteria points must add up to max_score")
        return self


class Question(BaseModel):
    question_id: str
    topic: Topic
    subtopic: str
    difficulty: Difficulty
    type: QuestionType
    prompt: str
    options: Optional[list[str]] = None  # required for mcq, otherwise null
    reference_answer: str
    rubric: Rubric
    misconception_hints: list[MisconceptionTag] = []
    source_refs: list[SourceRef] = []
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def options_rule(self):
        if self.type == "mcq" and (not self.options or len(self.options) < 2):
            raise ValueError("mcq questions need at least 2 options")
        if self.type != "mcq" and self.options is not None:
            raise ValueError("options must be null unless type is mcq")
        return self


class StudentQuestion(BaseModel):
    """What the UI receives: no reference answer, rubric or hints."""
    question_id: str
    topic: Topic
    subtopic: str
    difficulty: Difficulty
    type: QuestionType
    prompt: str
    options: Optional[list[str]] = None


def to_student_view(q: Question) -> StudentQuestion:
    return StudentQuestion(**q.model_dump(include=set(StudentQuestion.model_fields)))


# ---------- Grader output ----------
class CriterionResult(BaseModel):
    id: str
    points_awarded: int = Field(ge=0)
    max_points: int = Field(ge=0)
    comment: str


class GraderOutput(BaseModel):
    question_id: str
    student_id: str
    score: int = Field(ge=0)
    max_score: int = Field(ge=1)
    is_correct: bool
    criteria_results: list[CriterionResult]
    feedback: str
    misconception_tags: list[MisconceptionTag] = []
    trace_id: str
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def consistent(self):
        if any(c.points_awarded > c.max_points for c in self.criteria_results):
            raise ValueError("points_awarded cannot exceed max_points")
        if self.score != sum(c.points_awarded for c in self.criteria_results):
            raise ValueError("score must equal the sum of points_awarded")
        if self.score > self.max_score:
            raise ValueError("score cannot exceed max_score")
        if self.is_correct != (self.score >= PASS_THRESHOLD * self.max_score):
            raise ValueError("is_correct must be true when score >= 70% of max_score")
        return self


# ---------- API requests and responses ----------
class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody


class AskRequest(BaseModel):
    student_id: str
    topic: Optional[Topic] = None
    message: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceRef] = []
    trace_id: str


class QuizGenerateRequest(BaseModel):
    student_id: str
    topic: Topic
    difficulty: Difficulty
    count: int = Field(default=3, ge=1, le=10)


class QuizGenerateResponse(BaseModel):
    questions: list[StudentQuestion]
    trace_id: str


class QuizSubmitRequest(BaseModel):
    student_id: str
    question_id: str
    answer: str


# response of POST /quiz/submit is GraderOutput

class TopicProgress(BaseModel):
    topic: Topic
    mastery: float = Field(ge=0, le=1)  # computed by the Planner
    attempts: int = Field(ge=0)


class MisconceptionCount(BaseModel):
    tag: MisconceptionTag
    count: int = Field(ge=1)


class ProgressResponse(BaseModel):
    student_id: str
    topics: list[TopicProgress]
    top_misconceptions: list[MisconceptionCount] = []
    trace_id: str


class Activity(BaseModel):
    type: Literal["explain", "practice", "review"]
    topic: Topic
    difficulty: Difficulty


class NextActivityResponse(BaseModel):
    activity: Activity
    reason: str
    trace_id: str


class HealthResponse(BaseModel):
    status: Literal["ok"]
