"""
Production-grade logging configuration
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any
from loguru import logger
import traceback


class JsonFormatter(logging.Formatter):
    """JSON log formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = {
                "type": record.exc_info[0].__name__,
                "message": str(record.exc_info[1]),
                "traceback": traceback.format_exception(*record.exc_info)
            }
        
        # Add extra fields
        for key, value in record.__dict__.items():
            if key not in ["name", "msg", "args", "created", "filename", "funcName", 
                          "levelname", "levelno", "lineno", "module", "msecs", 
                          "pathname", "process", "processName", "relativeCreated", 
                          "thread", "threadName", "exc_info", "exc_text", "stack_info"]:
                log_data[key] = value
        
        return json.dumps(log_data)


class LoggerConfig:
    """Logger configuration manager"""
    
    def __init__(
        self,
        log_level: str = "INFO",
        log_format: str = "json",
        log_file: Optional[Path] = None,
        enable_console: bool = True,
        enable_file: bool = True,
        rotation: str = "100 MB",
        retention: str = "30 days",
        compression: str = "zip"
    ):
        self.log_level = log_level
        self.log_format = log_format
        self.log_file = log_file or Path("logs/financial_agent.log")
        self.enable_console = enable_console
        self.enable_file = enable_file
        self.rotation = rotation
        self.retention = retention
        self.compression = compression
        
        # Ensure log directory exists
        if self.enable_file:
            self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def configure(self):
        """Configure loguru logger"""
        # Remove default handler
        logger.remove()
        
        # Configure format
        if self.log_format == "json":
            log_format = self._json_format
        else:
            log_format = (
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
                "<level>{message}</level>"
            )
        
        # Add console handler
        if self.enable_console:
            logger.add(
                sys.stdout,
                format=log_format,
                level=self.log_level,
                colorize=True if self.log_format != "json" else False
            )
        
        # Add file handler
        if self.enable_file:
            logger.add(
                self.log_file,
                format=log_format,
                level=self.log_level,
                rotation=self.rotation,
                retention=self.retention,
                compression=self.compression,
                serialize=self.log_format == "json"
            )
        
        # Add error file handler
        if self.enable_file:
            error_log = self.log_file.parent / f"{self.log_file.stem}_errors{self.log_file.suffix}"
            logger.add(
                error_log,
                format=log_format,
                level="ERROR",
                rotation=self.rotation,
                retention=self.retention,
                compression=self.compression,
                serialize=self.log_format == "json"
            )
    
    def _json_format(self, record: Dict) -> str:
        """Format log record as JSON"""
        log_data = {
            "timestamp": record["time"].isoformat(),
            "level": record["level"].name,
            "logger": record["name"],
            "message": record["message"],
            "module": record["module"],
            "function": record["function"],
            "line": record["line"],
        }
        
        # Add exception info
        if record["exception"]:
            log_data["exception"] = {
                "type": record["exception"].type.__name__,
                "value": str(record["exception"].value),
                "traceback": record["exception"].traceback
            }
        
        # Add extra fields
        if "extra" in record:
            log_data.update(record["extra"])
        
        return json.dumps(log_data)


def get_logger(
    name: str,
    log_level: Optional[str] = None,
    extra_fields: Optional[Dict[str, Any]] = None
) -> logger:
    """
    Get a configured logger instance
    
    Args:
        name: Logger name (usually __name__)
        log_level: Override log level
        extra_fields: Additional fields to include in logs
        
    Returns:
        Configured logger instance
    """
    # Bind extra fields if provided
    if extra_fields:
        return logger.bind(**extra_fields)
    
    # Override log level if provided
    if log_level:
        return logger.opt(depth=1).bind(override_level=log_level)
    
    return logger.bind(logger_name=name)


# Configure default logger
def setup_logging(
    log_level: str = "INFO",
    log_format: str = "json",
    log_dir: str = "logs"
):
    """
    Setup logging configuration
    
    Args:
        log_level: Logging level
        log_format: Format (json or text)
        log_dir: Directory for log files
    """
    config = LoggerConfig(
        log_level=log_level,
        log_format=log_format,
        log_file=Path(log_dir) / "financial_agent.log"
    )
    config.configure()
    
    # Log startup
    logger.info(
        "Logging configured",
        extra={
            "log_level": log_level,
            "log_format": log_format,
            "log_dir": log_dir
        }
    )


# Specialized loggers for different components
class AgentLogger:
    """Specialized logger for agent operations"""
    
    def __init__(self, session_id: str):
        self.logger = get_logger("agent", extra_fields={"session_id": session_id})
    
    def log_query(self, query: str, user_id: Optional[str] = None):
        """Log user query"""
        self.logger.info(
            "Query received",
            extra={
                "query": query[:200],  # Truncate long queries
                "user_id": user_id,
                "query_length": len(query)
            }
        )
    
    def log_response(self, response: str, processing_time: float, success: bool):
        """Log agent response"""
        self.logger.info(
            "Response generated",
            extra={
                "success": success,
                "processing_time": processing_time,
                "response_length": len(response)
            }
        )
    
    def log_tool_use(self, tool_name: str, inputs: Dict, output: Any):
        """Log tool usage"""
        self.logger.debug(
            f"Tool {tool_name} executed",
            extra={
                "tool": tool_name,
                "inputs": inputs,
                "output_type": type(output).__name__
            }
        )
    
    def log_compliance_check(self, result: Dict):
        """Log compliance check results"""
        level = "WARNING" if not result.get("is_compliant") else "INFO"
        self.logger.log(
            level,
            "Compliance check performed",
            extra={
                "is_compliant": result.get("is_compliant"),
                "issues": result.get("issues", []),
                "risk_level": result.get("risk_level")
            }
        )
    
    def log_error(self, error: Exception, context: Optional[Dict] = None):
        """Log error with context"""
        self.logger.error(
            f"Error occurred: {str(error)}",
            extra={
                "error_type": type(error).__name__,
                "context": context or {}
            },
            exc_info=True
        )


class PerformanceLogger:
    """Logger for performance metrics"""
    
    def __init__(self):
        self.logger = get_logger("performance")
    
    def log_latency(self, operation: str, latency: float, metadata: Optional[Dict] = None):
        """Log operation latency"""
        self.logger.info(
            f"Operation {operation} completed",
            extra={
                "operation": operation,
                "latency_ms": latency * 1000,
                "metadata": metadata or {}
            }
        )
    
    def log_throughput(self, operation: str, count: int, duration: float):
        """Log throughput metrics"""
        throughput = count / duration if duration > 0 else 0
        self.logger.info(
            f"Throughput for {operation}",
            extra={
                "operation": operation,
                "count": count,
                "duration_seconds": duration,
                "throughput_per_second": throughput
            }
        )
    
    def log_resource_usage(self, cpu_percent: float, memory_mb: float, disk_io: Dict):
        """Log resource usage"""
        self.logger.info(
            "Resource usage",
            extra={
                "cpu_percent": cpu_percent,
                "memory_mb": memory_mb,
                "disk_io": disk_io
            }
        )


class SecurityLogger:
    """Logger for security events"""
    
    def __init__(self):
        self.logger = get_logger("security")
    
    def log_authentication(self, user_id: str, success: bool, method: str):
        """Log authentication attempts"""
        level = "INFO" if success else "WARNING"
        self.logger.log(
            level,
            f"Authentication {'successful' if success else 'failed'}",
            extra={
                "user_id": user_id,
                "success": success,
                "method": method
            }
        )
    
    def log_authorization(self, user_id: str, resource: str, action: str, allowed: bool):
        """Log authorization checks"""
        self.logger.info(
            f"Authorization check for {resource}",
            extra={
                "user_id": user_id,
                "resource": resource,
                "action": action,
                "allowed": allowed
            }
        )
    
    def log_suspicious_activity(self, activity_type: str, details: Dict):
        """Log suspicious activities"""
        self.logger.warning(
            f"Suspicious activity detected: {activity_type}",
            extra={
                "activity_type": activity_type,
                "details": details
            }
        )


# Initialize default logger
setup_logging()