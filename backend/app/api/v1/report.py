"""报告生成API"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
import os
import json

from ...core import get_db, settings
from ...models import Project
from ...services import AIServiceFactory

router = APIRouter()


class AIConfig(BaseModel):
    """AI配置"""
    model_config = {"protected_namespaces": ()}

    api_key: str
    base_url: str = "https://api.openai.com/v1"
    model_id: str = "gpt-4"


class ReportRequest(BaseModel):
    """报告生成请求"""
    ai_config: AIConfig


class ReportUpdateRequest(BaseModel):
    """报告更新请求"""
    report_html: str


@router.post("/projects/{project_id}/generate-report")
async def generate_report(
    project_id: str,
    request: ReportRequest,
    db: Session = Depends(get_db),
):
    """生成AI报告（一次性传递所有问题数据）"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.descriptive_stats_path:
        raise HTTPException(status_code=400, detail="请先完成数据分析")

    try:
        # 创建AI服务
        ai_service = AIServiceFactory.create_service(request.ai_config.dict())

        # 读取分析结果（包含所有问题的完整数据）
        with open(project.descriptive_stats_path, "r", encoding="utf-8") as f:
            all_questions_data = json.load(f)

        print(f"📊 准备生成报告")
        print(f"   项目名称: {all_questions_data.get('project_name', 'N/A')}")
        print(f"   问题数量: {len(all_questions_data.get('questions', []))}个")
        print(f"   模型: {request.ai_config.model_id}")

        # 一次性传递所有数据给AI，生成完整报告
        report_html = ai_service.generate_full_report(all_questions_data)

        # 保存报告
        project_dir = os.path.join(settings.UPLOAD_DIR, project_id)
        report_path = os.path.join(project_dir, "report.html")

        with open(report_path, "w", encoding="utf-8") as f:
            f.write(report_html)

        project.report_path = report_path
        db.commit()

        print(f"✅ 报告已保存: {report_path}")

        return {
            "code": 200,
            "message": "报告生成成功",
            "data": {"report_html": report_html},
        }

    except Exception as e:
        print(f"❌ 报告生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")


@router.get("/projects/{project_id}/report")
async def get_report(
    project_id: str,
    db: Session = Depends(get_db),
):
    """获取已生成的报告"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.report_path or not os.path.exists(project.report_path):
        raise HTTPException(status_code=404, detail="报告不存在，请先生成报告")

    try:
        with open(project.report_path, "r", encoding="utf-8") as f:
            report_html = f.read()

        return {
            "code": 200,
            "message": "获取成功",
            "data": {"report_html": report_html},
        }

    except Exception as e:
        print(f"❌ 读取报告失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"读取失败: {str(e)}")


@router.put("/projects/{project_id}/report")
async def update_report(
    project_id: str,
    request: ReportUpdateRequest,
    db: Session = Depends(get_db),
):
    """更新报告内容"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    if not project.report_path:
        raise HTTPException(status_code=400, detail="报告不存在")

    try:
        with open(project.report_path, "w", encoding="utf-8") as f:
            f.write(request.report_html)

        print(f"✅ 报告已更新: {project.report_path}")
        return {"code": 200, "message": "更新成功"}

    except Exception as e:
        print(f"❌ 更新报告失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新失败: {str(e)}")
