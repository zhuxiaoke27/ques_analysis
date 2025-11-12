from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any
import os
import json

from ...core import get_db, settings
from ...models import Project, ProjectStatus
from ...services import QuestionnaireAnalyzer, SortingService
from ...utils import FileHandler

router = APIRouter()


class CrossAnalysisPair(BaseModel):
    question_1: str
    question_2: str


class AnalysisRequest(BaseModel):
    cross_analysis: List[CrossAnalysisPair] = []
    sorting_rules: Dict[str, List[str]] = {}
    auto_sort: bool = True


@router.post("/projects/{project_id}/analyze")
async def start_analysis(
    project_id: str,
    request: AnalysisRequest,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.excel_file_path or not project.json_structure_path:
        raise HTTPException(status_code=400, detail="请先上传Excel和JSON文件")

    try:
        project.status = ProjectStatus.ANALYZING
        project.analysis_config = request.dict()
        db.commit()

        analyzer = QuestionnaireAnalyzer(
            excel_path=project.excel_file_path,
            json_structure_path=project.json_structure_path,
        )

        descriptive_stats = analyzer.analyze_all_questions()

        if request.auto_sort or request.sorting_rules:
            descriptive_stats = analyzer.apply_sorting(
                descriptive_stats,
                sorting_rules=request.sorting_rules,
                auto_sort=request.auto_sort,
            )

        cross_results = []
        if request.cross_analysis:
            cross_pairs = [pair.dict() for pair in request.cross_analysis]
            cross_results = analyzer.perform_cross_analysis(cross_pairs)

            question_order_map = SortingService.extract_question_order(descriptive_stats)
            cross_results = SortingService.apply_sorting_to_cross_analysis(
                cross_results, question_order_map
            )

        combined_result = analyzer.combine_results(descriptive_stats, cross_results)

        project_dir = os.path.join(settings.UPLOAD_DIR, project_id)
        os.makedirs(project_dir, exist_ok=True)

        result_path = os.path.join(project_dir, "analysis_result.json")
        FileHandler.save_json(combined_result, result_path)
        project.descriptive_stats_path = result_path

        if cross_results:
            cross_path = os.path.join(project_dir, "cross_analysis.json")
            FileHandler.save_json(cross_results, cross_path)
            project.cross_analysis_path = cross_path

        project.status = ProjectStatus.COMPLETED
        db.commit()

        return {
            "code": 200,
            "message": "分析完成",
            "data": {
                "descriptive_stats": combined_result,
                "cross_results": cross_results,
            },
        }

    except Exception as e:
        project.status = ProjectStatus.ERROR
        db.commit()
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.get("/projects/{project_id}/validate-cross-config")
async def validate_cross_config(
    project_id: str,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.json_structure_path:
        raise HTTPException(status_code=400, detail="未上传问卷结构文件")

    try:
        structure = FileHandler.read_json_structure(project.json_structure_path)

        questions_info = []
        for q in structure["questions"]:
            q_type = FileHandler.detect_question_type(q["question"], q["options"])
            questions_info.append(
                {
                    "question": q["question"],
                    "type": q_type,
                    "options": q["options"],
                    "can_be_dimension": q_type == "single",
                }
            )

        return {
            "code": 200,
            "message": "获取成功",
            "data": {"questions": questions_info},
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"验证失败: {str(e)}")
