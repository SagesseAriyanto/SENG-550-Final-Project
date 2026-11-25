"""Run the data pipeline."""

from athena_client import load_table
from pipeline import clean_data, galaxy_schema, profile_data


def main():

    profile_data.run()
    clean_data.run()
    galaxy_schema.run()

    print("loading tables into pandas")
    for table in ["dim_machine", "dim_time"]:
        df = load_table(table)
        print(f"{table}: {len(df)} rows")
        print(df.head())


if __name__ == "__main__":
    main()
