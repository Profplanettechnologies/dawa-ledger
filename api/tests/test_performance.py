"""Query counts: an N+1 returns as a failing test, not a slow page."""
from tests.factories import make_dispensing, make_medicine


def test_the_dispensing_log_uses_three_queries(client, session,
                                               queries):
    for _ in range(30):  # 30 rows, 30 different medicines
        make_dispensing(session, make_medicine(session))
    queries.clear()  # count the request only
    response = client.get('/api/dispensings?limit=30')
    assert len(response.json['items']) == 30
    # the staff member, the page, the medicines
    assert len(queries) == 3, '\n\n'.join(queries)
