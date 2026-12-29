import os 
from pathlib import Path
import pandas as pd
import snowflake.connector
from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas # uploads whole table at once
from sqlalchemy import text
from load import get_engine
load_dotenv(Path(__file__).parent.parent / ".env")

def get_snowflake_connection():
    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        private_key_file=os.path.expanduser(os.environ["SNOWFLAKE_PRIVATE_KEY_FILE"]),
        warehouse="RENTAL_WH",
        database="RENTAL_PIPELINE",
        schema="ANALYTICS",
    )
def read_latest_run(engine): #latest run
    query = text("""
        SELECT updated_at::date AS snapshot_date,
               listing_id, formatted_address, zip_code, property_type,
               bedrooms, bathrooms, square_footage, price, price_per_sqft,
               latitude, longitude, nearby_avg_price_per_sqft, value_difference
        FROM clean_listings
        WHERE updated_at = (SELECT MAX(updated_at) FROM clean_listings)
    """) 
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    df.columns = df.columns.str.upper()
    return df

def load_snapshot(df, conn): # temp table first, then replace that days rows
    columns = ", ".join(df.columns)
    cur = conn.cursor()
    cur.execute("CREATE TEMPORARY TABLE LISTING_STAGE LIKE LISTING_SNAPSHOTS")
    write_pandas(conn, df, "LISTING_STAGE")

    cur.execute("BEGIN")
    cur.execute("""
        DELETE FROM LISTING_SNAPSHOTS
        WHERE SNAPSHOT_DATE IN (SELECT SNAPSHOT_DATE FROM LISTING_STAGE)
    """)
    cur.execute(f"""
        INSERT INTO LISTING_SNAPSHOTS ({columns})
        SELECT {columns} FROM LISTING_STAGE
    """)
    cur.execute("COMMIT")
    print(f"Loaded {len(df)} listings for {df['SNAPSHOT_DATE'].iloc[0]}")

def run_snowflake_load():
    df = read_latest_run(get_engine())
    if df.empty:
        raise RuntimeError("No listings found in Postgres")
    conn = get_snowflake_connection()
    try:
        load_snapshot(df, conn)
    finally:
        conn.close()


if __name__ == "__main__":
    run_snowflake_load()