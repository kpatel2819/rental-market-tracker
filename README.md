# Atlanta Rental Pipeline

Compares the price per square foot of Atlanta rentals with other listings within one mile.

City-wide averages can be misleading: a rent that looks fair for Atlanta can be high for its own neighborhood. Every week, this project pulls up to 500 active listings, compares each one with its neighbors, and saves a snapshot so I can see how rents change.

Example: a $1,520 apartment on Terminus Pl looks cheap next to the $2,165 average rent in my saved data. At $3.08 per square foot, it's actually 31% above the listings around it.

## How it works

RentCast API → Python → Postgres → SQL comparison → Snowflake, scheduled with Airflow

* **RentCast API** supplies the active Atlanta listings
* **Python and pandas** clean the data and calculate price per square foot
* **Postgres** stores every pull, the current listings and the price history in separate tables
* **SQL** joins each listing to the others within a mile and saves the percentage difference
* **Snowflake** keeps a dated copy of each weekly run, since Postgres only holds the latest version of a listing
* **Airflow** runs the five steps in order every Monday and stops if one fails

## Data problems I handled

* **Missing square footage:** removed, since those listings can't be compared (11 of 500 in my saved data)
* **Repeat runs:** existing listings are updated instead of duplicated, and rerunning on the same day replaces that day's Snowflake snapshot
* **Price changes:** checked before the old price is overwritten, so only real changes are logged
* **No neighbors within a mile:** left blank instead of compared with listings farther away

## Run it

You'll need Python 3.11 to 3.13, Postgres, a [RentCast API](https://www.rentcast.io/api) key and a Snowflake account.

1. Create a key pair for Snowflake, put the public key in `sql/snowflake_setup.sql`, and run that file in Snowflake.
2. Create a `.env` file in the project root:

```
RENTCAST_API_KEY=your_key
DB_USER=your_postgres_user
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=rental_pipeline
SNOWFLAKE_ACCOUNT=yourorg-youraccount
SNOWFLAKE_USER=RENTAL_LOADER
SNOWFLAKE_PRIVATE_KEY_FILE=~/.snowflake/rental_key.p8
```

3. Install the packages and create the Postgres tables:

```bash
python3 -m venv airflow-venv
source airflow-venv/bin/activate
PY=$(python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
pip install -r requirements.txt --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-${PY}.txt"
createdb rental_pipeline
psql -d rental_pipeline -f sql/create_tables.sql
```

4. Start Airflow, open http://localhost:8080, and turn on `rental_pipeline`:

```bash
export AIRFLOW_HOME="$PWD/airflow_home"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
airflow standalone
```

## Limits

* Compares all property types and sizes together, so a studio can be measured against a house
* Covers up to 500 listings per run, not the whole market
* Uses asking prices, not what renters end up paying
* Runs on my computer, so the weekly job needs it to be on