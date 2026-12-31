"""Dawa Ledger: one engine for the whole program."""
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()  # copies the lines of .env into os.environ

engine = create_engine(
    os.environ['DATABASE_URL'],
    echo=os.environ.get('SQL_ECHO') == '1',  # print the SQL
)
