#!/usr/bin/env python3
"""
Script de execução simplificado do WhatsApp Automation Bot.
"""

import argparse
import sys
from pathlib import Path

# Adiciona src ao path
sys.path.append(str(Path(__file__).parent / "src"))


def main():
    parser = argparse.ArgumentParser(description='WhatsApp Automation Bot')
    parser.add_argument('--input', '-i', help='Caminho para planilha Excel', default='data/input/contatos.xlsx')
    parser.add_argument('--template', '-t', help='Caminho para template de mensagem')
    parser.add_argument('--headless', action='store_true', help='Executar em modo headless (sem interface)')
    parser.add_argument('--delay', type=float, default=3.0, help='Delay entre mensagens em segundos')
    parser.add_argument('--config', '-c', help='Caminho para arquivo de configuração YAML')
    
    args = parser.parse_args()
    
    print("🚀 WhatsApp Automation Bot")
    print("=" * 40)
    
    # Verifica se a planilha existe
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"❌ Planilha não encontrada: {input_path}")
        print("\nCrie uma planilha de exemplo executando:")
        print("python data/input/criar_excel.py")
        return
    
    # Carrega configurações personalizadas se fornecidas
    from src.utils.config_loader import ConfigLoader
    from src.utils.logger import setup_logger
    from src.core.bot import WhatsAppBot
    
    # Configura logger
    logger = setup_logger(args.config)
    
    # Carrega configurações
    config = ConfigLoader(args.config).load()
    
    # Sobrescreve configurações via linha de comando
    if args.headless:
        config.browser.headless = True
    if args.delay:
        config.delivery.delay_between_messages = args.delay
    if args.template:
        template_path = Path(args.template)
        if template_path.exists():
            with open(template_path, 'r', encoding='utf-8') as f:
                config.message.default_template = f.read()
        else:
            logger.warning(f"Template não encontrado: {template_path}")
    
    # Informações da execução
    logger.info(f"Planilha: {input_path}")
    logger.info(f"Modo headless: {config.browser.headless}")
    logger.info(f"Delay entre mensagens: {config.delivery.delay_between_messages}s")
    
    # Executa o bot
    bot = WhatsAppBot(config)
    success = bot.run(str(input_path))
    
    if success:
        print("\n✅ Automação concluída com sucesso!")
    else:
        print("\n❌ Automação falhou! Verifique os logs para detalhes.")
        sys.exit(1)


if __name__ == "__main__":
    main()