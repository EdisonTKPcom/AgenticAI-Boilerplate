"""Application settings and configuration management."""

import os
from pathlib import Path
from typing import Optional

from pydantic import BaseSettings, Field
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # API Keys
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    serper_api_key: Optional[str] = Field(None, env="SERPER_API_KEY")
    google_api_key: Optional[str] = Field(None, env="GOOGLE_API_KEY")
    google_cse_id: Optional[str] = Field(None, env="GOOGLE_CSE_ID")
    
    # Model Configuration
    default_model: str = Field("gpt-4-turbo-preview", env="DEFAULT_MODEL")
    default_temperature: float = Field(0.7, env="DEFAULT_TEMPERATURE")
    max_iterations: int = Field(10, env="MAX_ITERATIONS")
    
    # Database and Storage
    chroma_persist_directory: str = Field("./data/chroma_db", env="CHROMA_PERSIST_DIRECTORY")
    json_memory_file: str = Field("./data/memory.json", env="JSON_MEMORY_FILE")
    
    # Logging
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_file: str = Field("./logs/agentic_ai.log", env="LOG_FILE")
    
    # Memory Settings
    vector_memory_collection: str = Field("agent_memory", env="VECTOR_MEMORY_COLLECTION")
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        """Initialize settings and create necessary directories."""
        super().__init__(**kwargs)
        self._create_directories()
    
    def _create_directories(self) -> None:
        """Create necessary directories if they don't exist."""
        directories = [
            Path(self.chroma_persist_directory).parent,
            Path(self.json_memory_file).parent,
            Path(self.log_file).parent,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @property
    def data_dir(self) -> Path:
        """Get the data directory path."""
        return Path("./data")
    
    @property
    def logs_dir(self) -> Path:
        """Get the logs directory path."""
        return Path("./logs")


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """Reload settings from environment variables."""
    global _settings
    _settings = Settings()
    return _settings
