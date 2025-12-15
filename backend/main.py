from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from typing import List
import subprocess
import os
import tempfile
from jinja2 import Template

# Local imports
from utils import sanitize_latex
from ai_service import enhance_bullet_point

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- UPDATED DATA MODELS ---

# 1. New Sub-Model for Education
class EducationItem(BaseModel):
    university: str
    degree: str
    grad_year: str

# 2. Updated ResumeData to use the list
class ResumeData(BaseModel):
    full_name: str
    email: str
    phone: str
    linkedin_url: str = ""
    # Removed single fields: university, degree, grad_year
    # Added list field:
    education: List[EducationItem] 
    location: str
    job_title: str
    company: str
    date_range: str
    experience_bullets: List[str]
    skills: str

class AIRequest(BaseModel):
    text: str

# --- Endpoints ---
@app.get("/")
def health_check():
    return {"status": "ok", "message": "Backend is running"}

@app.post("/api/enhance")
def enhance_text(request: AIRequest):
    enhanced = enhance_bullet_point(request.text)
    return {"enhanced_text": enhanced}

@app.post("/api/compile")
def compile_resume(data: ResumeData):
    try:
        # Sanitize Education List separately
        sanitized_education = []
        for edu in data.education:
            sanitized_education.append({
                "university": sanitize_latex(edu.university),
                "degree": sanitize_latex(edu.degree),
                "grad_year": sanitize_latex(edu.grad_year)
            })

        # Sanitize rest of the data
        context = {
            "full_name": sanitize_latex(data.full_name),
            "email": sanitize_latex(data.email),
            "phone": sanitize_latex(data.phone),
            "linkedin_url": sanitize_latex(data.linkedin_url),
            "education": sanitized_education, # <--- Pass the list here
            "location": sanitize_latex(data.location),
            "job_title": sanitize_latex(data.job_title),
            "company": sanitize_latex(data.company),
            "date_range": sanitize_latex(data.date_range),
            "experience_bullets": [sanitize_latex(b) for b in data.experience_bullets],
            "skills": sanitize_latex(data.skills),
        }

        # Render Template
        if not os.path.exists("template.tex"):
             raise HTTPException(status_code=500, detail="template.tex not found on server")
             
        with open("template.tex", "r") as f:
            template_content = f.read()
        
        jinja_template = Template(template_content)
        rendered_latex = jinja_template.render(context)

        # Compile with Tectonic
        with tempfile.TemporaryDirectory() as temp_dir:
            tex_path = os.path.join(temp_dir, "resume.tex")
            
            with open(tex_path, "w") as f:
                f.write(rendered_latex)
            
            # Use local tectonic if available
            current_dir = os.path.dirname(os.path.abspath(__file__))
            tectonic_path = os.path.join(current_dir, "tectonic.exe")
            
            # Fallback to system command if local exe not found
            command = [tectonic_path] if os.path.exists(tectonic_path) else ["tectonic"]
            command.append(tex_path)

            subprocess.run(command, check=True, cwd=temp_dir)
            
            pdf_path = os.path.join(temp_dir, "resume.pdf")
            if not os.path.exists(pdf_path):
                raise HTTPException(status_code=500, detail="PDF file was not generated.")

            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()

        return Response(content=pdf_bytes, media_type="application/pdf")

    except subprocess.CalledProcessError as e:
        print("Tectonic Error:", e)
        raise HTTPException(status_code=500, detail="LaTeX Compilation Failed. Check terminal for details.")
    except Exception as e:
        print("Server Error:", e)
        raise HTTPException(status_code=500, detail=str(e))