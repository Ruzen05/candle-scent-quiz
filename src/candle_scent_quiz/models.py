"""Domain models for candle fragrances, quiz submissions, and recommendations."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field


class MoodChoice(StrEnum):
    """Desired atmosphere from lighting the candle."""

    COZY = "cozy"
    ENERGIZED = "energized"
    CALM = "calm"
    ROMANTIC = "romantic"


class ScentFamily(StrEnum):
    """Primary fragrance pyramid family."""

    WOODY = "woody"
    CITRUS = "citrus"
    GOURMAND = "gourmand"
    FLORAL = "floral"
    HERBAL = "herbal"


class SeasonChoice(StrEnum):
    """Seasonal or ambient vibe preference."""

    AUTUMN_WINTER = "autumn_winter"
    SPRING_SUMMER = "spring_summer"
    YEAR_ROUND = "year_round"


class CandleProduct(BaseModel):
    """Artisan candle catalog item with fragrance pyramid notes."""

    id: str
    name: str
    price_usd: float
    moods: list[MoodChoice]
    families: list[ScentFamily]
    season: SeasonChoice
    intensity: int = Field(ge=1, le=5)
    top_notes: list[str]
    heart_notes: list[str]
    base_notes: list[str]
    tagline: str


class QuizAnswers(BaseModel):
    """Customer answers submitted from the quiz widget or CLI."""

    mood: MoodChoice
    preferred_family: ScentFamily
    season: SeasonChoice = SeasonChoice.YEAR_ROUND
    desired_intensity: int = Field(default=3, ge=1, le=5)
    room_size: str = Field(default="medium", pattern="^(small|medium|large)$")


class ScentRecommendation(BaseModel):
    """Scored candle match with reason breakdown."""

    product: CandleProduct
    match_score: float
    reasons: list[str]


class QuizResult(BaseModel):
    """Full recommendation response returned to customer and logged for analytics."""

    submission_id: int
    top_match: ScentRecommendation
    alternatives: list[ScentRecommendation]


class QuizAnalyticsSummary(BaseModel):
    """Aggregated conversion/preference stats across quiz submissions."""

    total_submissions: int
    top_recommended_candle: str | None
    mood_breakdown: dict[str, int]
    family_breakdown: dict[str, int]
