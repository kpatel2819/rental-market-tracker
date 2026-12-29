import json
import sys
from pathlib import Path
from airflow.sdk import dag, task
from datetime import timedelta

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT / "src"))
RAW_FILE = PROJECT / "data" / "latest_raw.json"
CLEAN_FILE = PROJECT / "data" / "latest_clean.pk1"
@dag(dag_id="rental_pipeline", schedule="0 14 * * 1", catchup=False) #zero min, hour 14
def rental_pipeline():
    @task
    def extract():
        from extract import extract_listings
        df = extract_listings()
        if df is None:
            raise RuntimeError("rentcast request failed, see log above")
        RAW_FILE.parent.mkdir(exist_ok=True)
        df.to_json(RAW_FILE, orient="records")
        print(f"saved {len(df)} listings")
    @task
    def transform():
        import pandas as pd
        from transform import transform_listings

        raw_df = pd.DataFrame(json.loads(RAW_FILE.read_text()))
        clean_df = transform_listings(raw_df)
        clean_df.to_pickle(CLEAN_FILE)
        print(f"Kept {len(clean_df)} of {len(raw_df)} listings")
    @task(retries=0)
    def load_postgres():
        import pandas as pd
        from load import get_engine, load_clean, load_listings, load_price_history

        clean_df = pd.read_pickle(CLEAN_FILE)
        engine = get_engine()
        load_listings(clean_df, engine)
        load_price_history(clean_df, engine)
        load_clean(clean_df, engine)

    @task
    def compare_nearby():
        from load import get_engine, update_nearby_comparisons
        update_nearby_comparisons(get_engine())

    @task(retries=2, retry_delay=timedelta(minutes=5))
    def load_snowflake():
        from warehouse import run_snowflake_load
        run_snowflake_load()

    extract() >> transform() >> load_postgres() >> compare_nearby() >> load_snowflake()


rental_pipeline()