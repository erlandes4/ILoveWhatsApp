"""
Módulo para carregamento de configurações do bot.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class BrowserMode(Enum):
    """Modos de execução do navegador."""
    HEADLESS = "headless"
    NORMAL = "normal"
    

class ReportFormat(Enum):
    """Formatos de relatório."""
    EXCEL = "excel"
    CSV = "csv"
    JSON = "json"


@dataclass
class WhatsAppConfig:
    """Configurações do WhatsApp Web."""
    url: str = "https://web.whatsapp.com"
    timeout_login: int = 60
    timeout_element: int = 10


@dataclass
class BrowserConfig:
    """Configurações do navegador."""
    headless: bool = False
    mode: BrowserMode = BrowserMode.NORMAL
    download_path: str = "./downloads"
    user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


@dataclass
class DeliveryConfig:
    """Configurações de envio."""
    delay_between_messages: float = 3.0
    max_retries: int = 3
    retry_delay: float = 5.0
    group_sending: bool = False


@dataclass
class SpreadsheetConfig:
    """Configurações da planilha."""
    default_sheet: str = "Contatos"
    phone_column: str = "numero"
    name_column: str = "nome"
    required_columns: list = field(default_factory=lambda: ["numero", "nome"])
    date_format: str = "%d/%m/%Y"


@dataclass
class MessageConfig:
    """Configurações de mensagem."""
    default_template: str = "Olá {{nome}}! Esta é uma mensagem automática."
    variables: Dict[str, str] = field(default_factory=lambda: {"nome": "nome", "numero": "numero"})
    include_attachment: bool = False
    attachment_path: str = "./attachments"


@dataclass
class LoggingConfig:
    """Configurações de log."""
    level: str = "INFO"
    file: str = "./logs/whatsapp_bot.log"
    max_size: str = "10 MB"
    rotation: str = "1 day"
    compression: str = "zip"


@dataclass
class SecurityConfig:
    """Configurações de segurança."""
    validate_phone_numbers: bool = True
    min_phone_length: int = 10
    max_phone_length: int = 15
    allowed_country_codes: list = field(default_factory=lambda: ["55", "1"])


@dataclass
class ReportConfig:
    """Configurações de relatório."""
    generate_report: bool = True
    report_path: str = "./data/output"
    report_format: ReportFormat = ReportFormat.EXCEL
    include_timestamps: bool = True
    include_status: bool = True


@dataclass
class Config:
    """Configuração completa do bot."""
    whatsapp: WhatsAppConfig = field(default_factory=WhatsAppConfig)
    browser: BrowserConfig = field(default_factory=BrowserConfig)
    delivery: DeliveryConfig = field(default_factory=DeliveryConfig)
    spreadsheet: SpreadsheetConfig = field(default_factory=SpreadsheetConfig)
    message: MessageConfig = field(default_factory=MessageConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    security: SecurityConfig = field(default_factory=SecurityConfig)
    report: ReportConfig = field(default_factory=ReportConfig)


class ConfigLoader:
    """Carregador de configurações do YAML para objetos Python."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or Path(__file__).parent.parent / "config" / "config.yaml"
        
    def load(self) -> Config:
        """Carrega configurações do arquivo YAML."""
        try:
            # Verifica se o arquivo existe
            if not os.path.exists(self.config_path):
                print(f"⚠️  Arquivo de configuração não encontrado: {self.config_path}")
                print("Usando configurações padrão...")
                return Config()
            
            # Carrega o YAML
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
                
            if not config_data:
                return Config()
                
            # Converte dicionário para objetos Config
            return self._dict_to_config(config_data)
            
        except yaml.YAMLError as e:
            print(f"❌ Erro ao analisar arquivo YAML: {e}")
            print("Usando configurações padrão...")
            return Config()
        except Exception as e:
            print(f"❌ Erro ao carregar configurações: {e}")
            return Config()
    
    def _dict_to_config(self, data: Dict[str, Any]) -> Config:
        """Converte dicionário para objeto Config."""
        # Configurações do WhatsApp
        whatsapp_data = data.get('whatsapp', {})
        whatsapp = WhatsAppConfig(
            url=whatsapp_data.get('url', "https://web.whatsapp.com"),
            timeout_login=whatsapp_data.get('timeout_login', 60),
            timeout_element=whatsapp_data.get('timeout_element', 10)
        )
        
        # Configurações do navegador
        browser_data = data.get('browser', {})
        browser = BrowserConfig(
            headless=browser_data.get('headless', False),
            mode=BrowserMode.NORMAL if not browser_data.get('headless') else BrowserMode.HEADLESS,
            download_path=browser_data.get('download_path', "./downloads"),
            user_agent=browser_data.get('user_agent', "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        )
        
        # Configurações de envio
        delivery_data = data.get('delivery', {})
        delivery = DeliveryConfig(
            delay_between_messages=delivery_data.get('delay_between_messages', 3.0),
            max_retries=delivery_data.get('max_retries', 3),
            retry_delay=delivery_data.get('retry_delay', 5.0),
            group_sending=delivery_data.get('group_sending', False)
        )
        
        # Configurações da planilha
        spreadsheet_data = data.get('spreadsheet', {})
        spreadsheet = SpreadsheetConfig(
            default_sheet=spreadsheet_data.get('default_sheet', "Contatos"),
            phone_column=spreadsheet_data.get('phone_column', "numero"),
            name_column=spreadsheet_data.get('name_column', "nome"),
            required_columns=spreadsheet_data.get('required_columns', ["numero", "nome"]),
            date_format=spreadsheet_data.get('date_format', "%d/%m/%Y")
        )
        
        # Configurações de mensagem
        message_data = data.get('message', {})
        message = MessageConfig(
            default_template=message_data.get('default_template', "Olá {{nome}}! Esta é uma mensagem automática."),
            variables=message_data.get('variables', {"nome": "nome", "numero": "numero"}),
            include_attachment=message_data.get('include_attachment', False),
            attachment_path=message_data.get('attachment_path', "./attachments")
        )
        
        # Configurações de log
        logging_data = data.get('logging', {})
        logging = LoggingConfig(
            level=logging_data.get('level', "INFO"),
            file=logging_data.get('file', "./logs/whatsapp_bot.log"),
            max_size=logging_data.get('max_size', "10 MB"),
            rotation=logging_data.get('rotation', "1 day"),
            compression=logging_data.get('compression', "zip")
        )
        
        # Configurações de segurança
        security_data = data.get('security', {})
        security = SecurityConfig(
            validate_phone_numbers=security_data.get('validate_phone_numbers', True),
            min_phone_length=security_data.get('min_phone_length', 10),
            max_phone_length=security_data.get('max_phone_length', 15),
            allowed_country_codes=security_data.get('allowed_country_codes', ["55", "1"])
        )
        
        # Configurações de relatório
        report_data = data.get('report', {})
        report_format_str = report_data.get('report_format', "excel").upper()
        try:
            report_format = ReportFormat[report_format_str]
        except KeyError:
            report_format = ReportFormat.EXCEL
            
        report = ReportConfig(
            generate_report=report_data.get('generate_report', True),
            report_path=report_data.get('report_path', "./data/output"),
            report_format=report_format,
            include_timestamps=report_data.get('include_timestamps', True),
            include_status=report_data.get('include_status', True)
        )
        
        return Config(
            whatsapp=whatsapp,
            browser=browser,
            delivery=delivery,
            spreadsheet=spreadsheet,
            message=message,
            logging=logging,
            security=security,
            report=report
        )