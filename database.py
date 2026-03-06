"""
Database configuration for the Online Marketplace System.
Uses SQLite for simplicity (no external DB setup required).
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./marketplace.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False}, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency that provides a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables in the database."""
    from models import Seller, Product, Customer, Order, OrderItem, Payment  # noqa: F401
    Base.metadata.create_all(bind=engine)
