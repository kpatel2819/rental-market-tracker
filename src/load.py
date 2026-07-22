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

    connection_string = f'postgressql://{user}:{password}@{host}:{port}/{db}'
    print(f'Connecting to : {host}:{port}/{db}')
    engine = create_engine(connection_string)
    return engine

def load_listings(df : pd.DataFrame) -> None:
    df.to_sql('raw_listings', engine, if_exists+'append', index=False)
    print(f'Loaded {len(df)} rows into raw_listings table')


