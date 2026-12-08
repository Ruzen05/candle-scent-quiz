"""SQLite persistence for candle catalog and customer scent-quiz analytics."""

from __future__ import annotations

import sqlite3
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from candle_scent_quiz.models import (
    CandleProduct,
    QuizAnalyticsSummary,
    QuizAnswers,
    QuizResult,
)
from candle_scent_quiz.services.matcher import DEFAULT_CATALOG, select_recommendations


class QuizStore:
    """SQLite backend for catalog candles and quiz submission analytics."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._seed_defaults_if_empty()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id TEXT PRIMARY KEY,
                    payload_json TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS quiz_submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mood TEXT NOT NULL,
                    preferred_family TEXT NOT NULL,
                    season TEXT NOT NULL,
                    recommended_id TEXT NOT NULL,
                    match_score REAL NOT NULL,
                    submitted_at TEXT NOT NULL
                );
                """
            )

    def _seed_defaults_if_empty(self) -> None:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM products").fetchone()
            if row and int(row["cnt"]) == 0:
                for prod in DEFAULT_CATALOG:
                    conn.execute(
                        "INSERT INTO products (id, payload_json) VALUES (?, ?)",
                        (prod.id, prod.model_dump_json()),
                    )

    def list_products(self) -> list[CandleProduct]:
        with self._connect() as conn:
            rows = conn.execute("SELECT payload_json FROM products ORDER BY id ASC").fetchall()
        return [CandleProduct.model_validate_json(str(r["payload_json"])) for r in rows]

    def submit_quiz(self, answers: QuizAnswers) -> QuizResult:
        catalog = self.list_products()
        ranked = select_recommendations(catalog, answers, limit=3)
        top = ranked[0]
        now = datetime.now(UTC).isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO quiz_submissions
                    (mood, preferred_family, season, recommended_id, match_score, submitted_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    answers.mood.value,
                    answers.preferred_family.value,
                    answers.season.value,
                    top.product.id,
                    top.match_score,
                    now,
                ),
            )
            sub_id = int(cur.lastrowid)
        return QuizResult(
            submission_id=sub_id,
            top_match=top,
            alternatives=ranked[1:],
        )

    def get_analytics(self) -> QuizAnalyticsSummary:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM quiz_submissions").fetchall()
        if not rows:
            return QuizAnalyticsSummary(
                total_submissions=0,
                top_recommended_candle=None,
                mood_breakdown={},
                family_breakdown={},
            )
        moods = Counter(str(r["mood"]) for r in rows)
        families = Counter(str(r["preferred_family"]) for r in rows)
        recs = Counter(str(r["recommended_id"]) for r in rows)
        top_id = recs.most_common(1)[0][0]
        return QuizAnalyticsSummary(
            total_submissions=len(rows),
            top_recommended_candle=top_id,
            mood_breakdown=dict(moods),
            family_breakdown=dict(families),
        )
