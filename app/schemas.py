from typing import Literal
from pydantic import BaseModel, Field, field_validator


class EssayRequest(BaseModel):
    essay: str = Field(..., min_length=1, description="IELTS Writing Task 2 essay text")

    @field_validator("essay")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Essay text cannot be empty or whitespace only.")
        return cleaned


class ErrorItem(BaseModel):
    original: str
    correction: str
    type: Literal[
        "spelling",
        "grammar",
        "article",
        "word_choice",
        "punctuation",
        "sentence_structure",
    ]
    explanation: str


class CorrectionResponse(BaseModel):
    corrected_text: str
    errors: list[ErrorItem]


QuestionType = Literal[
    "opinion",
    "discussion",
    "advantages_disadvantages",
    "problem_solution",
    "two_part",
]

QuestionSuggestionMode = Literal[
    "auto",
    "opinion",
    "discussion",
    "advantages_disadvantages",
    "problem_solution",
    "two_part",
]

ParagraphStatus = Literal["optimal", "too_few", "too_many"]


class AnalysisRequest(BaseModel):
    question: str = Field(..., min_length=1, description="IELTS Writing Task 2 prompt/question")
    essay: str = Field(..., min_length=1, description="IELTS Writing Task 2 essay text")

    @field_validator("question", "essay")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty or whitespace only.")
        return cleaned


class AnalysisMetrics(BaseModel):
    word_count: int = Field(..., ge=0)
    meets_250_words: bool
    word_count_warning: str | None = None
    paragraph_count: int = Field(..., ge=0)
    recommended_paragraphs: str = "4-5"
    paragraph_count_status: ParagraphStatus
    linking_words_count: int = Field(..., ge=0)


class AnalysisResponse(BaseModel):
    metrics: AnalysisMetrics
    question_type: QuestionType
    task_response: str
    coherence_and_cohesion: str
    strengths: list[str]
    issues: list[str]
    top_improvement_tip: str


class SuggestQuestionRequest(BaseModel):
    question_type: QuestionSuggestionMode = Field(
        default="auto",
        description="Target IELTS Task 2 question type or 'auto' to let the model choose.",
    )
    topic_hint: str | None = Field(
        default=None,
        max_length=120,
        description="Optional topic hint for generating the prompt.",
    )

    @field_validator("topic_hint")
    @classmethod
    def clean_topic_hint(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None


class SuggestQuestionResponse(BaseModel):
    question_type: QuestionType
    question: str