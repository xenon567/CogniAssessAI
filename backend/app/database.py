"""
Database configuration and models
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, JSON, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database URL from environment or use SQLite for development
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./cogniassess.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class Session(Base):
    """Assessment session"""
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    
    # Demographic information
    name = Column(String)
    age = Column(Integer)
    occupation = Column(String)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    completed = Column(Integer, default=0)  # Boolean as int for SQLite


class Analysis(Base):
    """Individual question analysis"""
    __tablename__ = "analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    question_id = Column(String)
    transcript = Column(Text)
    duration = Column(Float)
    
    # Audio features
    audio_features = Column(JSON)
    
    # Transcription with filler word detection
    transcription_data = Column(JSON)
    
    # Video emotions
    emotions = Column(JSON)
    
    # Text analysis
    semantic_analysis = Column(JSON)
    
    # Calculated scores
    domain_score = Column(Float)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class CognitiveScore(Base):
    """Final cognitive assessment scores"""
    __tablename__ = "cognitive_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True)
    
    analytical_reasoning = Column(Float)
    critical_thinking = Column(Float)
    communication = Column(Float)
    emotional_intelligence = Column(Float)
    adaptability = Column(Float)
    overall_score = Column(Float)
    
    qualitative_feedback = Column(Text)
    overall_state = Column(String)
    recommendations = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.utcnow)


# Create all tables
def init_db():
    Base.metadata.create_all(bind=engine)


# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
