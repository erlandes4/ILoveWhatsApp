# Uso Rápido - WhatsApp Automation Bot

## 🚀 Primeiros Passos

1. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

2. **Crie uma planilha de exemplo:**
```bash
python data/input/criar_excel.py
```

3. **Execute o bot:**
```bash
python run.py
```

## 📊 Estrutura de Pastas

```
whatsapp-automation/
├── data/
│   ├── input/          # Planilhas de entrada (.xlsx, .csv)
│   ├── output/         # Relatórios gerados
│   └── templates/      # Templates de mensagem
├── src/
│   ├── core/          # Módulos principais do bot
│   ├── services/      # Serviços auxiliares
│   ├── utils/         # Utilitários
│   └── config/       # Configurações YAML
├── logs/              # Logs de execução
├── main.py           # Ponto de entrada principal
├── run.py            # Script simplificado
└── requirements.txt  # Dependências Python
```

## 🔧 Comandos Disponíveis

### Execução básica
```bash
python run.py
```

### Com opções personalizadas
```bash
python run.py --input data/input/sua_planilha.xlsx --template data/templates/sua_mensagem.txt --delay 5 --headless
```

### Usando configuração personalizada
```bash
python run.py --config minha_config.yaml
```

### Execução direta
```bash
python main.py
```

## 📋 Formato da Planilha

Crie uma planilha Excel com as seguintes colunas mínimas:
- `numero`: Número de telefone (ex: 5511999999999)
- `nome`: Nome do contato (para personalização)

Colunas adicionais podem ser usadas como variáveis na mensagem.

## 📝 Template de Mensagem

Crie arquivos `.txt` em `data/templates/` usando variáveis entre `{{ }}`:
```
Olá {{nome}}!

Seu número é {{numero}} e a data é {{data}}.
```

Variáveis disponíveis:
- `{{nome}}`: Nome do contato
- `{{numero}}`: Número de telefone
- `{{data}}`: Data atual
- Qualquer coluna da planilha: `{{nome_da_coluna}}`

## ⚙️ Configuração Avançada

Edite `src/config/config.yaml` para:
- Ajustar tempos de espera
- Configurar validação de números
- Definir formato de relatórios
- Habilitar/desabilitar recursos

## 🐛 Solução de Problemas

### QR Code não aparece
- Verifique conexão com internet
- Certifique-se de que o WhatsApp Web está acessível
- Tente desativar o modo headless

### Contatos não encontrados
- Verifique formato dos números (ex: 5511999999999)
- Confira se o contato existe no WhatsApp
- Aguarde o carregamento completo após login

### Erros de envio
- Aumente o delay entre mensagens
- Verifique conexão estável
- Confira permissões do navegador

## 📈 Monitoramento

- Logs detalhados em `logs/whatsapp_bot.log`
- Relatórios em `data/output/`
- Logs de erro em `logs/errors.log`

## 🔄 Modificações

Para modificar o bot:

1. **Novas funcionalidades:** Adicione em `src/core/`
2. **Processamento de dados:** Modifique `src/utils/spreadsheet_processor.py`
3. **Configurações:** Ajuste `src/config/config.yaml`
4. **Templates:** Crie novos em `data/templates/`

## 🤝 Contribuindo

1. Fork o repositório
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request