# 1. lấy phần mở rộng file bằng split(".")[1]
# lỗi: file baitap.pdf.exe sẽ lấy "pdf" nên có thể bị chấp nhận.
# khắc phục: dùng Path(filename).suffix để lấy phần mở rộng cuối cùng.

# 2. không tạo thư mục lưu file
# lỗi: nếu storage/documents chưa tồn tại thì open() có thể gây lỗi.
# khắc phục: dùng mkdir(parents=True, exist_ok=True).

# 3. không kiểm tra file rỗng
# lỗi: file 0 byte vẫn được lưu.
# khắc phục: kiểm tra kích thước file trước khi lưu.

# 4. không kiểm tra kích thước file
# lỗi: file lớn hơn 10 MB vẫn được upload.
# khắc phục: giới hạn kích thước tối đa 10 MB.

# 5. không kiểm tra document_type
# lỗi: có thể gửi loại tài liệu không nằm trong danh sách cho phép.
# khắc phục: chỉ cho phép lecture, assignment và reference.

# 6. không chuẩn hóa mã môn học
# lỗi: it215 và IT215 có thể được lưu không thống nhất.
# khắc phục: dùng course_code.strip().upper().

# 7. dùng tên file gốc để lưu
# lỗi: hai file cùng tên có thể ghi đè lên nhau.
# khắc phục: tạo tên file mới bằng UUID.

# 8. dùng trực tiếp tên file người dùng gửi lên
# lỗi: tên file có thể chứa ký tự hoặc đường dẫn bất thường.
# khắc phục: chỉ lấy suffix và tạo tên file lưu mới.

from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, status


app = FastAPI()

UPLOAD_FOLDER = Path("storage/documents")
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx",
}

ALLOWED_DOCUMENT_TYPES = {
    "lecture",
    "assignment",
    "reference",
}


@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):
    title = title.strip()
    course_code = course_code.strip().upper()
    document_type = document_type.strip().lower()

    if not title:
        raise HTTPException(
            status_code=400,
            detail="Tên tài liệu không được để trống",
        )

    if not course_code:
        raise HTTPException(
            status_code=400,
            detail="Mã môn học không được để trống",
        )

    if document_type not in ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Loại tài liệu không hợp lệ",
        )

    if not document.filename:
        raise HTTPException(
            status_code=400,
            detail="Tên file không hợp lệ",
        )

    original_filename = Path(document.filename).name
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Định dạng file không được phép",
        )

    content = await document.read()

    if len(content) == 0:
        raise HTTPException(
            status_code=400,
            detail="File không được rỗng",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File không được vượt quá 10 MB",
        )

    UPLOAD_FOLDER.mkdir(
        parents=True,
        exist_ok=True,
    )

    stored_filename = f"{uuid4().hex}{extension}"
    file_path = UPLOAD_FOLDER / stored_filename

    with open(file_path, "wb") as output_file:
        output_file.write(content)

    return {
        "success": True,
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description,
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "file_path": str(file_path),
        },
    }