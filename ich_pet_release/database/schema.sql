PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_name TEXT NOT NULL UNIQUE,
    category TEXT,
    developer TEXT,
    publisher TEXT,
    country TEXT,
    release_year INTEGER,
    genre TEXT,
    platform TEXT,
    price REAL,
    downloads INTEGER,
    rating REAL,
    rating_count INTEGER,
    source_id TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER NOT NULL REFERENCES games(game_id),
    platform TEXT,
    review_text TEXT NOT NULL,
    rating REAL,
    likes INTEGER,
    review_date DATE,
    language TEXT,
    sentiment_score REAL,
    source_item_id TEXT,
    source_lookup_value TEXT
);

CREATE TABLE IF NOT EXISTS game_mechanics (
    mechanic_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER NOT NULL UNIQUE REFERENCES games(game_id),
    has_pet_system INTEGER,
    has_ugc INTEGER,
    has_trading INTEGER,
    has_ai_generation INTEGER,
    has_story INTEGER,
    has_multiplayer INTEGER,
    has_collection INTEGER,
    has_customization INTEGER
);

CREATE TABLE IF NOT EXISTS culture_elements (
    culture_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER NOT NULL UNIQUE REFERENCES games(game_id),
    culture_origin TEXT,
    culture_type TEXT,
    has_architecture INTEGER,
    has_costume INTEGER,
    has_music INTEGER,
    has_history INTEGER,
    has_mythology INTEGER
);

CREATE TABLE IF NOT EXISTS monetization (
    monetization_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER NOT NULL UNIQUE REFERENCES games(game_id),
    monetization_type TEXT,
    has_skin_store INTEGER,
    has_gacha INTEGER,
    has_subscription INTEGER,
    has_ugc_market INTEGER,
    avg_skin_price REAL
);

CREATE TABLE IF NOT EXISTS ugc_features (
    ugc_id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id INTEGER NOT NULL UNIQUE REFERENCES games(game_id),
    has_creation_tools INTEGER,
    has_mod_support INTEGER,
    has_marketplace INTEGER,
    creator_percentage REAL,
    ugc_ratio REAL
);

CREATE INDEX IF NOT EXISTS idx_reviews_game_id ON reviews(game_id);
CREATE INDEX IF NOT EXISTS idx_reviews_platform ON reviews(platform);
CREATE INDEX IF NOT EXISTS idx_reviews_date ON reviews(review_date);
