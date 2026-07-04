# NEXUS

> Self-contained AI agent. Скопировал → Запустил → Работает.

## Что это

Автономный AI-агент со встроенной моделью Gemma 2B:
- **Floating Widget** — плавающее окно для быстрых задач
- **Terminal HUD** — терминал для сложных задач
- **System Tray** — фоновый режим
- **24/7** — мониторинг файлов, системы, уведомления

Без Ollama, без интернета, без облака.

## Запуск

### GUI (по умолчанию)
```bat
start.bat
```

### CLI
```bat
python -m nexus.main --cli
```

## Модель

Встроенная: **Gemma 2-2B IT** (Q4_K_M, ~1.6GB)
- От Google, на базе Gemini
- Мультиязычный: RU, EN, ZH
- RAM: ~2GB при работе

## Команды

- `help` — справка
- `status` — информация о системе
- `history` — история разговора
- `clear` — очистить экран
- `quit` — выход

## Структура

```
NEXUS/
├── nexus/
│   ├── core/          # Agent, LLM, Memory, Config
│   ├── tools/         # File, Bash, System tools
│   ├── skills/        # TDD, Plan, Review skills
│   ├── ui/            # Widget, HUD, Tray, Theme
│   └── daemon/        # i18n, monitoring
├── models/            # Gemma 2B GGUF
├── install.bat        # Установка
└── start.bat          # Запуск
```
