"""
Configuration management for Financial Advisory Agent
"""

import os
from typing import Optional, Dict, Any
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field, SecretStr
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config(BaseSettings):
    """
    Application configuration with environment variable support
    """
    
    # API Keys
    openai_api_key: Optional[SecretStr] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[SecretStr] = Field(None, env="ANTHROPIC_API_KEY")
    cohere_api_key: Optional[SecretStr] = Field(None, env="COHERE_API_KEY")
    alpha_vantage_api_key: Optional[SecretStr] = Field(None, env="ALPHA_VANTAGE_API_KEY")
    fred_api_key: Optional[SecretStr] = Field(None, env="FRED_API_KEY")
    
    # Model Configuration
    model_provider: str = Field("openai", env="MODEL_PROVIDER")
    model_name: str = Field("gpt-4-turbo-preview", env="MODEL_NAME")
    embedding_model: str = Field("text-embedding-ada-002", env="EMBEDDING_MODEL")
    temperature: float = Field(0.3, env="TEMPERATURE")
    max_tokens: int = Field(2000, env="MAX_TOKENS")
    
    # Agent Configuration
    agent_mode: str = Field("production", env="AGENT_MODE")  # development, staging, production
    enable_streaming: bool = Field(True, env="ENABLE_STREAMING")
    enable_caching: bool = Field(True, env="ENABLE_CACHING")
    cache_ttl: int = Field(3600, env="CACHE_TTL")  # seconds
    max_iterations: int = Field(5, env="MAX_ITERATIONS")
    
    # Knowledge Base Configuration
    vector_store_type: str = Field("faiss", env="VECTOR_STORE_TYPE")  # faiss, chroma, pinecone
    chunk_size: int = Field(500, env="CHUNK_SIZE")
    chunk_overlap: int = Field(50, env="CHUNK_OVERLAP")
    enable_reranking: bool = Field(True, env="ENABLE_RERANKING")
    retrieval_k: int = Field(5, env="RETRIEVAL_K")
    
    # Guardrails Configuration
    content_filter_level: str = Field("high", env="CONTENT_FILTER_LEVEL")  # low, medium, high
    compliance_jurisdictions: str = Field("US,EU", env="COMPLIANCE_JURISDICTIONS")
    enable_compliance_check: bool = Field(True, env="ENABLE_COMPLIANCE_CHECK")
    strict_compliance_mode: bool = Field(False, env="STRICT_COMPLIANCE_MODE")
    max_investment_amount: float = Field(1000000, env="MAX_INVESTMENT_AMOUNT")
    
    # Database Configuration
    database_url: Optional[str] = Field(None, env="DATABASE_URL")
    redis_url: Optional[str] = Field(None, env="REDIS_URL")
    mongodb_url: Optional[str] = Field(None, env="MONGODB_URL")
    
    # Monitoring Configuration
    enable_monitoring: bool = Field(True, env="ENABLE_MONITORING")
    prometheus_port: int = Field(8000, env="PROMETHEUS_PORT")
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field("json", env="LOG_FORMAT")  # json, text
    
    # Security Configuration
    enable_auth: bool = Field(True, env="ENABLE_AUTH")
    jwt_secret: Optional[SecretStr] = Field(None, env="JWT_SECRET")
    jwt_algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    jwt_expiration: int = Field(3600, env="JWT_EXPIRATION")  # seconds
    cors_origins: str = Field("*", env="CORS_ORIGINS")
    
    # Rate Limiting
    rate_limit_enabled: bool = Field(True, env="RATE_LIMIT_ENABLED")
    rate_limit_requests: int = Field(100, env="RATE_LIMIT_REQUESTS")
    rate_limit_period: int = Field(3600, env="RATE_LIMIT_PERIOD")  # seconds
    
    # File Paths
    data_dir: Path = Field(Path("data"), env="DATA_DIR")
    logs_dir: Path = Field(Path("logs"), env="LOGS_DIR")
    cache_dir: Path = Field(Path(".cache"), env="CACHE_DIR")
    
    # Feature Flags
    enable_market_data: bool = Field(True, env="ENABLE_MARKET_DATA")
    enable_tax_calculator: bool = Field(True, env="ENABLE_TAX_CALCULATOR")
    enable_portfolio_optimization: bool = Field(True, env="ENABLE_PORTFOLIO_OPTIMIZATION")
    enable_risk_analysis: bool = Field(True, env="ENABLE_RISK_ANALYSIS")
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
        "extra": "allow"  # Allow extra fields from environment
    }
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for a specific provider"""
        key_map = {
            "openai": self.openai_api_key,
            "anthropic": self.anthropic_api_key,
            "cohere": self.cohere_api_key,
            "alpha_vantage": self.alpha_vantage_api_key,
            "fred": self.fred_api_key
        }
        
        key = key_map.get(provider.lower())
        return key.get_secret_value() if key else None
    
    def get_compliance_jurisdictions(self) -> list:
        """Parse compliance jurisdictions"""
        return [j.strip() for j in self.compliance_jurisdictions.split(",")]
    
    def get_cors_origins(self) -> list:
        """Parse CORS origins"""
        if self.cors_origins == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",")]
    
    def validate_config(self) -> Dict[str, Any]:
        """Validate configuration and return status"""
        issues = []
        warnings = []
        
        # Check required API keys based on provider
        if self.model_provider == "openai" and not self.openai_api_key:
            issues.append("OpenAI API key required but not provided")
        elif self.model_provider == "anthropic" and not self.anthropic_api_key:
            issues.append("Anthropic API key required but not provided")
        
        # Check database configuration
        if not any([self.database_url, self.redis_url, self.mongodb_url]):
            warnings.append("No database configured, using in-memory storage")
        
        # Check security configuration
        if self.enable_auth and not self.jwt_secret:
            issues.append("Authentication enabled but JWT secret not provided")
        
        # Check file paths
        for path_attr in ["data_dir", "logs_dir", "cache_dir"]:
            path = getattr(self, path_attr)
            if not path.exists():
                try:
                    path.mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    issues.append(f"Cannot create {path_attr}: {str(e)}")
        
        # Validate model configuration
        if self.temperature < 0 or self.temperature > 2:
            warnings.append(f"Temperature {self.temperature} outside recommended range (0-2)")
        
        if self.max_tokens < 100:
            warnings.append(f"Max tokens {self.max_tokens} might be too low")
        
        # Validate rate limiting
        if self.rate_limit_enabled and self.rate_limit_requests < 10:
            warnings.append("Rate limit might be too restrictive")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "warnings": warnings,
            "mode": self.agent_mode,
            "provider": self.model_provider,
            "model": self.model_name
        }
    
    def to_dict(self, include_secrets: bool = False) -> Dict[str, Any]:
        """Export configuration as dictionary"""
        data = {}
        for field_name, field_value in self:
            if isinstance(field_value, SecretStr):
                if include_secrets:
                    data[field_name] = field_value.get_secret_value()
                else:
                    data[field_name] = "***REDACTED***"
            elif isinstance(field_value, Path):
                data[field_name] = str(field_value)
            else:
                data[field_name] = field_value
        return data


class DevelopmentConfig(Config):
    """Development environment configuration"""
    agent_mode: str = "development"
    log_level: str = "DEBUG"
    enable_monitoring: bool = False
    enable_auth: bool = False
    rate_limit_enabled: bool = False
    strict_compliance_mode: bool = False


class StagingConfig(Config):
    """Staging environment configuration"""
    agent_mode: str = "staging"
    log_level: str = "INFO"
    enable_monitoring: bool = True
    strict_compliance_mode: bool = True


class ProductionConfig(Config):
    """Production environment configuration"""
    agent_mode: str = "production"
    log_level: str = "WARNING"
    enable_monitoring: bool = True
    enable_auth: bool = True
    rate_limit_enabled: bool = True
    strict_compliance_mode: bool = True
    enable_caching: bool = True


def get_config(mode: Optional[str] = None) -> Config:
    """
    Get configuration based on mode
    
    Args:
        mode: Configuration mode (development, staging, production)
        
    Returns:
        Config instance
    """
    mode = mode or os.getenv("AGENT_MODE", "production")
    
    config_map = {
        "development": DevelopmentConfig,
        "staging": StagingConfig,
        "production": ProductionConfig
    }
    
    config_class = config_map.get(mode, Config)
    return config_class()


# Global config instance
config = get_config()