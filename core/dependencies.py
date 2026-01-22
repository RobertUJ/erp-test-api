"""FastAPI dependency injection."""

from typing import Annotated, Generator

from fastapi import Depends
from sqlmodel import Session

from core.db import engine


def get_db() -> Generator[Session, None, None]:
    """Yield a database session."""
    with Session(engine) as session:
        yield session


DBSession = Annotated[Session, Depends(get_db)]
