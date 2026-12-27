# Atlanta Rental Market Pipeline

Compares the price per square foot of Atlanta rentals with other listings within one mile.

City-wide averages can be misleading: a rent that looks fair for Atlanta can be high for its own neighborhood. This project pulls up to 500 active listings per run, compares each one with its neighbors, and tracks price changes over time.

Example: a $1,520 apartment on Terminus Pl looks cheap next to the $2,165 average rent in my saved data. At $3.08 per square foot, it's actually 31% above the listings around it.

## How it works

RentCast API → Python → Postgres → SQL comparison

* **RentCast API** supplies the active Atlanta listings
* **Python and pandas** clean the data and calculate price per square foot
* **Postgres** stores every pull, the current listings and the price history in separate tables
* **SQL** joins each listing to the others within a mile and saves the percentage difference

## Data problems I handled

* **Missing square footage:** removed, since those listings can't be compared (11 of 500 in my saved data)
* **Repeat runs:** existing listings are updated instead of duplicated
* **Price changes:** checked before the old price is overwritten, so only real changes are logged
* **No neighbors within a mile:** left blank instead of compared with listings farther away

## Run it

You'll need Python, Postgres and a [RentCast API](https://www.rentcast.io/api) key. Create a `.env` file in the project root:

```
RENTCAST_API_KEY=your_key
DB_USER=your_postgres_user
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=rental_pipeline
```

Then run:

```bash
pip install -r requirements.txt
createdb rental_pipeline
psql -d rental_pipeline -f sql/create_tables.sql
python src/pipeline.py
```

## Limits

* Compares all property types and sizes together, so a studio can be measured against a house
* Covers up to 500 listings per run, not the whole market
* Uses asking prices, not what renters end up paying