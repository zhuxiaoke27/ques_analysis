"""结果查询API"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
import json

from ...core import get_db
from ...models import Project

router = APIRouter()


@router.get("/projects/{project_id}/results")
async def get_results(project_id: str, db: Session = Depends(get_db)):
    """获取分析结果"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.descriptive_stats_path:
        raise HTTPException(status_code=400, detail="未进行分析")

    try:
        with open(project.descriptive_stats_path, "r", encoding="utf-8") as f:
            descriptive_stats = json.load(f)

        cross_results = []
        if project.cross_analysis_path and os.path.exists(project.cross_analysis_path):
            with open(project.cross_analysis_path, "r", encoding="utf-8") as f:
                cross_results = json.load(f)

        return {
            "code": 200,
            "message": "获取成功",
            "data": {
                "descriptive_stats": descriptive_stats,
                "cross_results": cross_results,
            },
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")


@router.get("/projects/{project_id}/download/descriptive")
async def download_descriptive_stats(project_id: str, db: Session = Depends(get_db)):
    """下载描述统计结果"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project or not project.descriptive_stats_path:
        raise HTTPException(status_code=404, detail="结果不存在")

    return FileResponse(
        path=project.descriptive_stats_path,
        filename=f"{project.name}_描述统计.json",
        media_type="application/json",
    )
