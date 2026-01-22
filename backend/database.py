from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Connects to a local file named 'pazar.db'
SQLALCHEMY_DATABASE_URL = "sqlite:///./pazar.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def init_db():
    # Creates the tables (users, items) if they don't exist
    Base.metadata.create_all(bind=engine)