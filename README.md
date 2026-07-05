# NEXUS V2.0

> Self-contained AI agent with Qwen2.5. Скопировал → Запустил → Работает.

## Что это

Автономный AI-агент со встроенной моделью Qwen2.5 3B:
- **Floating Widget** — плавающее окно для быстрых задач
- **Terminal HUD** — терминал с выбором тулов
- **System Tray** — фоновый режим
- **24/7** — мониторинг файлов, системы, уведомления
- **Skills** — brainstorm, plan, TDD, review, debug

Без Ollama, без интернета, без облака.

## Отличия от V1

| V1 (Gemma 2B) | V2 (Qwen2.5 3B) |
|---------------|-----------------|
| Не понимает тулы | Вызывает тулы автоматически |
| Regex router | Function calling |
| Маленькая модель | Качественнее |

## Запуск

### GUI
```bat
start.bat
```

### CLI
```bat
python -m nexus.main --cli
```

## Модель

Встроенная: **Qwen2.5-3B-Instruct** (Q4_K_M, ~2GB)
- Multilingual: RU, EN, ZH
- Supports function calling
- RAM: ~3GB при работе

## Что умеет

| Команда | Результат |
|---------|-----------|
| "Покажи информацию о системе" | CPU, RAM, Disk |
| "Покажи файлы в папке" | Список файлов |
| "Создай папку TestFolder" | Создаёт директорию |
| "Выполни команду echo Hello" | Выполняет bash команду |
| "Открой сайт google.com" | Открывает браузер |

## Структура

```
NEXUS-V2/
├── nexus/
│   ├── core/          # Agent, LLM (Qwen2.5), Memory, Config
│   ├── tools/         # File, Bash, System, Browser, SmartHome
│   ├── skills/        # brainstorm, plan, TDD, review, debug
│   ├── ui/            # Widget, HUD, Tray, Settings, Hotkey
│   └── daemon/        # i18n, FileWatcher, SystemMonitor
├── models/            # Qwen2.5 3B GGUF
├── tests/
├── install.bat
└── start.bat
```
