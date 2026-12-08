"""Tests for fragrance scoring, embeddable JS/HTML widget, analytics, and CLI."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from typer.testing import CliRunner

from candle_scent_quiz.cli import app as cli_app
from candle_scent_quiz.web import create_app


def test_quiz_matching_widget_embed_and_analytics(tmp_path: Path) -> None:
    db_file = tmp_path / "quiz.db"
    runner = CliRunner()

    cli_res = runner.invoke(
        cli_app,
        [
            "recommend",
            "--mood",
            "cozy",
            "--family",
            "woody",
            "--season",
            "autumn_winter",
            "--intensity",
            "4",
            "--db",
            str(db_file),
        ],
    )
    assert cli_res.exit_code == 0, cli_res.output
    assert "Fireside Cedar" in " ".join(cli_res.output.split())

    client = TestClient(create_app(db_path=db_file, site_url="https://candles.example.com"))
    assert client.get("/health").json() == {"status": "ok"}

    embed = client.get("/embed.js")
    assert embed.status_code == 200
    assert "https://candles.example.com/widget" in embed.text

    widget = client.get("/widget")
    assert widget.status_code == 200
    assert "Find Your Signature Candle" in widget.text

    rec = client.post(
        "/api/recommend",
        json={
            "mood": "energized",
            "preferred_family": "citrus",
            "season": "spring_summer",
            "desired_intensity": 3,
            "room_size": "medium",
        },
    )
    assert rec.status_code == 200
    assert rec.json()["top_match"]["product"]["id"] == "sunlit-bergamot"

    analytics = client.get("/api/analytics").json()
    assert analytics["total_submissions"] == 2
