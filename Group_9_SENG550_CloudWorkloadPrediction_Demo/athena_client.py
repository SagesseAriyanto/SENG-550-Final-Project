"""Connects local python environment to AWS Athena."""
import os

from dotenv import load_dotenv
from pyathena import connect
from pyathena.pandas.cursor import PandasCursor

# loading the AWS region, db name and S3 results folder from env
load_dotenv()

# shared connection 
cursor = connect(
    # S3 folder where Athena writes all query results
    s3_staging_dir=os.environ["ATHENA_S3_STAGING"],
    region_name=os.environ["AWS_REGION"],
    # default database so tables can be referenced without needed prefixes
    schema_name=os.environ["ATHENA_DATABASE"],
    # results returned as pandas DataFrames
    cursor_class=PandasCursor,
).cursor()


def query(sql):
    """Run a query and return the result as a pandas DataFrame"""
    return cursor.execute(sql).as_pandas()


def execute(sql):
    """Run a statement that doesn't return a result"""
    cursor.execute(sql)


def load_table(table, limit=None):
    """Load a table into pandas with an option to limit the number of rows"""
    sql = f"SELECT * FROM {table}"
    if limit:
        sql += f" LIMIT {limit}"
    return query(sql)

# test connection to Athena 
if __name__ == "__main__":
    print(query("SELECT 1 AS ok"))
