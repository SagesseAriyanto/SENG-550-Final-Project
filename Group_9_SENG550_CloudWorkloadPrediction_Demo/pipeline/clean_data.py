"""Cleaning the raw tables based on the profiling results"""

from pathlib import Path

import boto3
import pandas as pd

from athena_client import execute, query

OUT_DIR = Path("results") / "tables" / "cleaning"
BUCKET = "seng550-cloud-traces"

# raw_machine_usage is an additional table that has already been cleaned
# each result is saved as a new cleaned table 
# 681200 seconds is equivalent to 8 days which is the length of our observed trace window

CLEAN_QUERIES = {
    "machine_meta": """
        SELECT
            machine_id,
            -- keeping the row but setting timestamps outside of the window to NULL 
            CASE WHEN time_stamp BETWEEN 0 AND 691200 THEN time_stamp END AS time_stamp,
            failure_domain_1,
            failure_domain_2,
            cpu_num,
            mem_size,
            status
        FROM raw_machine_meta
    """,
    "container_meta": """
        SELECT
            container_id,
            machine_id,
            time_stamp,
            app_du,
            -- fixing misspelled word 
            CASE WHEN status = 'unknow' THEN 'unknown' ELSE status END AS status,
            cpu_request,
            cpu_limit,
            mem_size
        -- keeping rows that have a positive mem_size and time stamp within the window
        FROM raw_container_meta
        WHERE mem_size > 0
          AND time_stamp BETWEEN 0 AND 691200
    """,
    "batch_task": """
        SELECT
            task_name,
            job_name,
            instance_num,
            task_type,
            status,
            start_time,
            -- setting all of the end times that are missing or earlier than the start times to NULL
            CASE WHEN end_time > 0 AND end_time >= start_time
                 THEN end_time END AS end_time,
            -- calculating the duration for cases where the end time is valid
            CASE WHEN end_time > 0 AND end_time >= start_time
                 THEN end_time - start_time END AS duration_sec,
            -- handling cases that have negative resource requests as missing
            CASE WHEN plan_cpu > 0 THEN plan_cpu END AS plan_cpu,
            CASE WHEN plan_mem > 0 THEN plan_mem END AS plan_mem
        FROM raw_batch_task
    """,
}


def run():
    """Creating each of the cleaned tables in Athena and recording raw vs clean counts."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bucket = boto3.resource("s3").Bucket(BUCKET)
    counts = []

    for name, select in CLEAN_QUERIES.items():
        table = f"clean_{name}"
        folder = f"curated/{table}/"

        # removing old tables and files so that the pipeline can be rerun
        execute(f"DROP TABLE IF EXISTS {table}")
        bucket.objects.filter(Prefix=folder).delete()

        # creating the clean table from the query storing the results as Parquet files in S3
        execute(f"""
            CREATE TABLE {table}
            WITH (format = 'PARQUET', external_location = 's3://{BUCKET}/{folder}')
            AS {select}
        """)

        # comparing row counts before and after cleaning
        raw_rows = query(f"SELECT COUNT(*) AS n FROM raw_{name}")["n"][0]
        clean_rows = query(f"SELECT COUNT(*) AS n FROM {table}")["n"][0]
        counts.append({"table": name, "raw_rows": raw_rows, "clean_rows": clean_rows})
        print(f"{table}: {raw_rows} -> {clean_rows} rows")

    # saving row count summary
    pd.DataFrame(counts).to_csv(OUT_DIR / "row_counts.csv", index=False)


if __name__ == "__main__":
    run()
