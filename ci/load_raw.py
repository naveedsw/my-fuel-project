import duckdb

db = duckdb.connect("workspace.duckdb")
db.execute("create schema if not exists my_fuel_raw")
for table in ["daily_sales", "stations", "products", "monthly_targets"]:
    db.execute(f"create or replace table my_fuel_raw.{table} as select * from read_csv('data/{table}.csv')")
    print(table, "loaded")
