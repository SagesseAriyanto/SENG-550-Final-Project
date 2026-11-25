"""Build the Galaxy schema tables in Athena."""

from pathlib import Path

import boto3
import pandas as pd

from athena_client import execute, query

OUT_DIR = Path("results") / "tables" / "warehouse"
BUCKET = "seng550-cloud-traces"

# time stamps are provided in seconds and are being standardized to hours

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
    # one row per hour
    "dim_time": """
        SELECT
            hour_id,
            hour_id / 24 AS day,
            hour_id % 24 AS hour_of_day
        FROM (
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
    # one row per task
    "fact_batch_task": """
        SELECT
            job_name,
            task_name,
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
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bucket = boto3.resource("s3").Bucket(BUCKET)
    counts = []

    for table, select in WAREHOUSE_QUERIES.items():
        folder = f"warehouse/{table}/"

        # removing old tables and files so that this can be rerun
        execute(f"DROP TABLE IF EXISTS {table}")
        bucket.objects.filter(Prefix=folder).delete()

        execute(f"""
            CREATE TABLE {table}
            WITH (format = 'PARQUET', external_location = 's3://{BUCKET}/{folder}')
            AS {select}
        """)

        # size check
        rows = query(f"SELECT COUNT(*) AS n FROM {table}")["n"][0]
        counts.append({"table": table, "rows": rows})
        print(f"{table}: {rows} rows")

    pd.DataFrame(counts).to_csv(OUT_DIR / "row_counts.csv", index=False)


if __name__ == "__main__":
    run()
