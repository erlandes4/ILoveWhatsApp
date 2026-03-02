"""
Módulo de logging para o bot de automação.
"""

import sys
from pathlib import Path
from loguru import logger
from typing import Optional
from src.utils.config_loader import ConfigLoader


def setup_logger(config_path: Optional[str] = None) -> logger:
    """
    Configura o logger do sistema.
    
    Args:
        config_path: Caminho para o arquivo de configuração
        
    Returns:
        Instância do logger configurado
    """
    # Remove o logger padrão
    logger.remove()
    
    # Carrega configurações
    config = ConfigLoader(config_path).load()
    log_config = config.logging
    
    # Configurações de formatação
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    # Configuração para console
    logger.add(
        sys.stderr,
        format=log_format,
        level=log_config.level,
        colorize=True,
        backtrace=True,
        diagnose=True
    )
    
    # Configuração para arquivo
    log_file = Path(log_config.file)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        str(log_file),
        format=log_format,
        level=log_config.level,
        rotation=log_config.rotation,
        retention="30 days",
        compression=log_config.compression,
        backtrace=True,
        diagnose=True
    )
    
    # Log para arquivo de erros separado
    error_log_file = log_file.parent / "errors.log"
    logger.add(
        str(error_log_file),
        format=log_format,
        level="ERROR",
        rotation=log_config.rotation,
        retention="90 days",
        compression=log_config.compression,
        backtrace=True,
        diagnose=True
    )
    
    # Log para arquivo de debug
    debug_log_file = log_file.parent / "debug.log"
    logger.add(
        str(debug_log_file),
        format=log_format,
        level="DEBUG",
        rotation=log_config.rotation,
        retention="7 days",
        compression=log_config.compression,
        backtrace=True,
        diagnose=True
    )
    
    logger.info(f"Logger configurado. Nível: {log_config.level}")
    logger.info(f"Logs principais: {log_file}")
    logger.info(f"Logs de erro: {error_log_file}")
    logger.info(f"Logs de debug: {debug_log_file}")
    
    return logger


def get_logger(name: str = __name__) -> logger:
    """
    Obtém um logger para um módulo específico.
    
    Args:
        name: Nome do módulo
        
    Returns:
        Logger configurado
    """
    return logger.bind(name=name)