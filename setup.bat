@echo off
echo [CONFIG] Configurando WhatsApp Automation Bot...
echo.

REM Verifica se Python está instalado
where python >nul 2>nul
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo Baixe e instale Python 3.8+ em: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python encontrado

REM Cria ambiente virtual (opcional)
echo.
echo Criando ambiente virtual...
python -m venv venv
if errorlevel 1 (
    echo ⚠️  Não foi possível criar ambiente virtual
    echo Continuando sem ambiente virtual...
) else (
    echo ✅ Ambiente virtual criado
    echo Ative com: venv\Scripts\activate
)

echo.
echo Instalando dependências...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Erro ao instalar dependências!
    pause
    exit /b 1
)

echo ✅ Dependências instaladas

echo.
echo Criando arquivos de exemplo...

REM Cria planilha de exemplo
python data/input/criar_excel.py
if errorlevel 1 (
    echo ⚠️  Não foi possível criar planilha de exemplo
)

echo.
echo Testando instalação...
python test_install.py
if errorlevel 1 (
    echo ⚠️  Alguns testes falharam
) else (
    echo ✅ Testes passaram
)

echo.
echo 🎉 Configuração concluída!
echo.
echo Próximos passos:
echo 1. Ative o ambiente virtual (se criado): venv\Scripts\activate
echo 2. Execute o bot: python run.py
echo 3. Escaneie o QR Code quando o WhatsApp Web abrir
echo.
echo Para mais informações, consulte USO_RAPIDO.md
pause