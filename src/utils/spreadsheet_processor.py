"""
Módulo para processamento de planilhas Excel.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime
import re

from src.utils.config_loader import Config


class SpreadsheetProcessor:
    """Processador de planilhas Excel para automação do WhatsApp."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.phone_regex = re.compile(r'^\+?[1-9]\d{9,14}$')
        
    def load_spreadsheet(self, filepath: str) -> pd.DataFrame:
        """
        Carrega uma planilha Excel.
        
        Args:
            filepath: Caminho para o arquivo Excel
            
        Returns:
            DataFrame com os dados da planilha
            
        Raises:
            FileNotFoundError: Se o arquivo não existir
            ValueError: Se o arquivo não for um Excel válido
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {filepath}")
        
        self.logger.info(f"Carregando planilha: {filepath}")
        
        try:
            # Tenta diferentes engines de leitura
            try:
                df = pd.read_excel(
                    filepath,
                    sheet_name=self.config.spreadsheet.default_sheet,
                    dtype=str
                )
            except Exception:
                # Tenta ler sem especificar sheet
                df = pd.read_excel(filepath, dtype=str)
                
            self.logger.info(f"Planilha carregada. {len(df)} registros encontrados.")
            return df
            
        except Exception as e:
            self.logger.error(f"Erro ao carregar planilha: {e}")
            raise ValueError(f"Erro ao carregar planilha: {e}")
    
    def validate_dataframe(self, df: pd.DataFrame) -> bool:
        """
        Valida se o DataFrame contém as colunas necessárias.
        
        Args:
            df: DataFrame a ser validado
            
        Returns:
            True se válido, False caso contrário
        """
        required_cols = self.config.spreadsheet.required_columns
        
        # Verifica colunas obrigatórias
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            self.logger.error(f"Colunas obrigatórias faltando: {missing_cols}")
            self.logger.info(f"Colunas disponíveis: {list(df.columns)}")
            return False
        
        # Verifica se há dados
        if df.empty:
            self.logger.error("Planilha está vazia")
            return False
        
        self.logger.info("Validação da planilha concluída com sucesso")
        return True
    
    def clean_phone_number(self, phone: str) -> Optional[str]:
        """
        Limpa e valida um número de telefone.
        
        Args:
            phone: Número de telefone a ser limpo
            
        Returns:
            Número limpo ou None se inválido
        """
        if pd.isna(phone):
            return None
            
        # Remove tudo que não é dígito ou +
        cleaned = re.sub(r'[^\d+]', '', str(phone))
        
        # Remove zeros à esquerda
        cleaned = cleaned.lstrip('0')
        
        # Adiciona código do país se necessário
        if self.config.security.validate_phone_numbers:
            if not any(cleaned.startswith(code) for code in self.config.security.allowed_country_codes):
                # Adiciona código do Brasil como padrão
                if cleaned:
                    cleaned = '55' + cleaned
        
        # Valida o comprimento
        min_len = self.config.security.min_phone_length
        max_len = self.config.security.max_phone_length
        
        if not (min_len <= len(cleaned) <= max_len):
            self.logger.warning(f"Número com comprimento inválido: {cleaned} ({len(cleaned)} dígitos)")
            return None
        
        # Valida regex
        if not self.phone_regex.match(cleaned):
            self.logger.warning(f"Número com formato inválido: {cleaned}")
            return None
        
        return cleaned
    
    def process_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Processa o DataFrame para preparar os dados para envio.
        
        Args:
            df: DataFrame original
            
        Returns:
            DataFrame processado
        """
        self.logger.info("Processando dados da planilha...")
        
        # Cria uma cópia
        processed_df = df.copy()
        
        # Limpa números de telefone
        phone_col = self.config.spreadsheet.phone_column
        if phone_col in processed_df.columns:
            processed_df['telefone_limpo'] = processed_df[phone_col].apply(self.clean_phone_number)
            
            # Conta números inválidos
            invalid_count = processed_df['telefone_limpo'].isna().sum()
            if invalid_count > 0:
                self.logger.warning(f"{invalid_count} números de telefone inválidos encontrados")
        
        # Remove espaços em branco das strings
        for col in processed_df.select_dtypes(include=['object']).columns:
            processed_df[col] = processed_df[col].astype(str).str.strip()
        
        # Remove registros com telefone inválido
        processed_df = processed_df.dropna(subset=['telefone_limpo'])
        
        # Adiciona colunas de metadados
        processed_df['processado_em'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        processed_df['status'] = 'PENDENTE'
        processed_df['tentativas'] = 0
        processed_df['erro'] = ''
        
        self.logger.info(f"Processamento concluído. {len(processed_df)} registros válidos.")
        
        return processed_df
    
    def generate_message(self, row: pd.Series, template: Optional[str] = None) -> str:
        """
        Gera uma mensagem a partir de um template e dados da linha.
        
        Args:
            row: Série do DataFrame com dados do contato
            template: Template de mensagem (usa padrão se None)
            
        Returns:
            Mensagem gerada
        """
        if template is None:
            template = self.config.message.default_template
        
        message = template
        
        # Substitui variáveis
        for var_name, col_name in self.config.message.variables.items():
            placeholder = f'{{{{{var_name}}}}}'
            value = str(row.get(col_name, ''))
            message = message.replace(placeholder, value)
        
        # Adiciona data atual se necessário
        if '{{data}}' in message or '{{hoje}}' in message:
            today = datetime.now().strftime(self.config.spreadsheet.date_format)
            message = message.replace('{{data}}', today).replace('{{hoje}}', today)
        
        return message
    
    def save_report(self, df: pd.DataFrame, output_path: Optional[str] = None) -> str:
        """
        Salva um relatório de execução.
        
        Args:
            df: DataFrame com resultados
            output_path: Caminho de saída (usa config se None)
            
        Returns:
            Caminho do arquivo salvo
        """
        if output_path is None:
            output_path = Path(self.config.report.report_path)
        else:
            output_path = Path(output_path)
        
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Gera nome do arquivo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"relatorio_envio_{timestamp}"
        
        # Salva no formato especificado
        if self.config.report.report_format.value == 'excel':
            filepath = output_path / f"{filename}.xlsx"
            df.to_excel(filepath, index=False)
            self.logger.info(f"Relatório salvo em Excel: {filepath}")
            
        elif self.config.report.report_format.value == 'csv':
            filepath = output_path / f"{filename}.csv"
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            self.logger.info(f"Relatório salvo em CSV: {filepath}")
            
        else:  # JSON
            filepath = output_path / f"{filename}.json"
            df.to_json(filepath, orient='records', indent=2, force_ascii=False)
            self.logger.info(f"Relatório salvo em JSON: {filepath}")
        
        return str(filepath)
    
    def get_contacts_for_sending(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Extrai contatos prontos para envio do DataFrame.
        
        Args:
            df: DataFrame processado
            
        Returns:
            Lista de dicionários com dados dos contatos
        """
        contacts = []
        
        for _, row in df.iterrows():
            contact = {
                'telefone': row.get('telefone_limpo', ''),
                'nome': row.get(self.config.spreadsheet.name_column, ''),
                'dados': row.to_dict(),
                'status': row.get('status', 'PENDENTE'),
                'tentativas': row.get('tentativas', 0),
                'erro': row.get('erro', '')
            }
            
            # Gera mensagem
            contact['mensagem'] = self.generate_message(row)
            
            contacts.append(contact)
        
        return contacts
    
    def validate_file_path(self, filepath: str) -> Tuple[bool, str]:
        """
        Valida se um caminho de arquivo é válido.
        
        Args:
            filepath: Caminho do arquivo
            
        Returns:
            Tupla (válido, mensagem)
        """
        path = Path(filepath)
        
        if not path.exists():
            return False, f"Arquivo não encontrado: {filepath}"
            
        if path.suffix.lower() not in ['.xlsx', '.xls', '.csv']:
            return False, f"Formato não suportado: {path.suffix}. Use .xlsx, .xls ou .csv"
            
        if path.stat().st_size == 0:
            return False, "Arquivo está vazio"
            
        return True, "Arquivo válido"