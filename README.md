# Candle Scent Recommender Quiz

[![CI](https://github.com/Ruzen05/candle-scent-quiz/actions/workflows/ci.yml/badge.svg)](https://github.com/Ruzen05/candle-scent-quiz/actions/workflows/ci.yml)

An embeddable candle scent recommendation quiz matching customers to artisan candles using weighted mood, note-family, season, and room-size scent throw scoring, complete with a drop-in `/embed.js` script tag, iframe `/widget`, SQLite analytics, and Rich CLI.

## Architecture

```mermaid
flowchart LR
    HostSite[Storefront Page + embed.js] --> Widget[Iframe Quiz Widget /widget]
    Widget --> Matcher[Mood + Family + Intensity Scorer]
    Matcher --> Catalog[Curated Candle Catalog]
    Matcher --> Analytics[SQLite Submission Analytics]
```

## Embed on Any Storefront

```html
<div id="candle-scent-quiz"></div>
<script src="http://localhost:8000/embed.js" defer></script>
```

## Quickstart

```bash
uv sync --dev
uv run scent-quiz recommend --mood cozy --family woody --room large
uv run scent-quiz analytics
```

## Development

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest -v
```

## License

MIT
