"""Running the ELT pipeline"""
# calls 3 scripts in order to Athena: raw_data_profiling, data_cleaning, galaxy_schema

from sql.transform import data_cleaning, galaxy_schema, raw_data_profiling
from src.athena_connection import load_table


def main():

    raw_data_profiling.run()
    data_cleaning.run()
    galaxy_schema.run()

    print("loading tables into pandas")
    for table in ["dim_machine", "dim_time"]:
        df = load_table(table)
        print(f"{table}: {len(df)} rows")
        print(df.head())


if __name__ == "__main__":
    main()
