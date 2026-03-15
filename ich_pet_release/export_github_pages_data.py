from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "game_design_db.sqlite"
DOCS_DATA_DIR = BASE_DIR / "docs" / "data"


def main() -> None:
    DOCS_DATA_DIR.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        games_df = pd.read_sql_query(
            """
            SELECT
                g.game_id,
                g.game_name,
                g.category,
                g.country,
                g.genre,
                g.platform,
                g.developer,
                g.publisher,
                g.release_year,
                g.price,
                g.downloads,
                g.rating,
                g.rating_count,
                gm.has_pet_system,
                gm.has_ugc,
                gm.has_trading,
                gm.has_ai_generation,
                gm.has_story,
                gm.has_multiplayer,
                gm.has_collection,
                gm.has_customization,
                c.culture_origin,
                c.culture_type,
                c.has_architecture,
                c.has_costume,
                c.has_music,
                c.has_history,
                c.has_mythology,
                m.monetization_type,
                m.has_skin_store,
                m.has_gacha,
                m.has_subscription,
                m.has_ugc_market,
                m.avg_skin_price,
                u.has_creation_tools,
                u.has_mod_support,
                u.has_marketplace,
                u.creator_percentage,
                u.ugc_ratio,
                COUNT(r.review_id) AS review_count,
                AVG(r.sentiment_score) AS avg_sentiment
            FROM games g
            LEFT JOIN reviews r ON g.game_id = r.game_id
            LEFT JOIN game_mechanics gm ON g.game_id = gm.game_id
            LEFT JOIN culture_elements c ON g.game_id = c.game_id
            LEFT JOIN monetization m ON g.game_id = m.game_id
            LEFT JOIN ugc_features u ON g.game_id = u.game_id
            GROUP BY g.game_id
            ORDER BY review_count DESC, g.game_name
            """,
            conn,
        )
        reviews_df = pd.read_sql_query(
            """
            SELECT
                r.review_id,
                g.game_name,
                g.category,
                g.platform,
                r.rating,
                r.likes,
                r.review_date,
                r.language,
                r.sentiment_score,
                r.review_text
            FROM reviews r
            JOIN games g ON r.game_id = g.game_id
            ORDER BY r.review_date DESC, r.review_id DESC
            """,
            conn,
        )

    games_df = games_df.fillna("")
    reviews_df = reviews_df.fillna("")
    reviews_df["review_date"] = reviews_df["review_date"].astype(str).str[:10]

    summary = {
        "game_count": int(len(games_df)),
        "review_count": int(len(reviews_df)),
        "categories": sorted([item for item in games_df["category"].unique().tolist() if item]),
        "platforms": sorted([item for item in games_df["platform"].unique().tolist() if item]),
        "games": sorted(games_df["game_name"].unique().tolist()),
    }

    (DOCS_DATA_DIR / "games.json").write_text(
        games_df.to_json(orient="records", force_ascii=False),
        encoding="utf-8",
    )
    (DOCS_DATA_DIR / "reviews.json").write_text(
        reviews_df.to_json(orient="records", force_ascii=False),
        encoding="utf-8",
    )
    (DOCS_DATA_DIR / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
