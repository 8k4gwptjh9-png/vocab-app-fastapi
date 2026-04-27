from sqlalchemy import Column, Integer, String, Float, DateTime
from app.database import Base
from datetime import datetime, timezone


class Word(Base):
    __tablename__ = "words"

    id = Column(Integer, primary_key=True, index=True)
    word = Column(String, index=True, nullable=False)
    meaning = Column(String, nullable=False)

    repetition = Column(Integer, default=0)
    interval = Column(Integer, default=1)
    easiness = Column(Float, default=2.5)

    next_review = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )