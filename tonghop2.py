from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from pydantic import BaseModel, EmailStr

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class Student(BaseModel):
    code: str
    name: str
    email: EmailStr
    age: int

class StudentUpdate(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    age: Optional[int] = None

@app.post("/students")
def add_student(student: Student):
    if any(s["code"] == student.code for s in students):
        raise HTTPException(status_code=400, detail="Code already exists")
    if not student.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if not student.email.strip():
        raise HTTPException(status_code=400, detail="Email cannot be empty")
    if student.age <= 0:
        raise HTTPException(status_code=400, detail="Age must be > 0")

    new_id = max(s["id"] for s in students) + 1 if students else 1
    new_student = {"id": new_id, **student.dict()}
    students.append(new_student)
    return new_student

@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None)
):
    result = students
    if keyword:
        result = [s for s in result if keyword.lower() in s["name"].lower() 
                  or keyword.lower() in s["code"].lower() 
                  or keyword.lower() in s["email"].lower()]
    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]
    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]
    return result

@app.get("/students/{student_id}")
def get_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    raise HTTPException(status_code=404, detail="Student not found")

@app.put("/students/{student_id}")
def update_student(student_id: int, updated: StudentUpdate):
    for s in students:
        if s["id"] == student_id:
            if updated.code and any(s2["code"] == updated.code and s2["id"] != student_id for s2 in students):
                raise HTTPException(status_code=400, detail="Code already exists")
            if updated.name is not None and not updated.name.strip():
                raise HTTPException(status_code=400, detail="Name cannot be empty")
            if updated.email is not None and not updated.email.strip():
                raise HTTPException(status_code=400, detail="Email cannot be empty")
            if updated.age is not None and updated.age <= 0:
                raise HTTPException(status_code=400, detail="Age must be > 0")

            s.update({k: v for k, v in updated.dict().items() if v is not None})
            return s
    raise HTTPException(status_code=404, detail="Student not found")

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            students.remove(s)
            return {"message": "Student deleted"}
    raise HTTPException(status_code=404, detail="Student not found")
