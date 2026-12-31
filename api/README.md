# Dawa Ledger API

## Set up

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Rebuild the database

    (cd ../week1-dawa && psql -d dawa -f day1.sql -f seed.sql \
      -f day3.sql -f day4.sql -f day5.sql)
