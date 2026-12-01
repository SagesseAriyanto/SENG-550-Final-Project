"""Build the Galaxy schema tables in Athena."""

from pathlib import Path

import boto3
import pandas as pd

from athena_client import execute, query

OUT_DIR = Path("results") / "tables" / "warehouse"
BUCKET = "seng550-cloud-traces"

# time stamps are given in seconds are are converted to hours (hour_id since the trace start)
# 691200 seconds is equivalent to 8 days which is the length of our observed trace window

WAREHOUSE_QUERIES = {
    # machine_meta has multiple rows per machine specs don't change so max value is stored
    "dim_machine": """
        SELECT
            machine_id,
            MAX(failure_domain_1) AS failure_domain_1,
            MAX(failure_domain_2) AS failure_domain_2,
            MAX(cpu_num) AS cpu_num,
            MAX(mem_size) AS mem_size
        FROM clean_machine_meta
        GROUP BY machine_id
    """,
    # one row per hour that has at least one container event or task start
    "dim_time": """
        SELECT
            hour_id,
            -- number of days since the trace started
            hour_id / 24 AS day,
            -- hour within the day
            hour_id % 24 AS hour_of_day
        FROM (
            -- UNION is being used to remove duplicate hours from both sources
            SELECT time_stamp / 3600 AS hour_id FROM clean_container_meta
            UNION
            SELECT start_time / 3600 FROM clean_batch_task
            WHERE start_time BETWEEN 0 AND 691200
        )
    """,
    # one row per container event
    # time stamps are converted to hour_id
    "fact_container_allocation": """
        SELECT
            container_id,
            machine_id,
            time_stamp / 3600 AS hour_id,
            app_du,
            status,
            cpu_request,
            cpu_limit,
            mem_size
        FROM clean_container_meta
    """,
    # one row per task (identified by job_name and task_name)
    "fact_batch_task": """
        SELECT
            job_name,
            task_name,
            -- hour_id is NULL when the start time is outside the trace window
            CASE WHEN start_time BETWEEN 0 AND 691200
                 THEN start_time / 3600 END AS hour_id,
            task_type,
            status,
            instance_num,
            plan_cpu,
            plan_mem,
            duration_sec
        FROM clean_batch_task
    """,
}


def run():
    """Creating each of the tables in Athena and recording their row counts."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bucket = boto3.resource("s3").Bucket(BUCKET)
    counts = []

    for table, select in WAREHOUSE_QUERIES.items():
        folder = f"warehouse/{table}/"

        # removing old tables and files so that the pipeline can be rerun
        execute(f"DROP TABLE IF EXISTS {table}")
        bucket.objects.filter(Prefix=folder).delete()

        # creating the clean table from the query storing the results as Parquet files in S3
        execute(f"""
            CREATE TABLE {table}
            WITH (format = 'PARQUET', external_location = 's3://{BUCKET}/{folder}')
            AS {select}
        """)

        # recording the row counts of each table (used to check size later)
        rows = query(f"SELECT COUNT(*) AS n FROM {table}")["n"][0]
        counts.append({"table": table, "rows": rows})
        print(f"{table}: {rows} rows")

    # saving row count summary
    pd.DataFrame(counts).to_csv(OUT_DIR / "row_counts.csv", index=False)


if __name__ == "__main__":
    run()
