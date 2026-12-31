"""Dawa Ledger tests: tokens travel in a header, never a cookie."""
from tests.factories import make_user


def test_login_sets_no_cookie(anon, session):
    make_user(session, email='mwende@dawa.example')
    response = anon.post('/api/auth/login', json={
        'email': 'mwende@dawa.example', 'password': 'Mwingi-test-2026'})
    assert 'Set-Cookie' not in response.headers


def test_write_without_the_header_is_401(anon):
    response = anon.post('/api/medicines/AMX-500/dispense',
                         json={'quantity': 21})
    assert response.status_code == 401
