"""
Database module for Recruiter Pro AI
Handles PostgreSQL connections and operations
"""
import os
from typing import Optional
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ARRAY, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Create declarative base
Base = declarative_base()

# ============================================
# Database Models
# ============================================

class MatchHistory(Base):
    """Match history table model."""
    __tablename__ = "match_history"
    
    id = Column(Integer, primary_key=True, index=True)
    cv_text = Column(Text, nullable=False)
    job_id = Column(String(255), nullable=False, index=True)
    job_title = Column(String(500))
    match_score = Column(Float, index=True)
    skill_match = Column(Float)
    experience_match = Column(Float)
    education_match = Column(Float)
    matched_skills = Column(ARRAY(String))
    missing_skills = Column(ARRAY(String))
    recommendations = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "job_id": self.job_id,
            "job_title": self.job_title,
            "match_score": self.match_score,
            "skill_match": self.skill_match,
            "experience_match": self.experience_match,
            "education_match": self.education_match,
            "matched_skills": self.matched_skills,
            "missing_skills": self.missing_skills,
            "recommendations": self.recommendations,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


# ============================================
# Database Connection Manager
# ============================================

class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self):
        self.database_url = os.getenv("DATABASE_URL")
        self.engine = None
        self.SessionLocal = None
        
        if self.database_url:
            self._initialize_engine()
        else:
            logger.warning("DATABASE_URL not found in environment variables")
    
    def _initialize_engine(self):
        """Initialize database engine."""
        try:
            # Create engine with connection pooling
            self.engine = create_engine(
                self.database_url,
                pool_pre_ping=True,  # Test connections before using
                pool_recycle=3600,   # Recycle connections after 1 hour
                pool_size=5,         # Keep 5 connections in the pool
                max_overflow=10,     # Allow up to 10 overflow connections
                echo=False           # Set to True for SQL query logging
            )
            
            # Create session factory
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            
            logger.info("Database engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize database engine: {e}")
            raise
    
    def create_tables(self):
        """Create all tables if they don't exist."""
        if self.engine:
            try:
                Base.metadata.create_all(bind=self.engine)
                logger.info("Database tables created successfully")
            except Exception as e:
                logger.error(f"Failed to create tables: {e}")
                raise
        else:
            logger.warning("Database engine not initialized")
    
    def get_session(self) -> Optional[Session]:
        """Get a database session."""
        if self.SessionLocal:
            return self.SessionLocal()
        return None
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            if self.engine:
                with self.engine.connect() as conn:
                    conn.execute("SELECT 1")
                logger.info("Database connection test successful")
                return True
            return False
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False


# ============================================
# Global Database Instance
# ============================================

# Create global database manager instance
db_manager = DatabaseManager()


# ============================================
# Database Operations
# ============================================

def save_match_result(
    cv_text: str,
    job_id: str,
    job_title: str,
    match_score: float,
    skill_match: float,
    experience_match: float,
    education_match: float,
    matched_skills: list,
    missing_skills: list,
    recommendations: str
) -> Optional[int]:
    """Save match result to database."""
    session = db_manager.get_session()
    if not session:
        logger.warning("No database session available")
        return None
    
    try:
        match_record = MatchHistory(
            cv_text=cv_text,
            job_id=job_id,
            job_title=job_title,
            match_score=match_score,
            skill_match=skill_match,
            experience_match=experience_match,
            education_match=education_match,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            recommendations=recommendations
        )
        
        session.add(match_record)
        session.commit()
        session.refresh(match_record)
        
        match_id = match_record.id
        logger.info(f"Match result saved with ID: {match_id}")
        return match_id
        
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to save match result: {e}")
        return None
    finally:
        session.close()


def get_match_history(limit: int = 10, offset: int = 0) -> list:
    """Get match history records."""
    session = db_manager.get_session()
    if not session:
        return []
    
    try:
        records = session.query(MatchHistory)\
            .order_by(MatchHistory.created_at.desc())\
            .limit(limit)\
            .offset(offset)\
            .all()
        
        return [record.to_dict() for record in records]
        
    except Exception as e:
        logger.error(f"Failed to get match history: {e}")
        return []
    finally:
        session.close()


def get_match_by_id(match_id: int) -> Optional[dict]:
    """Get a specific match record by ID."""
    session = db_manager.get_session()
    if not session:
        return None
    
    try:
        record = session.query(MatchHistory)\
            .filter(MatchHistory.id == match_id)\
            .first()
        
        return record.to_dict() if record else None
        
    except Exception as e:
        logger.error(f"Failed to get match by ID: {e}")
        return None
    finally:
        session.close()


def get_matches_by_job(job_id: str, limit: int = 10) -> list:
    """Get all matches for a specific job."""
    session = db_manager.get_session()
    if not session:
        return []
    
    try:
        records = session.query(MatchHistory)\
            .filter(MatchHistory.job_id == job_id)\
            .order_by(MatchHistory.match_score.desc())\
            .limit(limit)\
            .all()
        
        return [record.to_dict() for record in records]
        
    except Exception as e:
        logger.error(f"Failed to get matches by job: {e}")
        return []
    finally:
        session.close()


def delete_old_matches(days: int = 30) -> int:
    """Delete match records older than specified days."""
    session = db_manager.get_session()
    if not session:
        return 0
    
    try:
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        deleted_count = session.query(MatchHistory)\
            .filter(MatchHistory.created_at < cutoff_date)\
            .delete()
        
        session.commit()
        logger.info(f"Deleted {deleted_count} old match records")
        return deleted_count
        
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to delete old matches: {e}")
        return 0
    finally:
        session.close()


# ============================================
# Initialize Database on Import
# ============================================

# Test connection and create tables if database is configured
if db_manager.database_url:
    try:
        if db_manager.test_connection():
            db_manager.create_tables()
    except Exception as e:
        logger.warning(f"Database initialization skipped: {e}")
