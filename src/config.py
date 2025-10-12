"""Configuration management for the application"""

import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    azure_openai_api_key: Optional[str] = Field(None, env="AZURE_OPENAI_API_KEY")
    azure_openai_endpoint: Optional[str] = Field(None, env="AZURE_OPENAI_ENDPOINT")
    
    # LM Studio (Local LLM)
    lm_studio_base_url: str = Field("http://localhost:1234/v1", env="LM_STUDIO_BASE_URL")
    lm_studio_model: Optional[str] = Field(None, env="LM_STUDIO_MODEL")
    
    # Application Settings
    api_host: str = Field("0.0.0.0", env="API_HOST")
    api_port: int = Field(8000, env="API_PORT")
    debug: bool = Field(False, env="DEBUG")
    
    # Model Paths
    yolo_model_path: str = Field("models/yolo/best.pt", env="YOLO_MODEL_PATH")
    sam_model_path: str = Field("models/sam/sam_vit_h.pth", env="SAM_MODEL_PATH")
    
    # Processing Settings
    max_image_size: int = Field(4096, env="MAX_IMAGE_SIZE")
    confidence_threshold: float = Field(0.5, env="CONFIDENCE_THRESHOLD")
    iou_threshold: float = Field(0.45, env="IOU_THRESHOLD")
    
    # Directories
    project_root: Path = Path(__file__).parent.parent
    upload_dir: Path = Field(default=Path("data/uploads"), env="UPLOAD_DIR")
    output_dir: Path = Field(default=Path("data/outputs"), env="OUTPUT_DIR")
    model_dir: Path = Field(default=Path("models"), env="MODEL_DIR")
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Convert relative paths to absolute
        if not self.upload_dir.is_absolute():
            self.upload_dir = self.project_root / self.upload_dir
        if not self.output_dir.is_absolute():
            self.output_dir = self.project_root / self.output_dir
        if not self.model_dir.is_absolute():
            self.model_dir = self.project_root / self.model_dir
        
        # Create directories if they don't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.model_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
