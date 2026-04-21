from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./ocean.db"

<<<<<<< Updated upstream
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
=======
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://ocean_user:ocean_secure_password@localhost:5433/ocean_db"
)

# SQLite fallback path (same directory as project root)
_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQLITE_URL = f"sqlite:///{os.path.join(_PROJECT_DIR, 'ocean_demo.db')}"

engine = None
SessionLocal = None

def _init_engine():
    """Initialize DB engine. Falls back to SQLite when PostgreSQL is unavailable."""
    global engine, SessionLocal

    if engine is not None and SessionLocal is not None:
        return

    # Try PostgreSQL first
    try:
        candidate_engine = create_engine(
            DATABASE_URL,
            pool_pre_ping=True,
            echo=False,
            future=True
        )
        with candidate_engine.connect():
            pass

        engine = candidate_engine
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        print("Connected to PostgreSQL database.")
    except Exception as e:
        print(f"PostgreSQL unavailable ({type(e).__name__}), falling back to SQLite.")
        engine = create_engine(SQLITE_URL, echo=False, future=True,
                               connect_args={"check_same_thread": False})
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
>>>>>>> Stashed changes

def init_db():
    from backend.models import OceanMetrics
    Base.metadata.create_all(bind=engine)

def get_db():
<<<<<<< Updated upstream
=======
    """FastAPI DB dependency."""
    _init_engine()
    if SessionLocal is None:
        raise RuntimeError("Database session factory is not initialized.")
>>>>>>> Stashed changes
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()