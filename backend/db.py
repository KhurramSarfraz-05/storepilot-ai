import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()


def get_connection():
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="storepilot",
        user="postgres",
        password=os.getenv("DB_PASSWORD"),
        row_factory=dict_row,
    )