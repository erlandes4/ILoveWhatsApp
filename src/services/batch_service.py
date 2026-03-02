"""
Serviço para gerenciamento de envios em lote.
"""

import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

from src.utils.config_loader import Config
from src.utils.spreadsheet_processor import SpreadsheetProcessor
from src.utils.logger import get_logger


class BatchService:
    """Serviço para processamento de envios em lote."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = get_logger(__name__)
        self.processor = SpreadsheetProcessor(config)
        
    def process_batch(
        self, 
        spreadsheet_path: str,
        template_path: Optional[str] = None,
        max_workers: int = 1,
        batch_size: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Processa um lote de envios.
        
        Args:
            spreadsheet_path: Caminho da planilha
            template_path: Caminho do template de mensagem
            max_workers: Número máximo de workers paralelos
            batch_size: Tamanho do lote (None = todos)
            
        Returns:
            Dicionário com resultados do lote
        """
        start_time = time.time()
        
        try:
            self.logger.info(f"Iniciando processamento em lote: {spreadsheet_path}")
            
            # Carrega dados
            df = self.processor.load_spreadsheet(spreadsheet_path)
            if not self.processor.validate_dataframe(df):
                return {
                    'success': False,
                    'error': 'Planilha inválida',
                    'processed': 0,
                    'failed': 0
                }
            
            # Processa DataFrame
            processed_df = self.processor.process_dataframe(df)
            contacts = self.processor.get_contacts_for_sending(processed_df)
            
            # Limita tamanho do lote se especificado
            if batch_size and len(contacts) > batch_size:
                contacts = contacts[:batch_size]
                self.logger.info(f"Limitando lote a {batch_size} contatos")
            
            # Carrega template se fornecido
            template = None
            if template_path:
                template_file = Path(template_path)
                if template_file.exists():
                    with open(template_file, 'r', encoding='utf-8') as f:
                        template = f.read()
                    self.logger.info(f"Template carregado: {template_path}")
                else:
                    self.logger.warning(f"Template não encontrado: {template_path}")
            
            # Atualiza mensagens com template personalizado
            if template:
                for contact in contacts:
                    contact['mensagem'] = self.processor.generate_message(
                        contact['dados'], 
                        template
                    )
            
            # Processa em paralelo ou sequencial
            if max_workers > 1:
                results = self._process_parallel(contacts, max_workers)
            else:
                results = self._process_sequential(contacts)
            
            # Atualiza DataFrame com resultados
            for result in results:
                idx = processed_df.index[
                    processed_df['telefone_limpo'] == result['telefone']
                ].tolist()
                
                if idx:
                    processed_df.at[idx[0], 'status'] = result['status']
                    processed_df.at[idx[0], 'tentativas'] = result['tentativas']
                    processed_df.at[idx[0], 'erro'] = result['erro']
                    processed_df.at[idx[0], 'enviado_em'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Salva relatório
            if self.config.report.generate_report:
                report_path = self.processor.save_report(processed_df)
                self.logger.info(f"Relatório salvo: {report_path}")
            else:
                report_path = None
            
            # Calcula estatísticas
            elapsed_time = time.time() - start_time
            sent_count = len([r for r in results if r['status'] == 'ENVIADO'])
            failed_count = len([r for r in results if r['status'] in ['ERRO', 'FALHA']])
            
            # Log de resumo
            self.logger.info(f"\n📊 RESUMO DO LOTE:")
            self.logger.info(f"⏱️  Tempo total: {elapsed_time:.2f} segundos")
            self.logger.info(f"📄 Total processado: {len(results)}")
            self.logger.info(f"✅ Enviados: {sent_count}")
            self.logger.info(f"❌ Falhas: {failed_count}")
            self.logger.info(f"📈 Taxa de sucesso: {sent_count/len(results)*100:.1f}%")
            
            if report_path:
                self.logger.info(f"📁 Relatório: {report_path}")
            
            return {
                'success': sent_count > 0,
                'processed': len(results),
                'sent': sent_count,
                'failed': failed_count,
                'elapsed_time': elapsed_time,
                'report_path': report_path,
                'results': results[:10]  # Primeiros 10 resultados para inspeção
            }
            
        except Exception as e:
            self.logger.error(f"Erro no processamento em lote: {e}")
            return {
                'success': False,
                'error': str(e),
                'processed': 0,
                'failed': 0
            }
    
    def _process_sequential(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Processa contatos sequencialmente."""
        results = []
        total = len(contacts)
        
        self.logger.info(f"Processamento sequencial de {total} contatos")
        
        for i, contact in enumerate(contacts, 1):
            try:
                # Simulação de envio (será substituído pelo bot real)
                self.logger.info(f"[{i}/{total}] Processando {contact['telefone']}")
                
                # TODO: Substituir por chamada real ao WhatsAppBot
                # Por enquanto, simulamos um envio
                time.sleep(self.config.delivery.delay_between_messages)
                
                # Simula sucesso/erro aleatório para teste
                import random
                if random.random() > 0.2:  # 80% de sucesso
                    contact['status'] = 'ENVIADO'
                    contact['tentativas'] = 1
                    contact['erro'] = ''
                else:
                    contact['status'] = 'ERRO'
                    contact['tentativas'] = 1
                    contact['erro'] = 'Erro simulado para teste'
                
                results.append(contact)
                
                # Progresso
                if i % 10 == 0:
                    progress = (i / total) * 100
                    self.logger.info(f"Progresso: {progress:.1f}% ({i}/{total})")
                    
            except Exception as e:
                self.logger.error(f"Erro ao processar contato: {e}")
                contact['status'] = 'FALHA'
                contact['erro'] = str(e)
                results.append(contact)
        
        return results
    
    def _process_parallel(self, contacts: List[Dict[str, Any]], max_workers: int) -> List[Dict[str, Any]]:
        """Processa contatos em paralelo."""
        self.logger.info(f"Processamento paralelo com {max_workers} workers")
        
        results = []
        total = len(contacts)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submete tarefas
            future_to_contact = {
                executor.submit(self._process_single_contact, contact, i, total): contact
                for i, contact in enumerate(contacts, 1)
            }
            
            # Coleta resultados
            for future in as_completed(future_to_contact):
                contact = future_to_contact[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    self.logger.error(f"Erro no worker: {e}")
                    contact['status'] = 'FALHA'
                    contact['erro'] = str(e)
                    results.append(contact)
                
                # Progresso
                if len(results) % 10 == 0:
                    progress = (len(results) / total) * 100
                    self.logger.info(f"Progresso: {progress:.1f}% ({len(results)}/{total})")
        
        return results
    
    def _process_single_contact(self, contact: Dict[str, Any], index: int, total: int) -> Dict[str, Any]:
        """Processa um único contato (para execução paralela)."""
        self.logger.debug(f"Worker processando [{index}/{total}]: {contact['telefone']}")
        
        try:
            # Simulação de envio
            time.sleep(self.config.delivery.delay_between_messages)
            
            # Simula sucesso/erro aleatório
            import random
            if random.random() > 0.2:
                contact['status'] = 'ENVIADO'
                contact['tentativas'] = 1
                contact['erro'] = ''
            else:
                contact['status'] = 'ERRO'
                contact['tentativas'] = 1
                contact['erro'] = 'Erro simulado para teste'
            
            return contact
            
        except Exception as e:
            self.logger.error(f"Erro no worker para {contact['telefone']}: {e}")
            contact['status'] = 'FALHA'
            contact['erro'] = str(e)
            return contact
    
    def validate_batch(self, spreadsheet_path: str) -> Tuple[bool, str, int]:
        """
        Valida um lote antes do processamento.
        
        Args:
            spreadsheet_path: Caminho da planilha
            
        Returns:
            Tupla (válido, mensagem, número de contatos válidos)
        """
        try:
            # Valida arquivo
            valid, message = self.processor.validate_file_path(spreadsheet_path)
            if not valid:
                return False, message, 0
            
            # Carrega e valida dados
            df = self.processor.load_spreadsheet(spreadsheet_path)
            if not self.processor.validate_dataframe(df):
                return False, "Planilha não contém colunas obrigatórias", 0
            
            # Processa e conta válidos
            processed_df = self.processor.process_dataframe(df)
            valid_count = len(processed_df)
            
            if valid_count == 0:
                return False, "Nenhum contato válido encontrado", 0
            
            return True, f"{valid_count} contatos válidos encontrados", valid_count
            
        except Exception as e:
            return False, f"Erro na validação: {e}", 0