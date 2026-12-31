"""Dawa Ledger tests: logging in, and who may do what."""
NEW = {'code': 'NTF-100', 'name': 'Nitrofurantoin', 'form': 'capsule',
       'unit_price': '4.00', 'reorder_level': 100}


def test_technician_cannot_add_a_medicine(technician):
    response = technician.post('/api/medicines', json=NEW)
    assert response.status_code == 403
    assert response.json == {'error': 'Needs the pharmacist role'}
