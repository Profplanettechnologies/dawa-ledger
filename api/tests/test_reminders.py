"""The daily expiry reminder: who gets it, and only once a day."""
from datetime import date

from tests.factories import make_batch, make_medicine, make_user


def stock(session):
    """One batch for the email, three that must stay out of it."""
    med = make_medicine(session, code='AMX-SYR')
    make_batch(session, med, batch_no='SOON', quantity=12,
               expires_on=date(2027, 4, 30))
    make_batch(session, med, batch_no='EMPTY', quantity=0,
               expires_on=date(2027, 4, 30))
    make_batch(session, med, batch_no='RECALLED', recalled=True,
               expires_on=date(2027, 4, 30))
    make_batch(session, med, batch_no='LATER',
               expires_on=date(2027, 5, 16))  # day 31


def remind(app):
    runner = app.test_cli_runner()
    return runner.invoke(
        args=['remind-expiring', '--today', '2027-04-15'])


def test_each_pharmacist_gets_one_summary(app, session, outbox):
    stock(session)
    mwende = make_user(session, role='pharmacist')
    make_user(session, role='technician')
    result = remind(app)
    assert result.exit_code == 0, result.output
    assert [m['To'] for m in outbox] == [mwende.email]
    body = outbox[0].get_content()
    assert 'SOON' in body and '12 left' in body
    for left_out in ('EMPTY', 'RECALLED', 'LATER'):
        assert left_out not in body


def test_a_second_run_the_same_day_sends_nothing(app, session,
                                                 outbox):
    stock(session)
    make_user(session, role='pharmacist')
    remind(app)
    result = remind(app)
    assert len(outbox) == 1  # the first run's email only
    assert 'already sent 1' in result.output
