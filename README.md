# Esports Tournament Platform

A Django web application for running esports tournaments: create tournaments per
game, let players register (capacity-limited, no duplicates), record match
results, and show an **automatically computed live leaderboard**.

The interesting design decision is that standings are **derived from match
results**, not stored as a mutable counter — so the leaderboard can never drift
out of sync with what actually happened on the server (`tournaments/ranking.py`).

---

## Features

- Browse tournaments with game, date, status and remaining slots.
- Register a player by handle — enforced at the database level to prevent
  duplicate sign-ups (`unique_together`) and over-capacity registration.
- Record matches (including draws) via the Django admin.
- Live leaderboard: points (win = 3, draw = 1), tie-broken by wins then losses.
- Django admin for managing games, tournaments, players and matches.
- Unit tests covering registration rules and leaderboard maths.

## Tech stack

- **Django 5** (Python), **SQLite** for development.
- Server-rendered templates (no build step).

---

## Architecture

```
esports/            project config (settings, root urls, wsgi)
tournaments/
  models.py         Game, Player, Tournament, Registration, Match
  ranking.py        leaderboard() — derives standings from Match rows
  views.py          list / detail / register / leaderboard
  urls.py           app routes
  admin.py          admin registration with inlines
  tests.py          registration + leaderboard tests
  templates/        server-rendered HTML
  management/commands/seed_demo.py   demo data loader
```

**Data model:** a `Tournament` belongs to a `Game`; `Player`s join through a
`Registration` (the through-table that carries the uniqueness + timestamp).
`Match` rows reference two players and an optional `winner`; `ranking.py`
aggregates those rows into standings on demand.

---

## Run it

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_demo          # optional: demo tournament + results
python manage.py createsuperuser    # to use the admin
python manage.py runserver
```

Then open http://127.0.0.1:8000/ (and /admin/ for management).

Run the tests:

```bash
python manage.py test
```

---

## What I learned building this

- Modelling a many-to-many relationship with a **through model**
  (`Registration`) to attach data and a uniqueness constraint to the link.
- Keeping derived data (the leaderboard) **computed, not stored**, so it can't
  become inconsistent — and doing the aggregation efficiently.
- Enforcing business rules at the right layer: DB constraint for duplicates,
  view logic for capacity/closed-registration, model `clean()` for match
  validity.
