"""Dawa Ledger tests: searches with apostrophes and wildcards."""
from models import Supplier
from tests.factories import make_batch, make_medicine


def test_supplier_with_apostrophes(client, session):
    med = make_medicine(session)
    nganga = Supplier(name="Ng'ang'a Pharmaceuticals", town='Thika')
    make_batch(session, med, batch_no='NG1', supplier=nganga)
    make_batch(session, med, batch_no='KE1')  # another supplier
    response = client.get('/api/batches',
                          query_string={'supplier': "ng'ang'a"})
    assert [b['batch_no'] for b in response.json['items']] == ['NG1']


def test_underscores_are_letters(client, session):
    make_medicine(session, name='Paracetamol')
    response = client.get('/api/medicines', query_string={'q': '__'})
    assert response.json['total'] == 0  # not "any two letters"
