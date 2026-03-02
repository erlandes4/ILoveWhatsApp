#!/usr/bin/env python3
"""
WhatsApp Automation Bot - Ponto de entrada principal
"""

import sys
import os
from pathlib import Path
from typing import Optional

# Adiciona o diretório src ao path
sys.path.append(str(Path(__file__).parent / "src"))

def main() -> None:
    """Função principal do bot de automação."""
    try:
        print("🚀 WhatsApp Automation Bot")
        print("=" * 40)
        
        # Importação dentro da função para evitar circular imports
        from core.bot import WhatsAppBot
        from utils.config_loader import ConfigLoader
        from utils.logger import setup_logger
        
        # Configura o logger
        logger = setup_logger()
        logger.info("Iniciando WhatsApp Automation Bot")
        
        # Carrega configurações
        config = ConfigLoader().load()
        
        # Inicializa o bot
        bot = WhatsAppBot(config)
        
        # Executa a automação
        success = bot.run()
        
        if success:
            logger.info("Automação concluída com sucesso!")
            print("✅ Automação concluída com sucesso!")
        else:
            logger.error("Automação falhou!")
            print("❌ Automação falhou! Verifique os logs para mais detalhes.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Operação interrompida pelo usuário.")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Erro não esperado: {e}")
        print("Verifique os logs para mais detalhes.")
        sys.exit(1)

if __name__ == "__main__":
    main()