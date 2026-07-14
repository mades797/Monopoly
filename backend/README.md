# Backend (FastAPI)

## Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Database setup (SQLite)

No server to install or database to create — SQLite stores everything in
a single file (`monopoly.db`, created automatically in `backend/`).

1. (Optional) Copy `.env.example` to `.env` if you want to change the DB
   file path:
   ```
   DATABASE_URL=sqlite:///./monopoly.db
   ```
2. Run migrations:
   ```bash
   alembic upgrade head
   ```

The app also creates tables automatically on startup as a dev convenience
(`Base.metadata.create_all` in `app/main.py`), but Alembic is the source of
truth going forward — after changing `app/models.py`, generate a new
migration instead of relying on that:
```bash
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```

Note: because SQLite can't run `ALTER TABLE ... ADD CONSTRAINT`, the
`Game.current_turn_player_id → Player.id` link is enforced at the
application layer rather than as a DB foreign key (see the comment in
`app/models.py`). Everything else is a normal FK.

## Run (dev)

```bash
uvicorn app.main:app --reload --port 8000
```

- API base: http://localhost:8000
- Interactive docs (Swagger UI): http://localhost:8000/docs
- Health check: http://localhost:8000/api/health

## Project structure

```
backend/
  app/
    __init__.py
    main.py         # FastAPI app, routes, CORS config, table creation on startup
    database.py     # SQLAlchemy engine/session setup
    models.py       # Game, Player, Property ORM models
  alembic/
    env.py
    script.py.mako
    versions/
      0001_initial.py   # creates game, player, property tables
  alembic.ini
  requirements.txt
  .env.example
```

### Data model

- **Game** — one row per game session (`join_code`, `status`, `current_turn_player_id`)
- **Player** — belongs to a `Game` (`game_id`), tracks `balance`, board `position`, `turn_order`, `in_jail`, `is_bankrupt`
- **Property** — belongs to a `Game` (`game_id`), one of the 40 board tiles (`board_position`), tracks `owner_id` (nullable, points to `Player`), `color_group`, `houses`, `is_mortgaged`

Properties and players are scoped per-game (via `game_id`) rather than
global, so the same board layout can be reused across multiple concurrent
games with independent ownership state.

Add new routes in `app/main.py`, or split into an `app/routers/` package
as the app grows (e.g. `app/routers/users.py`, then
`app.include_router(users.router)` in `main.py`).
