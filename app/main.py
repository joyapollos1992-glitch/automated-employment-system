# app/main.py
from fastapi import FastAPI, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import List

# Import our custom modules
from app.core.config import settings
from app.database.connection import engine, Base, get_db
from app.database import models
from app.services.pdf_service import PDFService
from app.services.matcher_service import MatcherService

# Automatically create the SQLite database file and tables on startup
# This saves us from having to run heavy migration tools!
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_TITLE,
    version=settings.PROJECT_VERSION,
    description="Enterprise API engine for parsing CVs and calculating compatibility rankings."
)

@app.get("/")
def read_root():
    return {
        "status": "Online",
        "project": settings.PROJECT_TITLE,
        "version": settings.PROJECT_VERSION
    }

# --- ENDPOINT 1: CREATE A JOB POSTING ---
@app.post("/jobs/", response_model=None)
def create_job_posting(
    title: str = Form(...), 
    description: str = Form(...), 
    db: Session = Depends(get_db)
):
    job = models.JobPosting(title=title, description=description)
    db.add(job)
    db.commit()
    db.refresh(job)
    return {"message": "Job posting created successfully", "job_id": job.id}

# --- ENDPOINT 2: UPLOAD & SCREEN A RESUME ---
@app.post("/jobs/{job_id}/screen/")
async def screen_candidate(
    job_id: int,
    candidate_name: str = Form(...),
    resume_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Fetch the corresponding job description from the database
    job = db.query(models.JobPosting).filter(models.JobPosting.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job posting not found")
        
    # 2. Extract text out of the uploaded PDF stream
    if not resume_file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
        
    file_bytes = await resume_file.read()
    extracted_text = PDFService.extract_text_from_bytes(file_bytes)
    
    # 3. Process the text through our mathematical matching service
    analysis = MatcherService.calculate_match(extracted_text, job.description)
    
    # 4. Save the applicant profile and score to our SQLite database
    # Convert matched keywords list to a string to store cleanly in SQLite
    keywords_string = ", ".join(analysis["matched_keywords"])
    
    candidate = models.CandidateProfile(
        candidate_name=candidate_name,
        extracted_text=extracted_text[:2000],  # Save the first 2k chars as a snippet
        match_score=analysis["match_percentage"],
        matched_skills=keywords_string,
        job_id=job.id
    )
    db.add(candidate)
    db.commit()
    
    # Determine recommendation status based on our global threshold
    status = "RECOMMENDED" if analysis["match_percentage"] >= settings.DEFAULT_PASS_THRESHOLD else "REJECTED"
    
    return {
        "candidate_name": candidate_name,
        "match_score": f"{analysis['match_percentage']}%",
        "status": status,
        "matched_keywords_found": analysis["matched_keywords"]
    }