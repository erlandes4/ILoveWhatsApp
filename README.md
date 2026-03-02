# WhatsApp Automation Bot

Um bot automatizado para envio de mensagens no WhatsApp a partir de planilhas Excel.

## 🚀 Funcionalidades

- 📊 Leitura de dados de planilhas Excel (XLSX, CSV)
- 💬 Envio de mensagens automatizadas no WhatsApp Web
- 🔄 Suporte a templates de mensagem com variáveis dinâmicas
- 📁 Processamento em lote com logs detalhados
- ⚙️ Configuração flexível via arquivos YAML/JSON
- 🎯 Validação de dados e tratamento de erros

## 📁 Estrutura do Projeto

```
whatsapp-automation/
├── src/
│   ├── core/          # Módulos principais
│   ├── services/      # Serviços de automação
│   ├── utils/         # Utilitários
│   └── config/       # Configurações
├── data/             # Planilhas de entrada
├── logs/             # Logs de execução
├── outputs/          # Resultados e relatórios
├── tests/            # Testes unitários
├── requirements.txt  # Dependências
└── main.py          # Ponto de entrada
```

## ⚙️ Instalação

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/whatsapp-automation.git

# Entre no diretório
cd whatsapp-automation

# Crie um ambiente virtual (opcional)
python -m venv venv
# No Windows:
venv\Scripts\activate
# No Linux/Mac:
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

## 📋 Uso Básico

1. Prepare sua planilha Excel com as colunas necessárias
2. Configure o arquivo `config/config.yaml`
3. Execute o bot:

```bash
python main.py --input data/contatos.xlsx --template mensagem.txt
```

## 🔧 Configuração

Veja `config/config.yaml` para opções personalizáveis:
- Tempo de espera entre envios
- Template de mensagem
- Configurações do navegador
- Mapeamento de colunas da planilha

## 📊 Formato da Planilha

A planilha deve conter pelo menos:
- `numero`: Número de telefone (formato: 5511999999999)
- `nome`: Nome do contato (opcional, para personalização)

Exemplo:
| numero        | nome      | empresa      | vencimento |
|---------------|-----------|--------------|------------|
| 5511999999999 | João      | Tech Corp    | 2024-12-31 |
| 5511888888888 | Maria     | Innovate SA  | 2024-11-30 |

## 🛠️ Tecnologias

- Python 3.8+
- Selenium WebDriver
- Pandas (manipulação de dados)
- OpenPyXL (Excel)
- PyYAML (configurações)
- Loguru (logs)

## 🤝 Contribuição

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues e pull requests.

## 📄 Licença

MIT License - veja o arquivo LICENSE para detalhes.