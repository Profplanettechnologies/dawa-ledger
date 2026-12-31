"""Dawa Ledger tests: GET and POST /api/medicines."""
from datetime import date

from tests.factories import make_batch, make_medicine

AMOXICILLIN = {'code': 'AMX-500', 'name': 'Amoxicillin',
               'form': 'capsule', 'strength': '500 mg',
               'unit_price': '6.50', 'reorder_level': 200}


def test_empty_list(client):
    response = client.get('/api/medicines')
    assert response.status_code == 200
    assert response.json['items'] == []
    assert response.json['total'] == 0


def test_create_then_get(client):
    response = client.post('/api/medicines', json=AMOXICILLIN)
    assert response.status_code == 201
    got = client.get('/api/medicines/AMX-500').json
    assert got['unit_price'] == '6.50'  # Decimal as a string


def test_pages_never_repeat_a_row(client, session):
    for _ in range(25):
        make_medicine(session, name='Paracetamol')  # all tie
    seen = []
    for page in range(1, 10):  # 9 pages of 3
        body = client.get(f'/api/medicines?per_page=3&page={page}').json
        seen += [item['code'] for item in body['items']]
    assert (body['total'], body['pages']) == (25, 9)
    assert len(set(seen)) == 25  # every code, none twice


def test_low_stock_counts_only_usable_batches(client, session):
    med = make_medicine(session, code='LOW-1', reorder_level=100)
    make_batch(session, med, quantity=40)
    make_batch(session, med, quantity=500, recalled=True)
    make_batch(session, med, quantity=500, expires_on=date(2027, 2, 28))
    url = '/api/medicines?low_stock=true&as_of=2027-03-15'
    items = client.get(url).json['items']
    assert [(i['code'], i['usable']) for i in items] == [('LOW-1', 40)]
