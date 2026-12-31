"""Dawa Ledger tests: fixtures every test file can use."""
import os

import pytest
from flask_jwt_extended import create_access_token
from sqlalchemy import event, make_url
from sqlalchemy.orm import scoped_session, sessionmaker

import mailer
from app import create_app, db
from tests.factories import make_user

TEST_URL = os.environ.get('TEST_DATABASE_URL', '')
NAME = make_url(TEST_URL).database if TEST_URL else None
if not (NAME or '').endswith('_test'):  # never dawa itself
    pytest.exit('TEST_DATABASE_URL must name a ..._test database')
os.environ['DATABASE_URL'] = TEST_URL  # any app made here uses it
SAVEPOINTS = ('SAVEPOINT', 'RELEASE', 'ROLLBACK')


@pytest.fixture(scope='session')
def app():
    return create_app({'TESTING': True,
                       'SQLALCHEMY_DATABASE_URI': TEST_URL,
                       'JWT_SECRET_KEY': 'test-only-' + 'k' * 32})


@pytest.fixture
def session(app):
    with app.app_context():
        connection = db.engine.connect()
    outer = connection.begin()  # the test's own transaction
    make = sessionmaker(bind=connection,
                        join_transaction_mode='create_savepoint')
    real = db.session
    db.session = scoped_session(make)  # requests use the connection
    test_session = make()  # the test's own session
    yield test_session
    test_session.close()  # after the test, pass or fail
    db.session = real
    outer.rollback()  # nothing the test did is kept
    connection.close()


def signed_in(app, user):  # a client sending a token
    client = app.test_client()
    with app.app_context():
        token = create_access_token(identity=str(user.id))
    client.environ_base['HTTP_AUTHORIZATION'] = f'Bearer {token}'
    return client


@pytest.fixture
def client(app, session):  # a pharmacist, so Week 2's tests pass
    return signed_in(app, make_user(session, role='pharmacist'))


@pytest.fixture
def technician(app, session):
    return signed_in(app, make_user(session, role='technician'))


@pytest.fixture
def anon(app, session):
    return app.test_client()


@pytest.fixture
def queries(app):
    """The SQL statements sent while the test runs, in order."""
    sent: list[str] = []

    def remember(conn, cursor, statement, *rest):
        if not statement.startswith(SAVEPOINTS):  # the test's own
            sent.append(statement)

    with app.app_context():
        engine = db.engine
    event.listen(engine, 'before_cursor_execute', remember)
    yield sent
    event.remove(engine, 'before_cursor_execute', remember)


@pytest.fixture
def outbox(monkeypatch):
    """The messages the code tried to send. Nothing leaves the laptop."""
    sent = []
    monkeypatch.setattr(mailer, 'send', sent.append)
    return sent
