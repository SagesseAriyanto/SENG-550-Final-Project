"""Run the data pipeline."""

from athena_client import load_table
from pipeline import clean_data, galaxy_schema, profile_data


def main():
    """ 
    Run each pipeline step in order and preview the dim tables
    1. profile raw tables to identify data quality issues
    2. create the clean_tables from the raw tables
    3. build the dimension and fact tables from the clean_tables
    """

    profile_data.run()
    clean_data.run()
    galaxy_schema.run()

    # validating that the dim tables can be loaded into pandas
    print("loading tables into pandas")
    for table in ["dim_machine", "dim_time"]:
        df = load_table(table)
        print(f"{table}: {len(df)} rows")
        print(df.head())


if __name__ == "__main__":
    main()
