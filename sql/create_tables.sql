-- Tables used by src/load.py. Safe to re-run.

-- Append-only: every run adds a snapshot of what the API returned.
CREATE TABLE IF NOT EXISTS raw_listings (
    id                 BIGSERIAL PRIMARY KEY,
    listing_id         TEXT NOT NULL,
    formatted_address  TEXT,
    city               TEXT,
    state              TEXT,
    county             TEXT,
    zip_code           TEXT,
    property_type      TEXT,
    bedrooms           INTEGER,
    bathrooms          DOUBLE PRECISION,
    square_footage     INTEGER,
    lot_size           INTEGER,
    status             TEXT,
    price              DOUBLE PRECISION,
    loaded_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- One row per listing, upserted on each run.
CREATE TABLE IF NOT EXISTS clean_listings (
    listing_id                 TEXT PRIMARY KEY,
    formatted_address          TEXT,
    city                       TEXT,
    state                      TEXT,
    county                     TEXT,
    zip_code                   TEXT,
    property_type              TEXT,
    bedrooms                   INTEGER,
    bathrooms                  DOUBLE PRECISION,
    square_footage             INTEGER,
    lot_size                   INTEGER,
    status                     TEXT,
    price                      DOUBLE PRECISION,
    price_per_sqft             DOUBLE PRECISION,
    latitude                   DOUBLE PRECISION,
    longitude                  DOUBLE PRECISION,
    nearby_avg_price_per_sqft  DOUBLE PRECISION,
    value_difference           DOUBLE PRECISION,
    updated_at                 TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- One row when a listing is first seen, then one per price change.
CREATE TABLE IF NOT EXISTS price_history (
    id                BIGSERIAL PRIMARY KEY,
    listing_id        TEXT NOT NULL,
    price             DOUBLE PRECISION NOT NULL,
    difference_price  DOUBLE PRECISION,
    recorded_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
