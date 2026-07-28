import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv(Path(__file__).parent.parent / '.env')

def get_engine():
    user = os.getenv('DB_USER')
    password = os.getenv('DB_PASSWORD')
    host = os.getenv('DB_HOST')
    port = os.getenv('DB_PORT')
    db = os.getenv('DB_NAME')

    connection_string = f'postgresql://{user}:{password}@{host}:{port}/{db}'
    print(f'Connecting to : {host}:{port}/{db}')
    engine = create_engine(connection_string)
    return engine

def load_listings(df: pd.DataFrame, engine) -> None:
    with engine.begin() as conn:
        for _, row in df.iterrows():
            row_dict = row.to_dict()
            for key, value in row_dict.items():
                if pd.isna(value):
                    row_dict[key] = None
                elif key in ['bedrooms', 'square_footage', 'lot_size'] and value is not None:
                    row_dict[key] = int(value)
            conn.execute(text("""
                INSERT INTO raw_listings 
                    (listing_id, formatted_address, city, state, county,
                     zip_code, property_type, bedrooms, bathrooms, square_footage,
                     lot_size, status, price)
                VALUES 
                    (:listing_id, :formatted_address, :city, :state, :county,
                     :zip_code, :property_type, :bedrooms, :bathrooms, :square_footage,
                     :lot_size, :status, :price)
            """), row_dict)
    print(f"Loaded {len(df)} rows into raw_listings table")

def load_clean(df: pd.DataFrame, engine) -> None:
    with engine.begin() as conn:
        for _, row in df.iterrows():
            row_dict = row.to_dict()
            for key, value in row_dict.items():
                if pd.isna(value):
                    row_dict[key] = None
                elif key in ['bedrooms', 'square_footage', 'lot_size'] and value is not None:
                    row_dict[key] = int(value)
            conn.execute(text("""
                INSERT INTO  clean_listings
                    (listing_id, formatted_address, city, state, county, zip_code, property_type, bedrooms, bathrooms, square_footage, lot_size, status, price, price_per_sqft, updated_at)
                VALUES
                    (:listing_id, :formatted_address, :city, :state, :county, :zip_code, :property_type, :bedrooms, :bathrooms, :square_footage, :lot_size, :status, :price, :price_per_sqft, NOW())
                ON CONFLICT(listing_id)
                DO UPDATE SET 
                    formatted_address = EXCLUDED.formatted_address,
                    city = EXCLUDED.city,
                    state = EXCLUDED.state,
                    county = EXCLUDED.county,
                    zip_code = EXCLUDED.zip_code,
                    property_type = EXCLUDED.property_type,
                    bedrooms = EXCLUDED.bedrooms,
                    bathrooms = EXCLUDED.bathrooms,
                    square_footage = EXCLUDED.square_footage,
                    lot_size = EXCLUDED.lot_size,
                    status = EXCLUDED.status,
                    price = EXCLUDED.price,
                    price_per_sqft = EXCLUDED.price_per_sqft,
                    updated_at = NOW();
            """), row_dict)
    print(f"Upserted {len(df)} rows into clean_listings")


def load_price_history(df: pd.DataFrame, engine) -> None:
    with engine.begin() as conn:
        result = conn.execute(text("SELECT listing_id, price FROM clean_listings"))
        current_map = {row[0]: row[1] for row in result}
        
        for _, row in df.iterrows():
            listing_id = row['listing_id']
            new_price = row['price']
            old_price = current_map.get(listing_id)

            if old_price != new_price:
                if old_price is None:
                    difference_price = None
                else:
                    difference_price = new_price - old_price
                conn.execute(text("""
                    INSERT INTO price_history (listing_id, price, difference_price, recorded_at)
                    VALUES(:listing_id, :price, :difference_price, NOW())
                """), {'listing_id': listing_id, 'price': new_price, 'difference_price': difference_price})
    print("logged price into price_history")


if __name__ == '__main__':
    from transform import transform_listings
    raw_df = pd.read_csv('data/listings.csv')
    clean_df = transform_listings(raw_df)
    engine = get_engine()
    load_listings(clean_df, engine)
    load_price_history(clean_df, engine)
    load_clean(clean_df, engine)
    print('Loading complete... checker Beaver for visual')




