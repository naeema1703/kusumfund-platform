# Import SQLAlchemy tools to connect and manage the database
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Path to our local SQLite database file
SQLALCHEMY_DATABASE_URL = "sqlite:///./kusumfund.db"

# Create the database engine (check_same_thread is needed for SQLite in FastAPI)
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Creates a new database session for each incoming API request
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class that our database tables (models) will inherit from
Base = declarative_base()

# Opens a database session for a request and safely closes it afterward
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
