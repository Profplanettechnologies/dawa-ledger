"""Dawa Ledger tests: logging in, and who may do what."""
from tests.factories import make_user

NEW = {'code': 'NTF-100', 'name': 'Nitrofurantoin', 'form': 'capsule',
       'unit_price': '4.00', 'reorder_level': 100}


def test_technician_cannot_add_a_medicine(technician):
    response = technician.post('/api/medicines', json=NEW)
    assert response.status_code == 403
    assert response.json == {'error': 'Needs the pharmacist role'}


def test_wrong_passwords_are_401_then_429(anon, session):
    # the counts last the whole run: an email no other test uses
    make_user(session, email='guess-target@dawa.example')
    login = {'email': 'guess-target@dawa.example',
             'password': 'wrong-2026'}
    for _ in range(5):
        response = anon.post('/api/auth/login', json=login)
        assert response.status_code == 401
    assert response.json == {'error': 'Wrong email or password'}
    sixth = anon.post('/api/auth/login', json=login)
    assert sixth.status_code == 429
    assert sixth.json == {
        'error': 'Too many wrong passwords. Wait a minute.'}
