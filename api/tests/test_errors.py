"""Dawa Ledger tests: failures answer 404, 409 and 400."""
from tests.factories import make_medicine


def test_unknown_code_is_404(client):
    response = client.get('/api/medicines/NOPE-1')
    assert response.status_code == 404
    assert response.json == {'error': 'No medicine with code NOPE-1'}


def test_duplicate_code_is_409(client, session):
    make_medicine(session, code='AMX-500')
    body = {'code': 'AMX-500', 'name': 'Amoxicillin', 'form': 'capsule',
            'unit_price': '6.50', 'reorder_level': 200}
    response = client.post('/api/medicines', json=body)
    assert response.status_code == 409
    assert response.json['details'] == [
        {'field': 'code',
         'message': 'A medicine with this code already exists'}]
    assert client.get('/api/medicines').json['total'] == 1


def test_bad_body_is_400_with_details(client):
    body = {'code': 'amx 500', 'name': 'Amoxicillin', 'form': 'capsule',
            'unit_price': '-1', 'reorder_level': 200, 'price': 3}
    response = client.post('/api/medicines', json=body)
    assert response.status_code == 400
    fields = [d['field'] for d in response.json['details']]
    assert fields == ['code', 'unit_price', 'price']
