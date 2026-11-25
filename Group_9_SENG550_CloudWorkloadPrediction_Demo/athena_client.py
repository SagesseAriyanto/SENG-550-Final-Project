# connects local python environment to AWS athena.
import os

from dotenv import load_dotenv
from pyathena import connect
from pyathena.pandas.cursor import PandasCursor

load_dotenv()

cursor = connect(
    s3_staging_dir=os.environ["ATHENA_S3_STAGING"],
    region_name=os.environ["AWS_REGION"],
    schema_name=os.environ["ATHENA_DATABASE"],
    cursor_class=PandasCursor,
).cursor()


def query(sql):
    """Run a query and return the result"""
    return cursor.execute(sql).as_pandas()


def execute(sql):
    """Create or drop a table"""
    cursor.execute(sql)


def load_table(table, limit=None):
    """Load a table into pandas"""
    sql = f"SELECT * FROM {table}"
    if limit:
        sql += f" LIMIT {limit}"
    return query(sql)


if __name__ == "__main__":
    print(query("SELECT 1 AS ok"))
