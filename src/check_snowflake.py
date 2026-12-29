import os
from pathlib import Path
import snowflake.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
conn = snowflake.connector.connect( 
    account=os.environ["SNOWFLAKE_ACCOUNT"],
    user=os.environ["SNOWFLAKE_USER"],
    private_key_file=os.path.expanduser(os.environ["SNOWFLAKE_PRIVATE_KEY_FILE"]),
    warehouse="RENTAL_WH",
    database="RENTAL_PIPELINE",
    schema="ANALYTICS",
)
row = conn.cursor().execute(
    "SELECT CURRENT_USER(), CURRENT_ROLE(), COUNT(*) FROM LISTING_SNAPSHOTS"
).fetchone()
print(row)
conn.close()