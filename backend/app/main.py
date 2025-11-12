from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os

from .core import settings, init_db
from .api.v1 import project, upload, analysis, results, report, config as ai_config


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    init_db()
    print(f"✓ 数据库初始化完成")
    print(f"✓ 上传目录: {settings.UPLOAD_DIR}")

    yield

    # 关闭时的清理工作
    print("应用关闭")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# CORS配置
origins = [
    "http://localhost:5173",  # 本地开发
    "http://localhost:3000",
]

# 添加生产环境前端URL
if settings.FRONTEND_URL:
    origins.append(settings.FRONTEND_URL)

# 从环境变量中读取额外的允许源
additional_origins = os.getenv("ADDITIONAL_CORS_ORIGINS", "")
if additional_origins:
    origins.extend(additional_origins.split(","))

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 根路径
@app.get("/")
async def root():
    return {
        "message": f"欢迎使用{settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "status": "running",
    }


# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}


# 注册API路由
@app.get("/api/health")
async def api_health():
    return {"status": "ok", "version": settings.APP_VERSION}


# 注册v1版本API路由
app.include_router(project.router, prefix="/api/v1", tags=["项目管理"])
app.include_router(upload.router, prefix="/api/v1", tags=["文件上传"])
app.include_router(analysis.router, prefix="/api/v1", tags=["分析任务"])
app.include_router(results.router, prefix="/api/v1", tags=["结果查询"])
app.include_router(report.router, prefix="/api/v1", tags=["报告生成"])
app.include_router(ai_config.router, prefix="/api/v1", tags=["AI配置"])


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": f"服务器内部错误: {str(exc)}",
            "data": None,
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
