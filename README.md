# NEXUS

> Self-contained AI agent. Скопировал → Запустил → Работает.

## Что это

Автономный AI-агент со встроенной моделью Gemma 2B:
- **Floating Widget** — плавающее окно для быстрых задач
- **Terminal HUD** — терминал для сложных задач
- **System Tray** — фоновый режим
- **24/7** — мониторинг файлов, системы, уведомления
- **Skills** — brainstorm, plan, TDD, review, debug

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

### Установка
```bat
install.bat
```

## Модель

Встроенная: **Gemma 2-2B IT** (Q4_K_M, ~1.6GB)
- От Google, на базе Gemini
- Мультиязычный: RU, EN, ZH
- RAM: ~2GB при работе

## Команды в терминале

- `help` — справка
- `status` — информация о системе
- `history` — история разговора
- `clear` — очистить экран
- `quit` — выход

## Навыки (Skills)

| Навык | Описание |
|-------|----------|
| **brainstorm** | Уточнение задачи, альтернативы, спецификация |
| **plan** | Разбиение на шаги (create/fix/refactor) |
| **tdd** | RED→GREEN→REFACTOR цикл |
| **review** | Проверка кода на безопасность и баги |
| **debug** | Систематическая отладка |

## Инструменты (Tools)

| Инструмент | Описание |
|------------|----------|
| **file** | read, write, list, search файлов |
| **bash** | Выполнение команд |
| **system** | CPU, RAM, Disk, процессы |

## Структура

```
NEXUS/
├── nexus/
│   ├── core/          # Agent, LLM, Memory, Config, Events
│   ├── tools/         # File, Bash, System tools
│   ├── skills/        # brainstorm, plan, TDD, review, debug
│   ├── ui/            # Widget, HUD, Tray, Theme
│   └── daemon/        # i18n, file watcher, system monitor
├── models/            # Gemma 2B GGUF
├── tests/             # 104 tests
├── install.bat        # Установка
└── start.bat          # Запуск
```

## Тесты

```bash
python -m pytest tests/ -v
```

104 теста, покрытие 52% (core модули 80-100%).
