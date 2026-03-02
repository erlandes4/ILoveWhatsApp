#!/usr/bin/env python3
"""
Script para testar a instalação do projeto.
"""

import sys
from pathlib import Path

# Adiciona src ao path
sys.path.append(str(Path(__file__).parent / "src"))

print("[TESTE] Testando instalação do WhatsApp Automation Bot...")
print("=" * 50)

try:
    # Testa importações básicas
    print("1. Testando importações...")
    from src.utils.config_loader import ConfigLoader
    from src.utils.logger import setup_logger
    print("   [OK] Importações básicas OK")
    
    print("\n2. Testando configurações...")
    config = ConfigLoader().load()
    print(f"   [OK] Configurações carregadas: {type(config)}")
    print(f"   - WhatsApp URL: {config.whatsapp.url}")
    print(f"   - Nível de log: {config.logging.level}")
    
    print("\n3. Testando logger...")
    logger = setup_logger()
    logger.info("Teste de logger realizado com sucesso")
    print("   [OK] Logger configurado e funcionando")
    
    print("\n4. Verificando arquivos...")
    required_files = [
        "requirements.txt",
        "src/config/config.yaml",
        "data/input/contatos.xlsx",
        "run.py"
    ]
    
    missing_files = []
    for file in required_files:
        path = Path(file)
        if not path.exists():
            missing_files.append(file)
        else:
            print(f"   [OK] {file} existe")
    
    if missing_files:
        print(f"\n[AVISO] Arquivos faltando: {missing_files}")
        if "data/input/contatos.xlsx" in missing_files:
            print("   Execute: python data/input/criar_excel.py")
    else:
        print("   [OK] Todos os arquivos necessários existem")
    
    print("\n5. Testando dependências...")
    try:
        import selenium
        import pandas
        import openpyxl
        import yaml
        import loguru
        import tqdm
        from webdriver_manager.chrome import ChromeDriverManager
        
        print(f"   [OK] Selenium: {selenium.__version__}")
        print(f"   [OK] Pandas: {pandas.__version__}")
        print(f"   [OK] OpenPyXL: {openpyxl.__version__}")
        print(f"   [OK] PyYAML: {yaml.__version__}")
        print(f"   [OK] Loguru: {loguru.__version__}")
        print(f"   [OK] TQDM: {tqdm.__version__}")
        print("   [OK] WebDriver Manager: OK")
        
    except ImportError as e:
        print(f"   [ERRO] Falta dependência: {e}")
        print("   Execute: pip install -r requirements.txt")
    
    print("\n" + "=" * 50)
    print("[SUCESSO] Teste de instalação concluído com sucesso!")
    print("\nPróximos passos:")
    print("1. Escaneie o QR Code quando o bot iniciar")
    print("2. Mantenha o WhatsApp Web aberto no celular")
    print("3. Use: python run.py para iniciar a automação")
    
except Exception as e:
    print(f"\n[ERRO] Erro durante o teste: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)