"""Dawa Ledger tests: request ids, error tracking and the ping route."""
def test_every_answer_has_a_request_id(client):
    res = client.get('/api/health')
    assert len(res.headers['X-Request-ID']) == 32


def test_a_safe_id_is_kept(client):
    res = client.get('/api/health', headers={'X-Request-ID': 'abc-12345'})
    assert res.headers['X-Request-ID'] == 'abc-12345'


def test_an_unsafe_id_is_replaced(client):
    res = client.get('/api/health', headers={'X-Request-ID': 'no spaces!'})
    assert len(res.headers['X-Request-ID']) == 32
