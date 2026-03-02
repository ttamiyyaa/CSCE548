# service.py
"""
FastAPI service that exposes a minimal API for Homework Tracker.
Run: uvicorn service:app --reload --port 8000
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import business
import datetime

app = FastAPI(title="Homework Tracker Service")

class SubmissionIn(BaseModel):
    user_id: int
    assignment_id: int
    content: Optional[str] = None
    score: Optional[float] = None

class CourseOut(BaseModel):
    id: int
    code: str
    title: str
    term: Optional[str] = None

class AssignmentOut(BaseModel):
    id: int
    course_id: int
    title: str
    due_date: Optional[str]
    points: Optional[int]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/courses", response_model=List[CourseOut])
def get_courses():
    # reuse DAL via import
    from dal import list_courses
    rows = list_courses()
    return rows
# Users
@app.get("/users")
def get_users():
    from dal import list_users
    return list_users()

@app.get("/users/{user_id}")
def get_user_by_id(user_id: int):
    from dal import get_user
    u = get_user(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u

# Enrollments
@app.get("/enrollments")
def get_enrollments():
    from dal import list_enrollments
    return list_enrollments()

@app.get("/enrollments/{enroll_id}")
def get_enrollment_by_id(enroll_id: int):
    from dal import get_enrollment
    e = get_enrollment(enroll_id)
    if not e:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return e

# All assignments (not just by course)
@app.get("/assignments", response_model=List[AssignmentOut])
def get_all_assignments():
    from dal import list_all_assignments
    try:
        rows = list_all_assignments()
        # Normalize due_date to string as earlier
        for r in rows:
            dd = r.get("due_date")
            if isinstance(dd, (datetime.datetime, datetime.date)):
                r["due_date"] = dd.isoformat()
            elif dd is None:
                r["due_date"] = None
            else:
                r["due_date"] = str(dd)
        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Submissions
@app.get("/submissions")
def get_submissions():
    from dal import list_all_submissions
    return list_all_submissions()

@app.get("/submissions/{submission_id}")
def get_submission_by_id(submission_id: int):
    from dal import get_submission
    s = get_submission(submission_id)
    if not s:
        raise HTTPException(status_code=404, detail="Submission not found")
    return s

import datetime

@app.get("/assignments/{course_id}", response_model=List[AssignmentOut])
def get_assignments(course_id: int):
    try:
        rows = business.get_assignments_for_course(course_id)

        for r in rows:
            dd = r.get("due_date")
            if isinstance(dd, (datetime.datetime, datetime.date)):
                r["due_date"] = dd.isoformat()
            elif dd is None:
                r["due_date"] = None
            else:
                r["due_date"] = str(dd)

        return rows
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
       

@app.post("/submissions")
def post_submission(payload: SubmissionIn):
    try:
        sid = business.submit_assignment(
            user_id=payload.user_id,
            assignment_id=payload.assignment_id,
            content=payload.content,
            score=payload.score
        )
        return {"submission_id": sid}
    except business.BusinessError as be:
        raise HTTPException(status_code=400, detail=str(be))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Serve a static index.html from ./static/index.html
@app.get("/", include_in_schema=False)
def root():
    return FileResponse("static/index.html")
