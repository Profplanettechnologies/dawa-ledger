"""Pin today's answers before the refactor (characterisation)."""
from decimal import Decimal

import pytest

from tests.factories import make_medicine


@pytest.fixture
def three(session):
    make_medicine(session, code='AMX-SYR', form='syrup',
                  unit_price=Decimal('95.00'))
    make_medicine(session, code='IBU-400', unit_price=Decimal('1.20'))
    make_medicine(session, code='ZNC-20', unit_price=Decimal('2.00'))


@pytest.mark.parametrize('ask, codes', [
    ('sort=-price', ['AMX-SYR', 'ZNC-20', 'IBU-400']),
    ('form=syrup', ['AMX-SYR']),
    ('q=-4', ['IBU-400']),  # matches the code only
])
def test_medicine_list_answers(client, three, ask, codes):
    items = client.get(f'/api/medicines?{ask}').json['items']
    assert [m['code'] for m in items] == codes


def test_unknown_medicine_filter_is_422(client):
    response = client.get('/api/batches?medicine=NOPE-1')
    assert response.status_code == 422
    assert response.json == {'error': 'No medicine with code NOPE-1'}
