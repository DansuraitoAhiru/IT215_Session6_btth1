from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CreateCourse(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    duration: int = Field(gt=0)
    fee: float = Field(ge=0)

class UpdateCourse(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    duration: int = Field(gt=0)
    fee: float = Field(ge=0)


@app.post("/courses", status_code= 201)
def create_course(data: CreateCourse):
    if data.name.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Tên khóa học không được để trống"
        )
    
    for course in courses:
        if course["code"] == data.code:
            raise HTTPException(
                status_code=400,
                detail="Code đã tồn tại"
            )
        
    new_id = max((course["id"] for course in courses), default=0) + 1
    
    courses.append({"id": new_id, **data.model_dump()})
    return{
        "message": "Thêm thành công khóa học",
    }


@app.get("/courses/{course_id}")
def get_course_by_id(course_id: int):
    course_search = next((course for course in courses if course["id"] == course_id), None)
    if course_search is None:
        raise HTTPException(
            status_code= 404,
            detail= "Course not found"
        )
    return{
        "message": "Đã tìm thấy khóa học",
        "data": course_search
    }


@app.get("/courses")
def get_course_search(keyword: str | None = None, min_fee: float | None = None, max_fee: float | None = None):
    if (min_fee is not None and max_fee is not None and min_fee > max_fee):
        raise HTTPException(
            status_code=400,
            detail="min_fee phải nhỏ hơn hoặc bằng max_fee"
        )
    result = courses
    if keyword:
        result = [course for course in result if keyword.lower() in course["name"].lower() or keyword.lower() in course["code"].lower()]
    if min_fee is not None:
        result = [course for course in result if course["fee"] >= min_fee]
    if max_fee is not None:
        result = [course for course in result if course["fee"] <= max_fee]
    return {
        "message": "Khóa học cần tìm",
        "data": result
    }

@app.put("/courses/{course_id}")
def update_courses(course_id: int, data: UpdateCourse):
    course = next((course for course in courses if course["id"] == course_id), None)
    if course is None:
        raise HTTPException(status_code= 404, detail="Course not found")
    
    if data.name.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Tên phòng không được để trống"
        )
    
    for item in courses:
        if item["code"] == data.code and item["id"] != course_id:
            raise HTTPException(
                status_code=400,
                detail="Code đã tồn tại"
            )
        
    course.update(data.model_dump())
    return{
        "message": "Cập nhật sản phẩm thành công",
        "data": courses
    }

@app.delete("/courses/{course_id}")
def delete_course(course_id:int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            courses.pop(index)
            return {"message": "Đã xóa thành công"}
    raise HTTPException(status_code=404, detail="Course not found")