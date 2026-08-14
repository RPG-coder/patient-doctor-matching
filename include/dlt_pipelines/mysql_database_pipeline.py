import dlt
from dlt.sources.sql_database import sql_database

pipeline = dlt.pipeline(
    pipeline_name="sql_to_duckdb",
    destination="duckdb",
    dataset_name="doctor_directory",
)

database_source = sql_database()
load_info = pipeline.run(
    database_source,
    write_disposition="replace"
)

print(load_info)
