import logging
import time
from collections import defaultdict, deque
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status

from app.config import settings
from app.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    CorrectionResponse,
    EssayRequest,
    SuggestQuestionRequest,
    SuggestQuestionResponse,
)
from app.services import (
    analyze_essay_with_retry,
    check_essay_with_retry,
    suggest_question_with_retry,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("ielts_assistant_api")

app = FastAPI(
    title="IELTS Writing Task 2 Assistant API",
    version="0.1.0",
)

_request_timestamps: dict[str, deque[float]] = defaultdict(deque)


def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    if not x_api_key or x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header.",
        )
    return x_api_key


def enforce_rate_limit(
    request: Request,
    api_key: str = Depends(verify_api_key),
) -> None:
    client_host = request.client.host if request.client else "unknown"
    bucket_key = f"{api_key}:{client_host}"
    now = time.time()
    window_seconds = 60.0

    timestamps = _request_timestamps[bucket_key]
    while timestamps and (now - timestamps[0]) >= window_seconds:
        timestamps.popleft()

    if len(timestamps) >= settings.rate_limit_per_minute:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=(
                f"Rate limit exceeded ({settings.rate_limit_per_minute} requests/minute). "
                "Please wait a moment before trying again."
            ),
        )

    timestamps.append(now)


def _validate_essay_length(essay: str) -> None:
    if len(essay) > settings.max_essay_chars:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"Essay length ({len(essay)} chars) exceeds maximum allowed "
                f"({settings.max_essay_chars} chars)."
            ),
        )


def _handle_service_outcome(
    endpoint: str,
    outcome: dict[str, Any],
    fallback_detail: str,
) -> dict[str, Any]:
    if outcome.get("ok"):
        logger.info(
            "%s succeeded | elapsed=%ss | usage=%s",
            endpoint,
            outcome.get("elapsed_sec"),
            outcome.get("usage"),
        )
        return outcome["data"]

    error_code = outcome.get("error_code")
    reasons = outcome.get("reasons") or []
    logger.warning("%s failed | error_code=%s | reasons=%s", endpoint, error_code, reasons)

    if error_code == "rate_limit_exceeded":
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Upstream AI rate limit reached. Please try again shortly.",
        )

    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=fallback_detail,
    )


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/suggest-question",
    response_model=SuggestQuestionResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(enforce_rate_limit)],
)
def suggest_question_endpoint(payload: SuggestQuestionRequest) -> dict[str, Any]:
    logger.info(
        "Processing /suggest-question request | type=%s | has_topic=%s | model=%s",
        payload.question_type,
        bool(payload.topic_hint),
        settings.model_name,
    )
    outcome = suggest_question_with_retry(
        requested_type=payload.question_type,
        topic_hint=payload.topic_hint,
    )
    return _handle_service_outcome(
        endpoint="/suggest-question",
        outcome=outcome,
        fallback_detail="Unable to generate a question right now due to an upstream or validation issue.",
    )


@app.post(
    "/correct",
    response_model=CorrectionResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(enforce_rate_limit)],
)
def correct_endpoint(payload: EssayRequest) -> dict[str, Any]:
    _validate_essay_length(payload.essay)
    logger.info("Processing /correct request | chars=%d | model=%s", len(payload.essay), settings.model_name)
    outcome = check_essay_with_retry(payload.essay)
    return _handle_service_outcome(
        endpoint="/correct",
        outcome=outcome,
        fallback_detail="Unable to process essay right now due to an upstream or validation issue.",
    )


@app.post(
    "/analyze",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(enforce_rate_limit)],
)
def analyze_endpoint(payload: AnalysisRequest) -> dict[str, Any]:
    _validate_essay_length(payload.essay)
    logger.info("Processing /analyze request | chars=%d | model=%s", len(payload.essay), settings.model_name)
    outcome = analyze_essay_with_retry(payload.question, payload.essay)
    return _handle_service_outcome(
        endpoint="/analyze",
        outcome=outcome,
        fallback_detail="Unable to analyze essay right now due to an upstream or validation issue.",
    )