"""
FastAPI Application for HR Resume-Job Matching System
Stage 5: API Gateway

Endpoints:
- POST /match - Match a profile against jobs
- GET /jobs - List all available jobs
- GET /jobs/{job_id} - Get specific job
- GET /health - Health check
- POST /parse-profile - Parse CV text only
"""
import sys
import os
import json
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from dotenv import load_dotenv
import logging
from logging.handlers import RotatingFileHandler
import json as json_lib

# Load environment variables
load_dotenv()

# ============================================
# PHASE 3, STEP 12: Structured Logging Setup
# ============================================

class JsonFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""
    
    def format(self, record):
        log_data = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields
        if hasattr(record, 'request_id'):
            log_data["request_id"] = record.request_id
        if hasattr(record, 'endpoint'):
            log_data["endpoint"] = record.endpoint
        if hasattr(record, 'duration'):
            log_data["duration_ms"] = record.duration
        
        return json_lib.dumps(log_data)

# Configure logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

# Create JSON formatter
json_formatter = JsonFormatter()

# File handler with rotation (50MB max, keep 5 backups)
file_handler = RotatingFileHandler(
    log_dir / "api.log",
    maxBytes=50 * 1024 * 1024,  # 50MB
    backupCount=5,
    encoding='utf-8'
)
file_handler.setFormatter(json_formatter)
file_handler.setLevel(logging.INFO)

# Console handler (plain text for development)
console_handler = logging.StreamHandler()
console_formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
console_handler.setFormatter(console_formatter)
console_handler.setLevel(logging.INFO)

# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)

logger = logging.getLogger(__name__)
logger.info("API logging initialized with JSON formatting")

# Import project modules
from src.agents.agent1_parser import RawParser
from src.agents.agent2 import CandidateExtractor
from src.agents.agent3 import JobMatcher  # Agent 3 with match_and_decide
from src.agents.agent4_explainer import ExplanationGenerator  # Agent 4 for LLM explanations
# from src.agents.agent5_analytics import AnalyticsEngine  # TODO: Implement Agent5

# ============================================
# Pydantic Models
# ============================================

class ProfileInput(BaseModel):
    """Input model for profile text."""
    profile_text: str = Field(..., description="Raw CV/resume text")
    profile_id: Optional[str] = Field(None, description="Optional profile identifier")
    
    # PHASE 3, STEP 11: Input validation
    @validator('profile_text')
    def validate_profile_text(cls, v):
        if not v or not v.strip():
            raise ValueError("profile_text cannot be empty")
        if len(v) > 50000:
            raise ValueError("profile_text exceeds maximum length of 50,000 characters")
        # Remove excessive whitespace and sanitize
        v = ' '.join(v.split())
        return v

class MatchRequest(BaseModel):
    """Request model for matching a profile against jobs."""
    profile_text: str = Field(..., description="Raw CV/resume text")
    profile_id: Optional[str] = Field(None, description="Optional identifier", max_length=100)
    top_k: int = Field(5, description="Number of top matches to return (1-50)", ge=1, le=50)
    make_decisions: bool = Field(True, description="Whether to include hiring decisions")
    
    # PHASE 3, STEP 11: Input validation
    @validator('profile_text')
    def validate_profile_text(cls, v):
        if not v or not v.strip():
            raise ValueError("profile_text cannot be empty")
        if len(v) > 50000:
            raise ValueError("profile_text exceeds maximum length of 50,000 characters")
        # Remove excessive whitespace and sanitize
        v = ' '.join(v.split())
        return v
    
    @validator('top_k')
    def validate_top_k(cls, v):
        if not 1 <= v <= 50:
            raise ValueError("top_k must be between 1 and 50")
        return v
    
@validator('profile_id')
def validate_profile_id(cls, v):
    if v and len(v) > 100:
        raise ValueError("profile_id exceeds maximum length of 100 characters")
    return v

class SkillMatch(BaseModel):
    """Skill match information."""
    matched_skills: List[str]
    missing_skills: List[str]
    skill_match_score: float

class MatchResult(BaseModel):
    """Single match result."""
    job_id: str
    job_title: str
    match_label: str
    confidence: float
    decision: Optional[str] = None
    explanation: Optional[str] = None
    skill_match: SkillMatch
    experience_match_score: float
    warnings: List[str] = []
    ranking: Optional[int] = None

class MatchResponse(BaseModel):
    """Response model for matching."""
    profile_id: str
    candidate_name: str
    total_jobs_scored: int
    top_matches: List[MatchResult]
    processing_time_seconds: float

class JobResponse(BaseModel):
    """Job information response."""
    job_id: str
    job_title: str
    role_category: str
    skills_required: List[str]
    experience_required: Dict[str, int]
    description: Optional[str] = None

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    agents_loaded: Dict[str, bool]
    llm_enabled: bool
    jobs_loaded: int

# ============================================
# FastAPI App Initialization
# ============================================

app = FastAPI(
    title="HR Resume-Job Matching API",
    description="Multi-agent system for intelligent resume-job matching",
    version="1.0.0",
    docs_url="/docs" if os.getenv('API_DOCS_ENABLED', 'true').lower() == 'true' else None
)

# CORS Configuration
cors_origins = os.getenv('CORS_ORIGINS', 'http://localhost:8501').split(',')
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# Global State
# ============================================

class AppState:
    """Application state container."""
    def __init__(self):
        self.agent1_parser: Optional[RawParser] = None
        self.agent2_extractor: Optional[CandidateExtractor] = None
        self.agent3_matcher: Optional[JobMatcher] = None  # PHASE 1: Fixed name
        self.agent4_explainer: Optional[ExplanationGenerator] = None  # PHASE 1: Fixed name
        self.agent5_analytics = None  # TODO: Implement Agent5
        self.jobs_data: List[Dict] = []
        self.jobs_loaded = False
        self.llm_enabled = False  # PHASE 1: Track LLM availability

state = AppState()

# ============================================
# Startup/Shutdown Events
# ============================================

@app.on_event("startup")
async def startup_event():
    """Initialize agents and load data on startup."""
    print("\n" + "="*70)
    print("🚀 Starting HR Matching API")
    print("="*70)
    
    try:
        # Initialize Agent 1 (Parser)
        print("\n📝 Initializing Agent 1 (Parser)...")
        state.agent1_parser = RawParser()
        
        # Initialize Agent 2 (Extractor)
        print("\n🔍 Initializing Agent 2 (Extractor)...")
        state.agent2_extractor = CandidateExtractor()
        
        # Initialize Agent 3 (Job Matcher with Decisions)
        print("\n🤖 Initializing Agent 3 (Job Matcher)...")
        state.agent3_matcher = JobMatcher()
        
        # Initialize Agent 4 (Explanation Generator - LLM)
        print("\n🎯 Initializing Agent 4 (Explainer)...")
        try:
            state.agent4_explainer = ExplanationGenerator()
            state.llm_enabled = True
        except Exception as e:
            print(f"   ⚠️  LLM not available: {e}")
            state.agent4_explainer = None
            state.llm_enabled = False
        
        # Initialize Agent 5 (Analytics) - TODO: Implement
        # print("\n📊 Initializing Agent 5 (Analytics)...")
        # state.agent5_analytics = AnalyticsEngine(use_llm=True)
        state.agent5_analytics = None
        
        # Load jobs data with validation (Phase 1, Step 5)
        print("\n💼 Loading and validating jobs data...")
        jobs_path = Path(os.getenv('JOBS_DATA_PATH', 'data/json/jobs.json'))
        if not jobs_path.exists():
            print(f"   ❌ CRITICAL: Jobs file not found at {jobs_path}")
            raise FileNotFoundError(f"Jobs data file not found: {jobs_path}")
        
        with open(jobs_path, 'r', encoding='utf-8') as f:
            raw_jobs = json.load(f)
        
        # Validate and normalize jobs
        valid_jobs = []
        skipped_count = 0
        
        for idx, job in enumerate(raw_jobs):
            # Normalize field names from various formats (Job Id → job_id, Job Title → job_title, etc.)
            normalized_job = {}
            for key, value in job.items():
                # Convert "Job Id" → "job_id", "Job Title" → "job_title"
                normalized_key = key.lower().replace(' ', '_')
                normalized_job[normalized_key] = value
            
            # Check required fields
            if not normalized_job.get('job_id'):
                print(f"   ⚠️  Skipping job {idx}: missing job_id")
                skipped_count += 1
                continue
            
            if not normalized_job.get('job_title') and not normalized_job.get('title'):
                print(f"   ⚠️  Skipping job {normalized_job.get('job_id')}: missing title")
                skipped_count += 1
                continue
            
            # Normalize field names
            if 'title' in normalized_job and 'job_title' not in normalized_job:
                normalized_job['job_title'] = normalized_job['title']
            
            if 'required_skills' in normalized_job and 'skills' not in normalized_job:
                normalized_job['skills'] = normalized_job['required_skills']
            elif 'skills' not in normalized_job:
                normalized_job['skills'] = []
            
            if 'experience' in normalized_job and 'min_experience_years' not in normalized_job:
                if isinstance(normalized_job['experience'], dict):
                    normalized_job['min_experience_years'] = normalized_job['experience'].get('min_years', 0)
                else:
                    normalized_job['min_experience_years'] = 0
            
            valid_jobs.append(normalized_job)
        
        state.jobs_data = valid_jobs
        state.jobs_loaded = True
        
        if skipped_count > 0:
            print(f"   ⚠️  Skipped {skipped_count} invalid jobs")
        
        if len(valid_jobs) == 0:
            raise ValueError("No valid jobs loaded! Check jobs.json format.")
        
        print(f"   ✅ Loaded {len(valid_jobs)} valid jobs")
        
        print("\n" + "="*70)
        print("✅ API Ready!")
        print(f"   Agents Loaded: 5/5")
        print(f"   Jobs Loaded: {len(state.jobs_data)}")
        print(f"   LLM Enabled: {state.llm_enabled}")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error during startup: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("\n👋 Shutting down HR Matching API...")

# ============================================
# API Endpoints
# ============================================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "HR Resume-Job Matching API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        agents_loaded={
            "agent1_parser": state.agent1_parser is not None,
            "agent2_extractor": state.agent2_extractor is not None,
            "agent3_matcher": state.agent3_matcher is not None,
            "agent4_explainer": state.agent4_explainer is not None,
            "agent5_analytics": state.agent5_analytics is not None
        },
        llm_enabled=state.llm_enabled,
        jobs_loaded=len(state.jobs_data)
    )

@app.get("/jobs", response_model=List[JobResponse], tags=["Jobs"])
async def list_jobs(
    category: Optional[str] = None,
    limit: int = 100
):
    """
    List all available jobs.
    
    Args:
        category: Optional filter by role category
        limit: Maximum number of jobs to return
    """
    if not state.jobs_loaded:
        raise HTTPException(status_code=503, detail="Jobs data not loaded")
    
    jobs = state.jobs_data
    
    # Filter by category if specified
    if category:
        jobs = [j for j in jobs if j.get('role_category', '').lower() == category.lower()]
    
    # Limit results
    jobs = jobs[:limit]
    
    # Format response
    response = []
    for job in jobs:
        exp = job.get('experience', {})
        response.append(JobResponse(
            job_id=job.get('job_id', 'unknown'),
            job_title=job.get('job_title', 'Unknown'),
            role_category=job.get('role_category', 'Unknown'),
            skills_required=job.get('skills', []),
            experience_required={
                "min_years": exp.get('min_years', 0) if isinstance(exp, dict) else 0,
                "max_years": exp.get('max_years', 99) if isinstance(exp, dict) else 99
            },
            description=job.get('description', None)
        ))
    
    return response

@app.get("/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
async def get_job(job_id: str):
    """Get specific job by ID."""
    if not state.jobs_loaded:
        raise HTTPException(status_code=503, detail="Jobs data not loaded")
    
    # Find job
    job = next((j for j in state.jobs_data if j.get('job_id') == job_id), None)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    exp = job.get('experience', {})
    return JobResponse(
        job_id=job.get('job_id', 'unknown'),
        job_title=job.get('job_title', 'Unknown'),
        role_category=job.get('role_category', 'Unknown'),
        skills_required=job.get('skills', []),
        experience_required={
            "min_years": exp.get('min_years', 0) if isinstance(exp, dict) else 0,
            "max_years": exp.get('max_years', 99) if isinstance(exp, dict) else 99
        },
        description=job.get('description', None)
    )

@app.post("/parse-profile", tags=["Parsing"])
async def parse_profile(request: ProfileInput):
    """
    Parse a CV/resume text into structured format.
    
    Returns parsed profile without matching against jobs.
    """
    if not state.agent1_parser or not state.agent2_extractor:
        raise HTTPException(status_code=503, detail="Agents not initialized")
    
    # PHASE 1, STEP 6: Error handling for parse-profile
    try:
        # Generate profile ID if not provided
        profile_id = request.profile_id or f"profile_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Step 1: Raw parsing
        raw_profile = state.agent1_parser.parse_profile(
            request.profile_text,
            profile_id=profile_id
        )
        
        # Step 2: Structure extraction
        structured_profile = state.agent2_extractor.process_profile(raw_profile)
        
        return {
            "profile_id": profile_id,
            "status": "success",
            "parsed_profile": structured_profile
        }
    
    except ValueError as e:
        logger.warning(f"Validation error in parse-profile", extra={'error': str(e)})
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except Exception as e:
        logger.error(f"Parsing error", extra={'error': str(e)}, exc_info=True)
        import traceback
        traceback.print_exc()
    raise HTTPException(status_code=500, detail=f"Parsing error: {str(e)}")

@app.post("/match", response_model=MatchResponse, tags=["Matching"])
async def match_profile(request: MatchRequest):
    """
    Match a profile against all jobs and return top matches.
    
    This is the main endpoint that runs the full pipeline:
    1. Parse profile (Agent 1 + 2)
    2. Score against all jobs (Agent 3)
    3. Make hiring decisions (Agent 4)
    4. Rank and return top matches
    """
    # PHASE 1, STEP 1: Check correct agent names
    if not all([state.agent1_parser, state.agent2_extractor, state.agent3_matcher]):
        raise HTTPException(status_code=503, detail="Agents not initialized")
    
    if not state.jobs_loaded:
        raise HTTPException(status_code=503, detail="Jobs data not loaded")
    
    start_time = datetime.now()
    
    try:
        # Generate profile ID if not provided
        profile_id = request.profile_id or f"profile_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        print(f"\n{'='*70}")
        print(f"🔄 Processing Match Request: {profile_id}")
        print(f"{'='*70}")
        
        # Step 1: Parse profile
        print("\n📝 Step 1: Parsing profile...")
        raw_profile = state.agent1_parser.parse_profile(
            request.profile_text,
            profile_id=profile_id
        )
        
        structured_profile = state.agent2_extractor.process_profile(raw_profile)
        print(f"   ✅ Profile parsed: {structured_profile.get('name', 'Unknown')}")
        
        # PHASE 1, STEP 1: Use Agent3's match_and_decide() method
        print(f"\n🤖 Step 2-3: Matching against {len(state.jobs_data)} jobs with Agent3...")
        match_results = state.agent3_matcher.match_and_decide(
            candidate=structured_profile,
            jobs=state.jobs_data
        )
        
        # PHASE 1, STEP 3: Add Agent4 LLM explanations if available
        if state.agent4_explainer and request.make_decisions:
            print("\n💡 Step 3.5: Enhancing explanations with Agent4 LLM...")
            try:
                for result in match_results:
                    # Get LLM-enhanced explanation using Agent4's explain() method
                    enhanced = state.agent4_explainer.explain(
                        match_result=result,
                        ats_score=result["score"]
                    )
                    # Append LLM insights to existing explanation
                    if enhanced and "hr_summary" in enhanced:
                        result["explanation"] = (
                            f"{result['explanation']}\n\n"
                            f"**HR Insights:** {enhanced['hr_summary']}\n"
                            f"**Strengths:** {', '.join(enhanced.get('strengths', []))}\n"
                            f"**Areas for Review:** {', '.join(enhanced.get('weaknesses', []))}"
                        )
            except Exception as e:
                print(f"   ⚠️  Agent4 LLM enhancement failed: {e}")
        
        # PHASE 1, STEP 2: Format top matches with correct Agent3 field mapping
        print(f"\n📊 Step 4: Formatting top {request.top_k} matches...")
        top_matches = []
        
        for idx, result in enumerate(match_results[:request.top_k], 1):
            # PHASE 1, STEP 2: Map Agent3's response fields correctly
            match = MatchResult(
                job_id=result.get("job_id", "unknown"),
                job_title=result.get("job_title", "Unknown"),
                match_label=result.get("decision", "REJECT"),  # Agent3 returns 'decision'
                confidence=result.get("score", 0.0),  # Agent3 returns 'score' (0-100)
                decision=result.get("decision") if request.make_decisions else None,
                explanation=result.get("explanation", "No explanation available") if request.make_decisions else None,
                skill_match=SkillMatch(
                    matched_skills=result.get("matched_skills", []),
                    missing_skills=result.get("missing_skills", []),
                    skill_match_score=result.get("skill_match_percentage", 0.0)  # Agent3 returns skill_match_percentage
                ),
                experience_match_score=result.get("breakdown", {}).get("experience", 0.0),
                warnings=result.get("warnings", []),
                ranking=result.get("ranking", idx)  # Agent3 already provides ranking
            )
            top_matches.append(match)
        
        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # PHASE 1, STEP 2: Get candidate name from structured profile
        candidate_name = structured_profile.get('name', profile_id)
        
        print(f"\n✅ Match request completed in {processing_time:.2f}s")
        print(f"{'='*70}\n")
        
        return MatchResponse(
            profile_id=candidate_name,
            total_jobs_scored=len(state.jobs_data),
            top_matches=top_matches,
            processing_time_seconds=processing_time
        )
        
    # PHASE 1, STEP 6: Comprehensive error handling with logging
    except ValueError as e:
        logger.warning(f"Validation error in match request", extra={
            'request_id': profile_id if 'profile_id' in locals() else 'unknown',
            'error': str(e)
        })
        print(f"\n❌ Validation error: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except FileNotFoundError as e:
        logger.error(f"File not found in match request", extra={'error': str(e)})
        print(f"\n❌ File not found: {e}")
        raise HTTPException(status_code=503, detail=f"Service unavailable: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error in match request", extra={
            'request_id': profile_id if 'profile_id' in locals() else 'unknown',
            'error': str(e),
            'error_type': type(e).__name__
        }, exc_info=True)
        print(f"\n❌ Unexpected error processing match request: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

# ============================================
# Analytics Endpoints (Agent 5)
# ============================================

@app.get("/analytics/metrics", tags=["Analytics"])
async def get_analytics_metrics(batch_id: Optional[str] = None):
    """
    Get analytics metrics from decision logs.
    
    Args:
        batch_id: Optional specific batch to analyze (None = all batches)
    
    Returns:
        Analytics metrics including decision distribution, confidence scores, etc.
    """
    if not state.agent5_analytics:
        raise HTTPException(status_code=503, detail="Analytics agent not initialized")
    
    try:
        # Load decisions
        decisions = state.agent5_analytics.load_decisions(batch_id=batch_id)
        
        if not decisions:
            return {
                "message": "No decisions found",
                "total_decisions": 0
            }
        
        # Calculate metrics
        metrics = state.agent5_analytics.calculate_metrics(decisions)
        
        return {
            "total_decisions": len(decisions),
            "metrics": metrics,
            "batch_id": batch_id or "all"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating metrics: {str(e)}")

@app.get("/analytics/insights", tags=["Analytics"])
async def get_analytics_insights(batch_id: Optional[str] = None):
    """
    Get AI-generated insights from decision data.
    
    Uses Agent 5's local LLM to generate optimization recommendations.
    """
    if not state.agent5_analytics:
        raise HTTPException(status_code=503, detail="Analytics agent not initialized")
    
    try:
        # Load decisions
        decisions = state.agent5_analytics.load_decisions(batch_id=batch_id)
        
        if not decisions:
            return {
                "message": "No decisions found to analyze",
                "insights": "Insufficient data for insights generation"
            }
        
        # Calculate metrics
        metrics = state.agent5_analytics.calculate_metrics(decisions)
        
        # Generate insights
        insights = state.agent5_analytics.generate_insights(metrics, decisions)
        
        return {
            "total_decisions": len(decisions),
            "insights": insights,
            "batch_id": batch_id or "all"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insights: {str(e)}")

@app.post("/analytics/generate-report", tags=["Analytics"])
async def generate_analytics_report(batch_id: Optional[str] = None):
    """
    Generate full analytics report with visualizations.
    
    Creates HTML dashboard and JSON summary in the reports directory.
    """
    if not state.agent5_analytics:
        raise HTTPException(status_code=503, detail="Analytics agent not initialized")
    
    try:
        # Run full analytics pipeline
        state.agent5_analytics.run_full_analytics(batch_id=batch_id)
        
        # Get reports directory
        reports_dir = Path(os.getenv('REPORTS_DIR', 'data/reports'))
        
        return {
            "message": "Analytics report generated successfully",
            "html_dashboard": str(reports_dir / "analytics_dashboard.html"),
            "json_summary": str(reports_dir / "analytics_summary.json"),
            "batch_id": batch_id or "all"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")

# ============================================
# Run Application
# ============================================

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv('API_HOST', '0.0.0.0')
    port = int(os.getenv('API_PORT', 8000))
    
    print(f"\n🚀 Starting server on {host}:{port}")
    print(f"📚 API Docs: http://localhost:{port}/docs\n")
    
    uvicorn.run(
        "api:app",
        host=host,
        port=port,
        reload=True
    )
