#!/usr/bin/env python3
"""
Script de debug para diagnóstico do login no WhatsApp Web.
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from pathlib import Path

print("🔍 DEBUG - WhatsApp Web Login")
print("=" * 50)

# Configurações do Chrome
chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--start-maximized")
chrome_options.add_experimental_option(
    "prefs", {
        "profile.default_content_setting_values.notifications": 2
    }
)

try:
    print("1. Iniciando ChromeDriver...")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    print("   ✅ ChromeDriver iniciado")
    
    print("\n2. Acessando WhatsApp Web...")
    driver.get("https://web.whatsapp.com")
    print("   ✅ WhatsApp Web carregado")
    
    print("\n3. Aguardando 5 segundos para carregamento...")
    time.sleep(5)
    
    print("\n4. Verificando elementos na página:")
    print("   " + "-" * 40)
    
    # Lista de seletores para verificar
    selectors_to_check = [
        "canvas[aria-label='Scan me!']",
        "canvas[aria-label='Escaneie-me!']",
        "div[data-ref]",
        "div[data-testid='qrcode']",
        "canvas",
        "div[data-testid='chat-list']",
        "div[role='grid']",
        "div[aria-label='Conversas']",
        "div[title='Conversations']",
        "body",
        "html",
    ]
    
    for selector in selectors_to_check:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            count = len(elements)
            displayed = 0
            for element in elements:
                if element.is_displayed():
                    displayed += 1
            
            if count > 0:
                print(f"   ✅ {selector}: {count} elemento(s), {displayed} visível(is)")
                
                # Mostra atributos do primeiro elemento
                if count > 0:
                    element = elements[0]
                    try:
                        tag = element.tag_name
                        text = element.text[:50] + "..." if len(element.text) > 50 else element.text
                        print(f"      Tag: {tag}, Texto: '{text}'")
                        
                        # Pega alguns atributos
                        attrs = element.get_attribute("outerHTML")[:100]
                        print(f"      HTML: {attrs}...")
                    except:
                        pass
            else:
                print(f"   ❌ {selector}: 0 elementos")
                
        except Exception as e:
            print(f"   ⚠️  {selector}: Erro - {str(e)[:50]}")
    
    print("\n5. Verificando URL e título:")
    print(f"   URL atual: {driver.current_url}")
    print(f"   Título: {driver.title}")
    
    print("\n6. Tirando screenshot...")
    screenshot_path = "debug_screenshot.png"
    driver.save_screenshot(screenshot_path)
    print(f"   ✅ Screenshot salvo: {screenshot_path}")
    
    print("\n7. Verificando se há QR Code visível:")
    qr_found = False
    for selector in ["canvas", "div[data-ref]", "div[data-testid='qrcode']"]:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            for element in elements:
                if element.is_displayed():
                    location = element.location
                    size = element.size
                    print(f"   📍 Elemento visível: {selector}")
                    print(f"      Posição: {location}, Tamanho: {size}")
                    qr_found = True
        except:
            pass
    
    if qr_found:
        print("   ✅ QR Code/Screenshot visível detectado")
    else:
        print("   ❌ Nenhum QR Code visível encontrado")
    
    print("\n8. Instruções:")
    print("   - Mantenha esta janela aberta")
    print("   - Verifique se o QR Code aparece na tela")
    print("   - Se não aparecer, pode ser bloqueio da rede/corporativo")
    print("   - Tente acessar https://web.whatsapp.com manualmente no Chrome")
    
    print("\n9. Aguardando 30 segundos para você verificar a tela...")
    print("   Pressione Ctrl+C para encerrar mais cedo")
    
    try:
        for i in range(30, 0, -1):
            print(f"   Tempo restante: {i}s", end="\r")
            time.sleep(1)
        print("\n")
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo usuário")
    
    print("\n🔧 SOLUÇÕES POSSÍVEIS:")
    print("1. WhatsApp Web bloqueado: Tente rede doméstica/VPN")
    print("2. Chrome desatualizado: Atualize o Chrome")
    print("3. Cookies/bloqueio: Limpe cache do navegador")
    print("4. Problema temporal: Tente novamente mais tarde")
    
    print("\n💡 DICA: Execute manualmente no Chrome:")
    print("   1. Abra Chrome manualmente")
    print("   2. Acesse: https://web.whatsapp.com")
    print("   3. Verifique se carrega normalmente")
    
    input("\nPressione Enter para fechar o navegador...")
    
    driver.quit()
    print("✅ Navegador fechado")
    
except Exception as e:
    print(f"\n❌ ERRO: {e}")
    import traceback
    traceback.print_exc()
    
    print("\n🔧 Tente instalar o ChromeDriver manualmente:")
    print("   pip install webdriver-manager --upgrade")
    print("   Ou instale o Chrome mais recente")

print("\n" + "=" * 50)
print("🔍 DEBUG concluído")