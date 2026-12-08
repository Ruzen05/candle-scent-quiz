"""Fragrance catalog and multi-attribute weighted scent quiz matcher."""

from __future__ import annotations

from candle_scent_quiz.models import (
    CandleProduct,
    MoodChoice,
    QuizAnswers,
    ScentFamily,
    ScentRecommendation,
    SeasonChoice,
)

DEFAULT_CATALOG: list[CandleProduct] = [
    CandleProduct(
        id="fireside-cedar",
        name="Fireside Cedar & Amber",
        price_usd=34.0,
        moods=[MoodChoice.COZY, MoodChoice.ROMANTIC],
        families=[ScentFamily.WOODY],
        season=SeasonChoice.AUTUMN_WINTER,
        intensity=4,
        top_notes=["Crushed Cardamom", "Pink Pepper"],
        heart_notes=["Smoked Cedarwood", "Cashmere"],
        base_notes=["Golden Amber", "Dark Vetiver"],
        tagline="Warm crackling hearth woods wrapped in velvet amber.",
    ),
    CandleProduct(
        id="sunlit-bergamot",
        name="Sunlit Bergamot & Yuzu",
        price_usd=28.0,
        moods=[MoodChoice.ENERGIZED, MoodChoice.CALM],
        families=[ScentFamily.CITRUS, ScentFamily.HERBAL],
        season=SeasonChoice.SPRING_SUMMER,
        intensity=3,
        top_notes=["Pressed Yuzu", "Sicilian Bergamot"],
        heart_notes=["Neroli Blossom", "Crushed Basil"],
        base_notes=["White Musk", "Driftwood"],
        tagline="Crisp morning citrus brightness that lifts focus.",
    ),
    CandleProduct(
        id="vanilla-oat-chai",
        name="Spiced Vanilla & Oat Chai",
        price_usd=32.0,
        moods=[MoodChoice.COZY],
        families=[ScentFamily.GOURMAND],
        season=SeasonChoice.AUTUMN_WINTER,
        intensity=4,
        top_notes=["Cinnamon Bark", "Steamed Oat"],
        heart_notes=["Madagascar Vanilla Bean", "Clove Bud"],
        base_notes=["Tonka Bean", "Brown Sugar"],
        tagline="Creamy bakery warmth with comforting spice undertones.",
    ),
    CandleProduct(
        id="midnight-jasmine",
        name="Midnight Jasmine & Fig",
        price_usd=36.0,
        moods=[MoodChoice.ROMANTIC, MoodChoice.CALM],
        families=[ScentFamily.FLORAL],
        season=SeasonChoice.YEAR_ROUND,
        intensity=3,
        top_notes=["Green Fig Leaf", "Dewy Pear"],
        heart_notes=["Night-Blooming Jasmine", "Damask Rose"],
        base_notes=["Creamy Sandalwood", "Soft Musk"],
        tagline="Velvety evening florals balanced with lush green fig.",
    ),
    CandleProduct(
        id="rain-eucalyptus",
        name="Rain-Washed Eucalyptus & Sage",
        price_usd=30.0,
        moods=[MoodChoice.CALM, MoodChoice.ENERGIZED],
        families=[ScentFamily.HERBAL, ScentFamily.WOODY],
        season=SeasonChoice.YEAR_ROUND,
        intensity=2,
        top_notes=["Blue Eucalyptus", "Sea Salt Mist"],
        heart_notes=["Clary Sage", "French Lavender"],
        base_notes=["Hinoki Cypress", "Moss"],
        tagline="Spa-clean botanical air for quiet focus and unwind.",
    ),
]


def score_candle(product: CandleProduct, answers: QuizAnswers) -> ScentRecommendation:
    """Compute a 0..100 compatibility score and human-readable explanation."""
    score = 0.0
    reasons: list[str] = []

    if answers.mood in product.moods:
        score += 36.0
        reasons.append(f"Matches '{answers.mood.value}' mood")

    if answers.preferred_family in product.families:
        score += 34.0
        reasons.append(f"Anchored in '{answers.preferred_family.value}' notes")

    if product.season == answers.season or product.season == SeasonChoice.YEAR_ROUND:
        score += 14.0
        reasons.append(f"Suited for {answers.season.value.replace('_', ' ')}")

    target_intensity = answers.desired_intensity
    if answers.room_size == "large":
        target_intensity = min(5, target_intensity + 1)
    elif answers.room_size == "small":
        target_intensity = max(1, target_intensity - 1)

    diff = abs(product.intensity - target_intensity)
    intensity_pts = max(0.0, 16.0 - diff * 5.0)
    score += intensity_pts
    if diff <= 1:
        reasons.append(f"Balanced scent throw ({product.intensity}/5) for {answers.room_size} room")

    return ScentRecommendation(
        product=product,
        match_score=round(min(100.0, score), 1),
        reasons=reasons,
    )


def select_recommendations(
    catalog: list[CandleProduct], answers: QuizAnswers, limit: int = 3
) -> list[ScentRecommendation]:
    """Rank all catalog candles against `answers` and return top matches."""
    scored = [score_candle(prod, answers) for prod in catalog]
    scored.sort(key=lambda rec: (-rec.match_score, rec.product.name))
    return scored[: max(1, limit)]
