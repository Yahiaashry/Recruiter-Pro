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
    
    # Try local database first (for Docker Compose), then fall back to DATABASE_URL
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/recruiter_pro")
    
    # FIX 1: SQLAlchemy requires 'postgresql://', but some services give 'postgres://'
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    
    # Determine if we need SSL based on host
    use_ssl = "localhost" not in database_url and "127.0.0.1" not in database_url
    
    try:
        print(f"📡 Connecting to database...")
        
        # FIX 2: Create engine with proper settings
        connect_args = {"connect_timeout": 5}
        if use_ssl:
            connect_args["sslmode"] = "require"
        
        engine = create_engine(
            database_url,
            echo=False,
            connect_args=connect_args,
            pool_pre_ping=True
        )
        
        # Test connection first
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connection successful!")
        
        with engine.begin() as conn:
            # 1. Create match_history table
            print("📝 Creating match_history table...")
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
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            # 2. Create indexes
            print("⚡ Creating indexes...")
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
            
        print("\n✅ Database initialized successfully!")
        return True
        
    except Exception as e:
        print(f"\n⚠️  Skipping database initialization (optional for this app)")
        print(f"   Error: {str(e)[:100]}")
        print("   💡 App will work with Redis caching as fallback")
        print("   📝 To use PostgreSQL, run: docker-compose up -d")
        return True  # Don't fail - database is optional

if __name__ == "__main__":
    print("🔧 Initializing Recruiter Pro AI Database...")
    init_database()
    sys.exit(0)  # Always exit successfully - database is optional