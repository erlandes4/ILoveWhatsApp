"""
Módulo principal do bot de automação WhatsApp.
"""

import time
import traceback
from pathlib import Path
from typing import Optional, Dict, Any, List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementNotInteractableException
)
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from src.utils.config_loader import Config
from src.utils.spreadsheet_processor import SpreadsheetProcessor
from src.utils.logger import get_logger


class WhatsAppBot:
    """Bot principal para automação do WhatsApp Web."""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = get_logger(__name__)
        self.driver: Optional[webdriver.Chrome] = None
        self.spreadsheet_processor = SpreadsheetProcessor(config)
        
    def setup_driver(self) -> bool:
        """Configura o driver do Chrome."""
        try:
            self.logger.info("Configurando driver do Chrome...")
            
            chrome_options = Options()
            
            # Configurações do navegador
            if self.config.browser.headless:
                chrome_options.add_argument("--headless")
                self.logger.info("Modo headless ativado")
            
            chrome_options.add_argument(f"user-agent={self.config.browser.user_agent}")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--start-maximized")
            
            # Desativa notificações
            chrome_options.add_experimental_option(
                "prefs", {
                    "profile.default_content_setting_values.notifications": 2,
                    "download.default_directory": str(Path(self.config.browser.download_path).absolute())
                }
            )
            
            # Configura o WebDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            self.logger.info("Driver configurado com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao configurar driver: {e}")
            self.logger.error(traceback.format_exc())
            return False
    
    def login_to_whatsapp(self) -> bool:
        """Abre o WhatsApp Web e aguarda login manual."""
        try:
            self.logger.info("Acessando WhatsApp Web...")
            self.driver.get(self.config.whatsapp.url)
            
            # Aguarda carregamento inicial
            time.sleep(5)
            
            # Lista de seletores para QR Code (suporte a diferentes idiomas/versões)
            qr_selectors = [
                "canvas[aria-label='Scan me!']",
                "canvas[aria-label='Escaneie-me!']",  # Português
                "canvas[aria-label='Escanéame!']",    # Espanhol
                "div[data-ref]",
                "div[data-testid='qrcode']",
                "canvas",
            ]
            
            self.logger.info("Procurando QR Code...")
            qr_found = False
            qr_element = None
            
            # Tenta encontrar QR Code com diferentes seletores
            for selector in qr_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        qr_element = elements[0]
                        if qr_element.is_displayed():
                            self.logger.info(f"QR Code encontrado com seletor: {selector}")
                            qr_found = True
                            break
                except:
                    continue
            
            if qr_found:
                self.logger.info("QR Code detectado! Escaneie com seu celular.")
                print("\n" + "="*50)
                print("⚠️  QR CODE DETECTADO!")
                print("1. Abra o WhatsApp no celular")
                print("2. Toque em Menu → Aparelhos conectados")
                print("3. Escaneie o QR Code na tela")
                print("4. Aguarde a confirmação")
                print("="*50 + "\n")
                
                # Aguarda login - monitora quando QR Code desaparece
                self.logger.info(f"Aguardando login por {self.config.whatsapp.timeout_login} segundos...")
                
                # Monitora desaparecimento do QR Code e aparecimento da lista de conversas
                start_time = time.time()
                logged_in = False
                
                while time.time() - start_time < self.config.whatsapp.timeout_login:
                    try:
                        # Verifica se QR Code ainda está visível
                        qr_visible = False
                        for selector in qr_selectors:
                            try:
                                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                for element in elements:
                                    if element.is_displayed():
                                        qr_visible = True
                                        break
                                if qr_visible:
                                    break
                            except:
                                continue
                        
                        # Se QR Code não está mais visível, verifica se está logado
                        if not qr_visible:
                            self.logger.info("QR Code desapareceu, verificando login...")
                            
                            # Seletores para verificar se está logado
                            logged_in_selectors = [
                                "div[data-testid='chat-list']",  # Lista de conversas
                                "div[role='grid']",              # Grade de conversas
                                "div[aria-label='Conversas']",   # Título em português
                                "div[title='Conversations']",    # Título em inglês
                                "div[class*='chat']",            # Classes com 'chat'
                            ]
                            
                            for selector in logged_in_selectors:
                                try:
                                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                                    if elements and elements[0].is_displayed():
                                        self.logger.info(f"Login detectado com seletor: {selector}")
                                        logged_in = True
                                        break
                                except:
                                    continue
                            
                            if logged_in:
                                break
                        
                        # Progresso
                        elapsed = int(time.time() - start_time)
                        if elapsed % 10 == 0:
                            self.logger.info(f"Aguardando... {elapsed}/{self.config.whatsapp.timeout_login}s")
                        
                        time.sleep(2)  # Verifica a cada 2 segundos
                        
                    except Exception as e:
                        self.logger.debug(f"Erro na verificação: {e}")
                        time.sleep(2)
                
                if logged_in:
                    self.logger.info("Login realizado com sucesso!")
                    time.sleep(3)  # Aguarda estabilização
                    return True
                else:
                    self.logger.error(f"Timeout após {self.config.whatsapp.timeout_login} segundos")
                    return False
            else:
                # Tenta verificar se já está logado
                self.logger.info("QR Code não encontrado. Verificando se já está logado...")
                
                logged_in_selectors = [
                    "div[data-testid='chat-list']",
                    "div[role='grid']",
                    "div[aria-label='Conversas']",
                    "div[title='Conversations']",
                ]
                
                for selector in logged_in_selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if elements and elements[0].is_displayed():
                            self.logger.info(f"Já está logado! Detectado com: {selector}")
                            time.sleep(3)
                            return True
                    except:
                        continue
                
                self.logger.error("Não está logado e QR Code não encontrado")
                # Tira screenshot para debug
                try:
                    screenshot_path = "logs/login_error.png"
                    self.driver.save_screenshot(screenshot_path)
                    self.logger.info(f"Screenshot salva em: {screenshot_path}")
                except:
                    pass
                
                return False
                
        except TimeoutException:
            self.logger.error("Timeout ao aguardar login.")
            return False
        except Exception as e:
            self.logger.error(f"Erro durante login: {e}")
            self.logger.error(traceback.format_exc())
            return False
    
    def search_and_open_chat(self, phone_number: str) -> bool:
        """Pesquisa e abre um chat pelo número de telefone usando a API de link direto."""
        try:
            # Garante que a string contenha apenas números
            numero_limpo = "".join(filter(str.isdigit, str(phone_number)))
            
            self.logger.debug(f"Acessando link direto para: {numero_limpo}")
            
            # Navega diretamente para a URL de envio do WhatsApp
            url = f"https://web.whatsapp.com/send?phone={numero_limpo}"
            self.driver.get(url)
            
            # Pega o timeout_element configurado no seu YAML
            timeout = self.config.whatsapp.timeout_element
            
            # Usa o MESMO seletor que sua função send_message usa
            compose_box_selector = "div[data-testid='conversation-compose-box-input']"
            
            # Usa um XPath muito mais robusto para a caixa de texto
            compose_box_xpath = '//*[@id="main"]//div[@contenteditable="true"]'
            
            try:
                # Aguarda até a caixa de mensagem do chat aparecer na tela
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.XPATH, compose_box_xpath))
                )
                self.logger.debug(f"Chat aberto com sucesso para: {numero_limpo}")
                time.sleep(1)  # Pequena pausa
                return True
                
            except TimeoutException:
                # Se o tempo estourou e a caixa de texto não apareceu, vamos verificar se deu erro de número inválido
                self.logger.debug("Caixa de texto não encontrada. Verificando popup de número inválido...")
                
                try:
                    # Procura pelo botão "OK" do popup que avisa quando o número não tem WhatsApp
                    botao_ok_xpath = '//button//div[contains(text(), "OK")]'
                    botoes_ok = self.driver.find_elements(By.XPATH, botao_ok_xpath)
                    
                    if botoes_ok:
                        self.logger.warning(f"O WhatsApp informou que o número é inválido: {numero_limpo}")
                        botoes_ok[0].click()  # Clica em OK para fechar o popup e não travar o bot
                        time.sleep(1)
                        return False
                except Exception as inner_e:
                    self.logger.debug(f"Erro ao tentar fechar popup: {inner_e}")
                
                self.logger.warning(f"Contato não encontrado ou página não carregou: {numero_limpo}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erro inesperado ao abrir chat via link direto: {e}")
            return False
            
        except NoSuchElementException:
            self.logger.warning(f"Contato não encontrado: {phone_number}")
            return False
        except Exception as e:
            self.logger.error(f"Erro ao abrir chat: {e}")
            return False
    
    def send_message(self, message: str) -> bool:
        """Envia uma mensagem no chat atual."""
        try:
           # Localiza a caixa de texto usando XPath robusto
            message_box = self.driver.find_element(
                By.XPATH, 
                '//*[@id="main"]//div[@contenteditable="true"]'
            )
            
            # Digita a mensagem
            message_box.click()
            message_box.clear()
            message_box.send_keys(message)
            time.sleep(0.5)
            
            # Pressiona Enter para enviar
            message_box.send_keys(Keys.ENTER)
            
            self.logger.debug("Mensagem enviada")
            time.sleep(1)  # Aguarda envio
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao enviar mensagem: {e}")
            return False
    
    def send_to_contact(self, contact: Dict[str, Any]) -> Dict[str, Any]:
        """Envia mensagem para um contato específico."""
        phone_number = contact['telefone']
        message = contact['mensagem']
        
        self.logger.info(f"Enviando para: {phone_number}")
        
        max_retries = self.config.delivery.max_retries
        retry_delay = self.config.delivery.retry_delay
        
        for attempt in range(1, max_retries + 1):
            try:
                self.logger.debug(f"Tentativa {attempt}/{max_retries}")
                
                # Abre o chat
                if not self.search_and_open_chat(phone_number):
                    contact['status'] = 'ERRO'
                    contact['erro'] = 'Contato não encontrado'
                    contact['tentativas'] = attempt
                    self.logger.warning(f"Contato não encontrado após {attempt} tentativas")
                    time.sleep(retry_delay)
                    continue
                
                # Envia a mensagem
                if not self.send_message(message):
                    contact['status'] = 'ERRO'
                    contact['erro'] = 'Falha ao enviar mensagem'
                    contact['tentativas'] = attempt
                    self.logger.warning(f"Falha ao enviar mensagem após {attempt} tentativas")
                    time.sleep(retry_delay)
                    continue
                
                # Sucesso
                contact['status'] = 'ENVIADO'
                contact['tentativas'] = attempt
                contact['erro'] = ''
                self.logger.info(f"Mensagem enviada com sucesso para {phone_number}")
                
                # Delay entre mensagens
                time.sleep(self.config.delivery.delay_between_messages)
                return contact
                
            except Exception as e:
                self.logger.error(f"Erro na tentativa {attempt}: {e}")
                contact['tentativas'] = attempt
                contact['erro'] = str(e)
                time.sleep(retry_delay)
        
        # Se todas as tentativas falharem
        contact['status'] = 'FALHA'
        self.logger.error(f"Falha após {max_retries} tentativas para {phone_number}")
        return contact
    
    def process_contacts(self, contacts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Processa e envia mensagens para uma lista de contatos."""
        results = []
        total = len(contacts)
        
        self.logger.info(f"Processando {total} contatos...")
        
        for i, contact in enumerate(contacts, 1):
            self.logger.info(f"[{i}/{total}] Processando contato...")
            
            # Verifica se o contato já foi processado
            if contact.get('status') == 'ENVIADO':
                self.logger.info("Contato já enviado, pulando...")
                results.append(contact)
                continue
            
            # Envia mensagem
            result = self.send_to_contact(contact)
            results.append(result)
            
            # Progresso
            progress = (i / total) * 100
            self.logger.info(f"Progresso: {progress:.1f}% ({i}/{total})")
        
        return results
    
    def cleanup(self):
        """Limpeza e finalização do bot."""
        try:
            if self.driver:
                self.logger.info("Fechando navegador...")
                self.driver.quit()
                self.driver = None
                self.logger.info("Navegador fechado")
        except Exception as e:
            self.logger.error(f"Erro durante cleanup: {e}")
    
    def run(self, spreadsheet_path: Optional[str] = None) -> bool:
        """
        Executa o fluxo completo do bot.
        
        Args:
            spreadsheet_path: Caminho para a planilha (usa padrão se None)
            
        Returns:
            True se sucesso, False caso contrário
        """
        try:
            # Setup do driver
            if not self.setup_driver():
                return False
            
            # Login no WhatsApp
            if not self.login_to_whatsapp():
                self.cleanup()
                return False
            
            # Processa planilha
            if spreadsheet_path:
                filepath = spreadsheet_path
            else:
                # Tenta encontrar planilha padrão
                default_files = list(Path("./data/input").glob("*.xlsx"))
                if default_files:
                    filepath = str(default_files[0])
                else:
                    self.logger.error("Nenhuma planilha encontrada em ./data/input/")
                    self.cleanup()
                    return False
            
            # Carrega e processa dados
            try:
                df = self.spreadsheet_processor.load_spreadsheet(filepath)
                if not self.spreadsheet_processor.validate_dataframe(df):
                    self.logger.error("Planilha inválida")
                    self.cleanup()
                    return False
                
                processed_df = self.spreadsheet_processor.process_dataframe(df)
                contacts = self.spreadsheet_processor.get_contacts_for_sending(processed_df)
                
                if not contacts:
                    self.logger.error("Nenhum contato válido encontrado")
                    self.cleanup()
                    return False
                
            except Exception as e:
                self.logger.error(f"Erro ao processar planilha: {e}")
                self.cleanup()
                return False
            
            # Envia mensagens
            self.logger.info(f"Iniciando envio para {len(contacts)} contatos...")
            results = self.process_contacts(contacts)
            
            # Atualiza DataFrame com resultados
            for result in results:
                idx = processed_df.index[processed_df['telefone_limpo'] == result['telefone']].tolist()
                if idx:
                    processed_df.at[idx[0], 'status'] = result['status']
                    processed_df.at[idx[0], 'tentativas'] = result['tentativas']
                    processed_df.at[idx[0], 'erro'] = result['erro']
            
            # Gera relatório
            if self.config.report.generate_report:
                report_path = self.spreadsheet_processor.save_report(processed_df)
                self.logger.info(f"Relatório gerado: {report_path}")
            
            # Estatísticas
            sent_count = len([r for r in results if r['status'] == 'ENVIADO'])
            failed_count = len([r for r in results if r['status'] in ['ERRO', 'FALHA']])
            
            self.logger.info(f"\n📊 RESUMO:")
            self.logger.info(f"✅ Enviados: {sent_count}")
            self.logger.info(f"❌ Falhas: {failed_count}")
            self.logger.info(f"📈 Sucesso: {sent_count/len(results)*100:.1f}%")
            
            # Cleanup
            self.cleanup()
            
            return sent_count > 0  # Considera sucesso se pelo menos uma mensagem foi enviada
            
        except KeyboardInterrupt:
            self.logger.warning("Processo interrompido pelo usuário")
            self.cleanup()
            return False
        except Exception as e:
            self.logger.error(f"Erro não esperado: {e}")
            self.logger.error(traceback.format_exc())
            self.cleanup()
            return False


if __name__ == "__main__":
    """Execução direta para testes."""
    from src.utils.config_loader import ConfigLoader
    from src.utils.logger import setup_logger
    
    logger = setup_logger()
    config = ConfigLoader().load()
    
    bot = WhatsAppBot(config)
    success = bot.run()
    
    if success:
        logger.info("Teste concluído com sucesso!")
    else:
        logger.error("Teste falhou!")