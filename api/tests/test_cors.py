"""Dawa Ledger tests: which front ends may read the answers."""


def test_only_listed_origins_may_read(client):
    mine = {'Origin': 'http://localhost:5173'}
    other = {'Origin': 'http://localhost:5174'}
    ok = client.get('/api/medicines', headers=mine)
    assert ok.headers['Access-Control-Allow-Origin'] == mine['Origin']
    refused = client.get('/api/medicines', headers=other)
    assert refused.status_code == 200  # Flask still answers
    assert 'Access-Control-Allow-Origin' not in refused.headers
