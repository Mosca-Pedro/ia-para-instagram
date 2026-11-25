# Pioneiro Invest — Agente de Conteúdo Dark

Automação em Python com controle *Human-in-the-Loop* para preparar vídeos verticais (9:16), gerar estratégia de conteúdo com IA e enviar o pacote completo por e-mail para aprovação manual antes da publicação.

## Estrutura do Projeto

```text
pioneiro-bot/
├── src/
│   ├── __init__.py
│   ├── config.py          # Carregamento e validação das variáveis de ambiente
│   ├── video_editor.py    # Corte e redimensionamento para formato vertical 9:16
│   ├── ai_analyzer.py     # Geração de avaliação, gancho, legenda e hashtags
│   └── email_notifier.py  # Envio do relatório por e-mail via SSL/SMTP
├── inputs/                # Vídeos brutos de entrada
├── outputs/               # Vídeos editados prontos para revisão
├── .env                   # Chaves e credenciais (não versionar)
├── .gitignore
├── requirements.txt
└── main.py                # Orquestrador principal