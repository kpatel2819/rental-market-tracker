
Atlanta Rental Market Pipeline 
-----------------------------------------------
A pipeline that pulls Atlanta-area rental listings from the RentCast API and flags whether each listing is a good deal — not against broad city/county averages, but against listings that are actually nearby. It uses a geographic self-join (Haversine distance) to compute each listing's price_per_sqft relative to a 1-mile radius, so a price that looks fine citywide but is actually high for its specific pocket of the city gets caught. It also tracks price changes over time, logging a new entry whenever a listing's price actually moves.
-----------------------------------------------
Tech Stack
Python · pandas · PostgreSQL · RentCast API · Airflow