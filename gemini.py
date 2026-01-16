import json
import logging
import os

from google import genai
from google.genai import types
from pydantic import BaseModel


# IMPORTANT: KEEP THIS COMMENT
# Follow these instructions when using this blueprint:
# - Note that the newest Gemini model series is "gemini-2.5-flash" or gemini-2.5-pro"
#   - do not change this unless explicitly requested by the user
# - Sometimes the google genai SDK has occasional type errors. You might need to run to validate, at time.  
# The SDK was recently renamed from google-generativeai to google-genai. This file reflects the new name and the new APIs.

# This API key is from Gemini Developer API Key, not vertex AI API Key
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


def analyze_resume_ats(resume_text: str) -> dict:
    """Analyze resume for ATS compatibility and provide score"""
    prompt = f"""
    Analyze the following resume for ATS (Applicant Tracking System) compatibility and provide detailed feedback.
    
    Resume Text:
    {resume_text}
    
    Please analyze and return a JSON response with:
    1. Overall ATS score (0-100)
    2. Key strengths
    3. Areas for improvement
    4. Missing keywords suggestions
    5. Formatting issues
    
    Format your response as valid JSON with these keys: ats_score, strengths, improvements, missing_keywords, formatting_issues
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        if response.text:
            return json.loads(response.text)
        else:
            return {"error": "No response from AI"}
    except Exception as e:
        return {"error": f"Analysis failed: {str(e)}"}


def optimize_resume_for_job(resume_text: str, job_description: str) -> dict:
    """Optimize resume based on job description"""
    prompt = f"""
    Optimize the following resume for the given job description. Add relevant keywords, improve the summary, and suggest content enhancements.
    
    Original Resume:
    {resume_text}
    
    Job Description:
    {job_description}
    
    Please provide:
    1. Optimized resume content
    2. Keywords added
    3. Summary improvements
    4. Match percentage with job
    
    Format your response as valid JSON with these keys: optimized_resume, keywords_added, summary_improvements, match_percentage
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        if response.text:
            return json.loads(response.text)
        else:
            return {"error": "No response from AI"}
    except Exception as e:
        return {"error": f"Optimization failed: {str(e)}"}


def extract_resume_data(resume_text: str) -> dict:
    """Extract structured data from resume text"""
    prompt = f"""
    Extract structured information from this resume text:
    
    {resume_text}
    
    Please extract and format as JSON:
    1. Personal information (name, email, phone, address)
    2. Professional summary
    3. Work experience (company, position, duration, responsibilities)
    4. Education (degree, institution, year)
    5. Skills
    6. Certifications
    
    Format as JSON with keys: personal_info, summary, experience, education, skills, certifications
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        if response.text:
            return json.loads(response.text)
        else:
            return {"error": "No response from AI"}
    except Exception as e:
        return {"error": f"Data extraction failed: {str(e)}"}
