from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, field_validator
from typing import Optional

from data import courses


class CourseRequest(BaseModel):
    code: str
    name: str
    duration: int
    fee: int

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("name không được rỗng")
        return v

    @field_validator("duration")
    @classmethod
    def duration_positive(cls, v):
        if v <= 0:
            raise ValueError("duration phải lớn hơn 0")
        return v

    @field_validator("fee")
    @classmethod
    def fee_non_negative(cls, v):
        if v < 0:
            raise ValueError("fee phải lớn hơn hoặc bằng 0")
        return v


app = FastAPI()


# ==================== Courses ====================

@app.post("/courses", tags=["Courses"], status_code=status.HTTP_201_CREATED)
def create_course(course_request: CourseRequest):
    # Kiểm tra code không được trùng
    for course in courses:
        if course["code"] == course_request.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã khoá học (code) đã tồn tại"
            )

    new_id = max([c["id"] for c in courses], default=0) + 1
    new_course = {
        "id": new_id,
        "code": course_request.code,
        "name": course_request.name,
        "duration": course_request.duration,
        "fee": course_request.fee,
    }
    courses.append(new_course)
    return {
        "status": "success",
        "message": "Thêm khoá học thành công",
        "data": new_course
    }


@app.get("/courses", tags=["Courses"], status_code=status.HTTP_200_OK)
def get_courses(
    keyword: Optional[str] = None,
    min_fee: Optional[float] = None,
    max_fee: Optional[float] = None,
):
    result = courses

    if keyword:
        kw = keyword.lower()
        result = [
            c for c in result
            if kw in c["name"].lower() or kw in c["code"].lower()
        ]

    if min_fee is not None:
        result = [c for c in result if c["fee"] >= min_fee]

    if max_fee is not None:
        result = [c for c in result if c["fee"] <= max_fee]

    return {
        "status": "success",
        "message": "Lấy danh sách khoá học thành công",
        "data": result
    }


@app.get("/courses/{course_id}", tags=["Courses"], status_code=status.HTTP_200_OK)
def get_course_by_id(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return {
                "status": "success",
                "message": "Lấy chi tiết khoá học thành công",
                "data": course
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Course not found"
    )


@app.put("/courses/{course_id}", tags=["Courses"], status_code=status.HTTP_200_OK)
def update_course(course_id: int, course_request: CourseRequest):
    target_course = None
    for course in courses:
        if course["id"] == course_id:
            target_course = course
            break

    if target_course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )

    # Kiểm tra code trùng với khoá học KHÁC (không tính chính nó)
    for course in courses:
        if course["code"] == course_request.code and course["id"] != course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mã khoá học (code) đã tồn tại"
            )

    target_course["code"] = course_request.code
    target_course["name"] = course_request.name
    target_course["duration"] = course_request.duration
    target_course["fee"] = course_request.fee

    return {
        "status": "success",
        "message": "Cập nhật khoá học thành công",
        "data": target_course
    }


@app.delete("/courses/{course_id}", tags=["Courses"], status_code=status.HTTP_200_OK)
def delete_course(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            courses.remove(course)
            return {
                "status": "success",
                "message": "Xoá khoá học thành công",
                "data": course
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Course not found"
    )