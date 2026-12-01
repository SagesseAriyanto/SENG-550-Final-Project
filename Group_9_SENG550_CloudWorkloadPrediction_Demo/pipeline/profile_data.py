"""Profiling the raw data before performing transformations"""

from pathlib import Path

from athena_client import query

OUT_DIR = Path("results") / "tables" / "profile"

# 691200 is equivalent to 8 days in seconds the window used for valid data 

# each query is saved as a csv file 
QUERIES = {
    # listing the columns and data types of every raw table
    "columns": """
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'seng550'
          AND table_name LIKE 'raw_%'
        ORDER BY table_name
    """,
    # checking machine_meta for duplicates, missing ids and invalid values
    "machine_meta": """
        SELECT
            COUNT(*) AS row_count,
            COUNT(DISTINCT machine_id) AS machines,
            -- rows that have the same machine_id and time_stamp 
            COUNT(*) - COUNT(DISTINCT (machine_id, time_stamp)) AS duplicates,
            -- ids that are NULL or blank 
            count_if(NULLIF(TRIM(machine_id), '') IS NULL) AS missing_machine_id,
            -- values that are missing (NULL or negative)
            count_if(cpu_num IS NULL OR cpu_num <= 0) AS bad_cpu_num,
            count_if(mem_size IS NULL OR mem_size <= 0) AS bad_mem_size,
            -- timestamps outside of the window (NULLs are included)
            count_if(time_stamp < 0 OR time_stamp > 691200) AS bad_time_stamp
        FROM raw_machine_meta
    """,
    "container_meta": """
        SELECT
            COUNT(*) AS row_count,
            COUNT(DISTINCT container_id) AS containers,
            -- rows that have the same container_id and time_stamp 
            COUNT(*) - COUNT(DISTINCT (container_id, time_stamp)) AS duplicates,
            -- ids that are NULL or blank 
            count_if(NULLIF(TRIM(container_id), '') IS NULL) AS missing_container_id,
            count_if(NULLIF(TRIM(machine_id), '') IS NULL) AS missing_machine_id,
            -- values that are missing (NULL or negative)
            count_if(cpu_request IS NULL OR cpu_request <= 0) AS bad_cpu_request,
            count_if(mem_size IS NULL OR mem_size <= 0) AS bad_mem_size,
            -- timestamps outside of the window (NULLs are included)
            count_if(time_stamp < 0 OR time_stamp > 691200) AS bad_time_stamp
        FROM raw_container_meta
    """,
    "batch_task": """
        SELECT
            COUNT(*) AS row_count,
            COUNT(DISTINCT job_name) AS jobs,
            -- rows that repeat the same job_name and task_name
            COUNT(*) - COUNT(DISTINCT (job_name, task_name)) AS duplicates,
            -- names that are NULL or blank 
            count_if(NULLIF(TRIM(task_name), '') IS NULL) AS missing_task_name,
            count_if(NULLIF(TRIM(job_name), '') IS NULL) AS missing_job_name,
            -- values that are missing (NULL or negative)
            count_if(plan_cpu IS NULL OR plan_cpu <= 0) AS bad_plan_cpu,
            count_if(plan_mem IS NULL OR plan_mem <= 0) AS bad_plan_mem,
            count_if(end_time IS NULL OR end_time <= 0) AS bad_end_time,
            -- tasks with a valid end time that is earlier than the start time
            count_if(end_time > 0 AND end_time < start_time) AS end_before_start
        FROM raw_batch_task
    """,
    # counting each status value in all tables (outer join is used to keep statuses that don't show in all tables)
    "status_values": """
        WITH m AS (
            SELECT status, COUNT(*) AS machine_rows
            FROM raw_machine_meta GROUP BY status
        ),
        c AS (
            SELECT status, COUNT(*) AS container_rows
            FROM raw_container_meta GROUP BY status
        ),
        t AS (
            SELECT status, COUNT(*) AS task_rows
            FROM raw_batch_task GROUP BY status
        )
        SELECT status, machine_rows, container_rows, task_rows
        FROM m
        FULL OUTER JOIN c USING (status)
        FULL OUTER JOIN t USING (status)
        ORDER BY status
    """,
    # counting the machine_ids used in container_meta that do not exist in machine_meta
    "containers_missing_machine": """
    SELECT COUNT(DISTINCT c.machine_id) AS unknown_machines
    FROM raw_container_meta c
    WHERE NOT EXISTS (
        SELECT 1 FROM raw_machine_meta m
        WHERE m.machine_id = c.machine_id
    )
    """,
}


def run():
    """Running each profiling query, saving the results to CSV and printing them."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, sql in QUERIES.items():
        df = query(sql)
        df.to_csv(OUT_DIR / f"{name}.csv", index=False)
        print(f"\n{name}\n{df}")


if __name__ == "__main__":
    run()
