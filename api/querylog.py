"""Dawa Ledger: remember every SQL statement the engine sends."""
from sqlalchemy import event

from db import engine

statements: list[str] = []


@event.listens_for(engine, 'before_cursor_execute')
def remember(conn, cursor, statement, parameters, context, many):
    statements.append(statement)
