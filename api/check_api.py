"""Dawa Ledger API: call it in-process and count the SQL per request."""
from sqlalchemy import event
from sqlalchemy.engine import Engine

from app import create_app

statements: list[str] = []


@event.listens_for(Engine, 'before_cursor_execute')
def remember(conn, cursor, statement, parameters, context, many):
    statements.append(statement)


client = create_app().test_client()
for url in ['/api/medicines?per_page=40',
            '/api/batches?per_page=30',
            '/api/medicines/AMX-5',
            '/api/medicines?sort=size']:
    statements.clear()
    response = client.get(url)
    print(response.status_code, url, len(statements), 'queries')
    assert response.is_json, 'every answer is JSON'
