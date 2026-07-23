# app/database/models.py
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.connection import Base

class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    
    candidates = relationship("CandidateProfile", back_populates="job", cascade="all, delete-orphan")


class CandidateProfile(Base):
    __tablename__ = "candidate_profiles"

    id = Column(Integer, primary_key=True, index=True)
    candidate_name = Column(String(150), nullable=False)
    extracted_text = Column(Text, nullable=True)
    match_score = Column(Float, nullable=False)
    matched_skills = Column(Text, nullable=True)
    
    job_id = Column(Integer, ForeignKey("job_postings.id"), nullable=False)
    job = relationship("JobPosting", back_populates="candidates")