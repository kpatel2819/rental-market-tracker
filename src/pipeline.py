from extract import extract_listings
from transform import transform_listings
from load import load_clean, get_engine
from load import load_listings, load_price_history, update_nearby_comparisons
import pandas as pd # pyright: ignore[reportMissingModuleSource]

def run_pipeline():
    raw_df = extract_listings()
    clean_df = transform_listings(raw_df)
    engine = get_engine()

    load_listings(clean_df, engine)
    load_price_history(clean_df, engine)
    load_clean(clean_df, engine)
    update_nearby_comparisons(engine)

    print("pipeline complete")

if __name__ == '__main__':
    run_pipeline()



