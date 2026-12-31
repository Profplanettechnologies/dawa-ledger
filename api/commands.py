"""Dawa Ledger: commands run outside any request, by hand or cron."""
import logging
from datetime import date, timedelta

import click
from sqlalchemy import select
from sqlalchemy.orm import selectinload

import mailer
from app import db
from models import Batch, SentReminder, User

log = logging.getLogger(__name__)
DAYS_AHEAD = 30


def expiring(today: date) -> list[Batch]:
    """Batches with stock, not recalled, expiring within 30 days."""
    last = today + timedelta(days=DAYS_AHEAD)
    stmt = (
        select(Batch)
        .options(selectinload(Batch.medicine))
        .where(Batch.expires_on.between(today, last))
        .where(Batch.quantity > 0, Batch.recalled.is_(False))
        .order_by(Batch.expires_on, Batch.batch_no)
    )
    return list(db.session.scalars(stmt))


def summary(name: str, lines: list[str]) -> str:
    return '\n'.join([
        f'Good morning {name},', '',
        f'These batches expire in the next {DAYS_AHEAD} days:',
        '', *lines, '',
        'Dispense these first, or return them to the supplier.',
        'Dawa Ledger'])


def add_commands(app):
    @app.cli.command('remind-expiring')
    @click.option('--today', type=click.DateTime(['%Y-%m-%d']),
                  help='Run as if it were this day (YYYY-MM-DD).')
    def remind_expiring(today):
        """Email each pharmacist the batches that expire soon."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s %(levelname)s %(name)s: %(message)s')
        day = today.date() if today else date.today()
        lines = [f'{b.expires_on}  {b.medicine.code:<8} '
                 f'{b.batch_no:<8} {b.quantity:>5} left'
                 for b in expiring(day)]
        if not lines:
            click.echo('Nothing expires soon: no emails.')
            return
        people = db.session.execute(
            select(User.id, User.email, User.full_name)
            .where(User.role == 'pharmacist').order_by(User.id)).all()
        sent = skipped = failed = 0
        for person in people:
            done = select(SentReminder.id).where(
                SentReminder.user_id == person.id,
                SentReminder.kind == 'expiring',
                SentReminder.sent_on == day)
            if db.session.scalar(done) is not None:
                skipped += 1  # this person already has today's email
                continue
            db.session.add(SentReminder(
                user_id=person.id, kind='expiring', sent_on=day))
            db.session.flush()  # claim the day before sending
            message = mailer.build(
                person.email, f'Expiring soon: {len(lines)} batches',
                summary(person.full_name, lines))
            try:
                mailer.send(message)
            except OSError as e:
                db.session.rollback()  # unclaimed: a rerun tries again
                log.warning('Reminder to user %s failed: %s',
                            person.id, e)
                failed += 1
                continue
            db.session.commit()
            log.info('Reminder sent to user %s: %s batches',
                     person.id, len(lines))
            sent += 1
        click.echo(f'Sent {sent}, already sent {skipped}, '
                   f'failed {failed}.')
        if failed:
            raise click.ClickException('Run it again to retry.')
