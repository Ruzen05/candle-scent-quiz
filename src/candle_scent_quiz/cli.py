"""Typer CLI for candle-scent-quiz."""

from __future__ import annotations

from typing import Annotated

import typer
import uvicorn
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from candle_scent_quiz.config import load_settings
from candle_scent_quiz.models import MoodChoice, QuizAnswers, ScentFamily, SeasonChoice
from candle_scent_quiz.services.storage import QuizStore
from candle_scent_quiz.web import create_app

app = typer.Typer(help="Match customers to artisan candles by mood, notes, and room intensity.")
console = Console()


def _store(db: str | None) -> QuizStore:
    settings = load_settings(db_path=db)
    return QuizStore(settings.db_path)


@app.command("products")
def products(
    db: Annotated[str | None, typer.Option(help="SQLite database path.")] = None,
) -> None:
    """List candle catalog products and note pyramids."""
    store = _store(db)
    table = Table(title="Candle Fragrance Catalog")
    table.add_column("ID")
    table.add_column("Name")
    table.add_column("Price", justify="right")
    table.add_column("Throw", justify="right")
    table.add_column("Base Notes")
    for p in store.list_products():
        table.add_row(
            p.id,
            p.name,
            f"${p.price_usd:.2f}",
            f"{p.intensity}/5",
            ", ".join(p.base_notes),
        )
    console.print(table)


@app.command("recommend")
def recommend(
    mood: Annotated[
        MoodChoice, typer.Option(help="cozy|calm|energized|romantic")
    ] = MoodChoice.COZY,
    family: Annotated[
        ScentFamily, typer.Option(help="woody|citrus|gourmand|floral|herbal")
    ] = ScentFamily.WOODY,
    season: Annotated[
        SeasonChoice, typer.Option(help="autumn_winter|spring_summer|year_round")
    ] = SeasonChoice.YEAR_ROUND,
    intensity: Annotated[int, typer.Option(help="Desired throw strength (1-5).")] = 3,
    room: Annotated[str, typer.Option(help="small|medium|large")] = "medium",
    db: Annotated[str | None, typer.Option(help="SQLite database path.")] = None,
) -> None:
    """Score catalog candles against quiz answers and log submission."""
    store = _store(db)
    result = store.submit_quiz(
        QuizAnswers(
            mood=mood,
            preferred_family=family,
            season=season,
            desired_intensity=intensity,
            room_size=room,
        )
    )
    top = result.top_match
    body = (
        f"[bold]{top.product.name}[/bold] (${top.product.price_usd:.2f})\n"
        f"Top Notes: {', '.join(top.product.top_notes)}\n"
        f"Heart Notes: {', '.join(top.product.heart_notes)}\n"
        f"Base Notes: {', '.join(top.product.base_notes)}\n"
        f"Why: {'; '.join(top.reasons)}"
    )
    console.print(Panel(body, title=f"Top Match ({top.match_score}% fit)"))


@app.command("analytics")
def analytics(
    db: Annotated[str | None, typer.Option(help="SQLite database path.")] = None,
) -> None:
    """Print aggregated quiz preference and conversion statistics."""
    summary = _store(db).get_analytics()
    console.print(
        f"Total Submissions: {summary.total_submissions} | "
        f"Top Candle: {summary.top_recommended_candle or 'none'}"
    )


@app.command("serve")
def serve(
    host: Annotated[str, typer.Option(help="Bind host.")] = "127.0.0.1",
    port: Annotated[int, typer.Option(help="Bind port.")] = 8000,
    db: Annotated[str | None, typer.Option(help="SQLite database path.")] = None,
) -> None:
    """Serve the embeddable candle quiz widget and REST API."""
    uvicorn.run(create_app(db_path=db), host=host, port=port)
