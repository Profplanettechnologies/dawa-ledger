"""Send one test email: python3 mail_check.py ADDRESS"""
import sys

import mailer
from app import create_app

app = create_app()
with app.app_context():  # mailer reads its settings from the app
    message = mailer.build(sys.argv[1], 'Dawa Ledger test',
                           'If you can read this, email works.')
    mailer.send(message)
    print('Handed to', app.config['MAIL_HOST'])
