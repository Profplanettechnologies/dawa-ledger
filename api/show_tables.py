"""Print the CREATE TABLE that each mapped class describes."""
from sqlalchemy.schema import CreateTable

from db import engine
from models import Base

for table in Base.metadata.sorted_tables:
    print(CreateTable(table).compile(engine))
