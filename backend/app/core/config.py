from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    """应用配置"""

    # 应用信息
    APP_NAME: str = "问卷分析系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # 前端URL（用于CORS）
    FRONTEND_URL: str = "http://localhost:5173"

    # 数据库配置
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/questionnaire_analysis"

    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"

    # Celery配置
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # 文件存储配置
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 52428800  # 50MB

    # 密钥加密（Fernet）
    FERNET_KEY: str = ""

    # JWT密钥
    SECRET_KEY: str = "your-secret-key-change-this"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


settings = get_settings()

# 确保上传目录存在
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
