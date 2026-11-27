from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from fastapi import HTTPException
import os
import threading
import time

SQLALCHEMY_DATABASE_URL = os.environ.get("DATABASE_URL")
if not SQLALCHEMY_DATABASE_URL:
    SQLALCHEMY_DATABASE_URL = "sqlite:///./moneymap.db"
    if os.environ.get("RENDER"):
        # Render's disk is wiped on every deploy and restart, so a SQLite file
        # there silently loses all user data. Shout about it in the logs.
        print("WARNING: DATABASE_URL is not set — falling back to SQLite on Render's temporary disk. ALL DATA WILL BE LOST ON RESTART.", flush=True)

if SQLALCHEMY_DATABASE_URL.startswith("postgres://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgres://", "postgresql://", 1)

IS_SQLITE = SQLALCHEMY_DATABASE_URL.startswith("sqlite")

if IS_SQLITE:
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        # Test each pooled connection with a cheap ping before handing it to a
        # request. Without this, a connection the database (or a proxy in
        # front of it) has silently dropped is reused and the request fails
        # with "server closed the connection unexpectedly".
        pool_pre_ping=True,
        # Replace connections before hosted Postgres / PgBouncer idle timeouts
        # (typically ~5 min) can close them from the other side.
        pool_recycle=280,
        pool_size=5,
        max_overflow=5,
        pool_timeout=10,  # wait at most 10s for a free connection, then fail fast
        connect_args={
            "connect_timeout": 10,  # don't hang forever if the database is unreachable
            "keepalives": 1,
            "keepalives_idle": 30,
            "keepalives_interval": 10,
            "keepalives_count": 3,
        },
    )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Set once tables and migrations are in place. Until then, requests get a
# clean 503 instead of half-working against a missing schema.
db_ready = threading.Event()

def get_db():
    if not db_ready.is_set():
        raise HTTPException(
            status_code=503,
            detail="The database is starting up or temporarily unavailable — please try again in a moment.",
            headers={"Retry-After": "10"},
        )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_db_connection() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False

# Tables whose rows are always looked up by user_id. Indexing it turns every
# per-user query from a full-table scan into a direct lookup.
USER_ID_TABLES = ["income", "expenses", "loans", "recurring", "budget_targets", "savings_goals"]

def run_lightweight_migrations():
    """There's no migration framework (e.g. Alembic) in this project, and
    Base.metadata.create_all() only creates tables that don't exist yet —
    it never alters an existing table. So when a new column or index is added
    to an existing model, it has to be added here explicitly or it will
    silently be missing from the real database. Safe to call on every
    startup: each step checks first and does nothing if already applied."""
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    if "users" in tables:
        columns = [c["name"] for c in inspector.get_columns("users")]
        if "role" not in columns:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE users ADD COLUMN role VARCHAR DEFAULT 'individual'"))

    # Names match what SQLAlchemy generates for index=True (ix_<table>_<column>),
    # so brand-new databases created by create_all() end up identical.
    indexes = [(t, "user_id") for t in USER_ID_TABLES] + [("advisor_clients", "advisor_id"), ("advisor_invites", "advisor_id")]
    with engine.begin() as conn:
        for table, column in indexes:
            if table in tables:
                conn.execute(text(f"CREATE INDEX IF NOT EXISTS ix_{table}_{column} ON {table} ({column})"))

def init_db():
    Base.metadata.create_all(bind=engine)
    run_lightweight_migrations()
    db_ready.set()

def init_db_with_retry(stop: threading.Event, max_delay: float = 10.0):
    """Runs init_db() until it succeeds, backing off between attempts. Runs in
    a background thread so the web server starts (and answers /health) even
    while the database is down, then recovers on its own once the database
    is reachable — instead of crashing and being restart-looped by Render."""
    delay = 1.0
    attempt = 1
    while not stop.is_set():
        try:
            init_db()
            print(f"Database ready (attempt {attempt}).", flush=True)
            return
        except Exception as e:
            print(f"Database not reachable (attempt {attempt}, {type(e).__name__}); retrying in {delay:.0f}s.", flush=True)
            stop.wait(delay)
            delay = min(delay * 2, max_delay)
            attempt += 1
