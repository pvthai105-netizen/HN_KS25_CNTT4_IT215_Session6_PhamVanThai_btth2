from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class CreateStudent(BaseModel):
    id : int
    code : str = Field(min_length=1)
    name : str = Field(min_length=1)
    email : str = Field(min_length=1)
    age : int = Field(gt=0)

class UpdateStudent(BaseModel):
    code : str = Field(min_length=1)
    name : str = Field(min_length=1)
    email : str = Field(min_length=1)
    age : int = Field(gt=0)
    
@app.post("/students")
def create_student(data: CreateStudent):
    for student in students:
        if student["id"] == data.id:
            raise HTTPException(
                status_code=400,
                detail="Id đã tồn tại"
            )
        if student["code"] == data.code:
            raise HTTPException(
                status_code=400,
                detail="Code đã tồn tại"
            )
    new_student = data.model_dump()
    students.append(new_student)
    return{
        "message": "Đã thêm sinh viên mới",
        "data": new_student
    }

@app.get("/students")
def get_student_search(keyword: str | None = None , min_age: int | None = None , max_age: int | None = None):
    if (min_age is not None and max_age is not None and min_age > max_age):
        raise HTTPException(
            status_code=400,
            detail="min_age phải nhỏ hơn hoặc bằng max_age"
        )
    result = students
    if keyword:
        result = [student for student in result
                  if keyword.lower() in student["name"].lower() 
                  or keyword.lower() in student["code"].lower() 
                  or keyword.lower() in student["email"].lower()]
    if min_age is not None:
        result = [student for student in result
                  if student["age"] >= min_age]
    if max_age is not None:
        result = [student for student in result
                  if student["age"] <= max_age]
    return {
        "message": "Danh sách sinh viên đã tìm thấy",
        "data": result
    }

@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    student_search = next((student for student in students
                           if student["id"] == student_id), None)
    if student_search is None:
        raise HTTPException(status_code= 404, detail= "Student not found")
    return{
        "message": "Sinh viên đã tìm thấy",
        "data": student_search
    }

@app.put("/students/{student_id}")
def update_student(student_id:int, data: UpdateStudent):
    student = next((student for course in students if student["id"] == student_id), None)
    if student is None:
        raise HTTPException(status_code= 404, detail="Student not found")
    for student in students:
        if student["code"] == data.code and student["id"] != student_id:
            raise HTTPException(
                status_code=400,
                detail="Code đã tồn tại"
            )
    student["code"] = data.code
    student["name"] = data.name
    student["email"] = data.email
    student["age"] = data.age
    return{
        "message": "Cập nhật sản phẩm thành công",
        "data": {
            "id": student_id,
            "code": data.code,
            "name": data.name,
            "email": data.email,
            "age": data.age
        }
    }
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            students.pop(index)
            return{
                "message": "Đã xóa thành công sinh viên",
                "data": students
            }
    raise HTTPException(
        status_code= 404,
        detail= "Student not found"
    )

