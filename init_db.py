"""
Database initialization script for Recruiter Pro AI.
Creates necessary tables and indexes.
"""
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def init_database():
    """Initialize database with required tables and indexes."""
    
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        print("❌ DATABASE_URL not found in environment variables")
        return False
    
    try:
        engine = create_engine(database_url)
        
        with engine.connect() as conn:
            # Create match_history table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS match_history (
                    id SERIAL PRIMARY KEY,
                    cv_text TEXT NOT NULL,
                    job_id VARCHAR(255) NOT NULL,
                    job_title VARCHAR(500),
                    match_score FLOAT,
                    skill_match FLOAT,
                    experience_match FLOAT,
                    education_match FLOAT,
                    matched_skills TEXT[],
                    missing_skills TEXT[],
                    recommendations TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # Create indexes
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_match_history_job_id 
                ON match_history(job_id)
            """))
            
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_match_history_created_at 
                ON match_history(created_at DESC)
            """))
            
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_match_history_score 
                ON match_history(match_score DESC)
            """))
            
            conn.commit()
            
        print("✅ Database initialized successfully!")
        print("   - Created match_history table")
        print("   - Created indexes for performance")
        return True
        
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Initializing Recruiter Pro AI Database...")
    success = init_database()
    sys.exit(0 if success else 1)
