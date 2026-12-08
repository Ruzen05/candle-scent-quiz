"""FastAPI service with embeddable JS snippet, iframe quiz widget, and analytics."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.responses import HTMLResponse

from candle_scent_quiz.config import load_settings
from candle_scent_quiz.models import (
    CandleProduct,
    QuizAnalyticsSummary,
    QuizAnswers,
    QuizResult,
)
from candle_scent_quiz.services.storage import QuizStore


def create_app(db_path: Path | str | None = None, site_url: str | None = None) -> FastAPI:
    """Create the FastAPI recommender widget and REST API."""
    settings = load_settings(db_path=db_path)
    origin = (site_url or settings.site_url).rstrip("/")
    store = QuizStore(settings.db_path)
    app = FastAPI(title="Candle Scent Recommender Quiz", version="0.1.0")
    app.state.store = store

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/products", response_model=list[CandleProduct])
    def api_products() -> list[CandleProduct]:
        return store.list_products()

    @app.post("/api/recommend", response_model=QuizResult)
    def api_recommend(answers: QuizAnswers) -> QuizResult:
        return store.submit_quiz(answers)

    @app.get("/api/analytics", response_model=QuizAnalyticsSummary)
    def api_analytics() -> QuizAnalyticsSummary:
        return store.get_analytics()

    @app.get("/embed.js")
    def embed_script() -> Response:
        widget_url = json.dumps(f"{origin}/widget")
        js = (
            "(function(){"
            "var target=document.getElementById('candle-scent-quiz')||document.body;"
            "var f=document.createElement('iframe');"
            f"f.src={widget_url};"
            "f.style.width='100%';"
            "f.style.maxWidth='520px';"
            "f.style.height='460px';"
            "f.style.border='1px solid #e5e7eb';"
            "f.style.borderRadius='12px';"
            "f.title='Candle Scent Quiz';"
            "target.appendChild(f);"
            "})();"
        )
        return Response(content=js, media_type="application/javascript")

    @app.get("/widget", response_class=HTMLResponse)
    @app.get("/", response_class=HTMLResponse)
    def quiz_widget() -> str:
        return """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Candle Scent Quiz</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 480px; margin: 20px auto; padding: 16px; }
    label { display: block; margin-top: 12px; font-weight: 600; }
    select, input, button { width: 100%; padding: 8px; margin-top: 4px; }
    button {
      background: #1f2937; color: #fff; border: 0;
      border-radius: 6px; margin-top: 16px; cursor: pointer;
    }
    #out { margin-top: 16px; padding: 12px; background: #f9fafb; border-radius: 8px; }
  </style>
</head>
<body>
  <h2>Find Your Signature Candle</h2>
  <form id="quiz">
    <label>Desired Mood
      <select name="mood">
        <option value="cozy">Cozy &amp; Warm</option>
        <option value="calm">Calm &amp; Spa</option>
        <option value="energized">Bright &amp; Energized</option>
        <option value="romantic">Evening &amp; Romantic</option>
      </select>
    </label>
    <label>Scent Family
      <select name="preferred_family">
        <option value="woody">Woody &amp; Smoky</option>
        <option value="gourmand">Sweet &amp; Gourmand</option>
        <option value="citrus">Fresh Citrus</option>
        <option value="floral">Soft Floral</option>
        <option value="herbal">Botanical Herbal</option>
      </select>
    </label>
    <label>Room Size
      <select name="room_size">
        <option value="small">Small Bedroom</option>
        <option value="medium" selected>Living Room</option>
        <option value="large">Open Loft</option>
      </select>
    </label>
    <button type="submit">Reveal My Scent Match</button>
  </form>
  <div id="out">Answer the quiz to see your matched fragrance notes.</div>
  <script>
    document.getElementById('quiz').addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const res = await fetch('/api/recommend', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(Object.fromEntries(fd.entries()))
      });
      const data = await res.json();
      const m = data.top_match;
      document.getElementById('out').innerHTML =
        `<strong>${m.product.name}</strong> (${m.match_score}% match)<br>` +
        `Top: ${m.product.top_notes.join(', ')} | Base: ${m.product.base_notes.join(', ')}`;
    });
  </script>
</body>
</html>"""

    return app
