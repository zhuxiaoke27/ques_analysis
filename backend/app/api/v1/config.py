"""AI配置管理API"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
import json

from ...core import get_db, crypto_service
from ...models import Project
from ...services import AIServiceFactory

router = APIRouter()


class AIConfigRequest(BaseModel):
    """AI配置请求"""
    model_config = {"protected_namespaces": ()}

    api_key: str
    base_url: str = "https://api.openai.com/v1"
    model_id: str = "gpt-4"


@router.post("/projects/{project_id}/ai-config")
async def save_ai_config(
    project_id: str,
    config: AIConfigRequest,
    db: Session = Depends(get_db),
):
    """保存AI配置（加密存储）"""
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    try:
        # 加密存储配置
        config_json = json.dumps(config.dict())
        encrypted_config = crypto_service.encrypt(config_json)

        project.ai_config_encrypted = encrypted_config
        db.commit()

        return {"code": 200, "message": "配置保存成功"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}")


@router.get("/ai/models")
async def get_supported_models():
    """获取支持的AI模型列表"""
    models = AIServiceFactory.get_supported_models()
    return {"code": 200, "message": "获取成功", "data": models}
