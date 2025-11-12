from sqlalchemy import Column, String, DateTime, Enum, Text, JSON
from sqlalchemy.sql import func
import enum
import uuid
from ..core.database import Base


class ProjectStatus(str, enum.Enum):
    """项目状态枚举"""

    CREATED = "created"  # 已创建
    UPLOADED = "uploaded"  # 已上传数据
    CONFIGURED = "configured"  # 已配置分析
    ANALYZING = "analyzing"  # 分析中
    COMPLETED = "completed"  # 已完成
    ERROR = "error"  # 错误


class Project(Base):
    """项目模型"""

    __tablename__ = "projects"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.CREATED, nullable=False)

    # 文件路径
    excel_file_path = Column(String(512), nullable=True)
    json_structure_path = Column(String(512), nullable=True)

    # 分析配置（JSON格式存储）
    analysis_config = Column(JSON, nullable=True)

    # AI配置（加密后的配置）
    ai_config_encrypted = Column(Text, nullable=True)

    # 分析结果路径
    descriptive_stats_path = Column(String(512), nullable=True)
    cross_analysis_path = Column(String(512), nullable=True)
    report_path = Column(String(512), nullable=True)

    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Project(id={self.id}, name={self.name}, status={self.status})>"
