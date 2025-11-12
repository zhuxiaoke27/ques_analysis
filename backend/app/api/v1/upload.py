from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import os
import shutil

from ...core import get_db, settings
from ...models import Project, ProjectStatus
from ...utils import FileHandler, DataValidator

router = APIRouter()


@router.post("/projects/{project_id}/upload/excel")
async def upload_excel(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not FileHandler.is_excel_file(file.filename):
        raise HTTPException(status_code=400, detail="文件必须是Excel格式")

    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制")

    project_dir = os.path.join(settings.UPLOAD_DIR, project_id)
    os.makedirs(project_dir, exist_ok=True)
    file_path = os.path.join(project_dir, "data.xlsx")

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        df = FileHandler.read_excel(file_path)
        is_valid, error_message = DataValidator.validate_excel_data(df)

        if not is_valid:
            os.remove(file_path)
            raise HTTPException(status_code=400, detail=f"文件验证失败: {error_message}")

        project.excel_file_path = file_path
        db.commit()

        return {
            "code": 200,
            "message": "上传成功",
            "data": {
                "file_path": file_path,
                "file_size": file_size,
                "rows": len(df),
                "columns": len(df.columns),
            },
        }

    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.post("/projects/{project_id}/upload/structure")
async def upload_structure(
    project_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not FileHandler.is_json_file(file.filename):
        raise HTTPException(status_code=400, detail="文件必须是JSON格式")

    project_dir = os.path.join(settings.UPLOAD_DIR, project_id)
    os.makedirs(project_dir, exist_ok=True)
    file_path = os.path.join(project_dir, "structure.json")

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        structure = FileHandler.read_json_structure(file_path)
        project.json_structure_path = file_path

        if project.excel_file_path:
            df = FileHandler.read_excel(project.excel_file_path)
            is_valid, error_message = FileHandler.validate_data_structure(df, structure)

            if not is_valid:
                os.remove(file_path)
                raise HTTPException(status_code=400, detail=f"数据结构不匹配: {error_message}")

            project.status = ProjectStatus.UPLOADED

        db.commit()

        return {
            "code": 200,
            "message": "上传成功",
            "data": {
                "file_path": file_path,
                "survey_name": structure["survey_name"],
                "questions_count": len(structure["questions"]),
            },
        }

    except ValueError as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=400, detail=f"JSON验证失败: {str(e)}")
    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")


@router.get("/projects/{project_id}/preview")
async def preview_data(
    project_id: str,
    rows: int = 10,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.excel_file_path:
        raise HTTPException(status_code=400, detail="未上传Excel文件")

    try:
        df = FileHandler.read_excel(project.excel_file_path)
        preview_df = df.head(rows)

        preview_data = {
            "columns": df.columns.tolist(),
            "rows": preview_df.values.tolist(),
            "total_rows": len(df),
        }

        return {"code": 200, "message": "获取成功", "data": preview_data}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预览失败: {str(e)}")


@router.get("/projects/{project_id}/structure")
async def get_structure(
    project_id: str,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.json_structure_path:
        raise HTTPException(status_code=400, detail="未上传JSON结构文件")

    try:
        structure = FileHandler.read_json_structure(project.json_structure_path)
        return {"code": 200, "message": "获取成功", "data": structure}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")
