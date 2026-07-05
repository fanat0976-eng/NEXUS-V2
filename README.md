# NEXUS V2.0

> Self-contained AI agent with Qwen2.5. Скопировал → Запустил → Работает.

## Что это

Автономный AI-агент со встроенной моделью **Qwen2.5 3B**:
- **Floating Widget** — плавающее окно (Mini/Hub режимы)
- **System Tray** — иконка в трее
- **11 тулов** — файлы, команды, системный мониторинг, поиск в интернете
- **5 скиллов** — brainstorm, plan, TDD, review, debug
- **24/7 daemon** — мониторинг файлов и системы

Без Ollama, без интернета, без облака. Всё в одном файле.

## Установка

### 1. Скачать модель (если нет)

```bash
# Скачать Qwen2.5 3B GGUF (~2GB)
# Положить в папку models/
pip install huggingface_hub
python -c "from huggingface_hub import hf_hub_download; hf_hub_download('Qwen/Qwen2.5-3B-Instruct-GGUF', 'qwen2.5-3b-instruct-q4_k_m.gguf', local_dir='models')"
```

### 2. Установить зависимости

```bash
pip install llama-cpp-python PyQt6 psutil pystray Pillow
```

### 3. Запустить

```bash
python -m nexus.main
```

## Тулы (11)

| Тул | Описание |
|-----|----------|
| File | read, write, list, search файлов |
| Bash | Выполнение команд (UTF-8) |
| System | CPU, RAM, Disk, процессы |
| Browser | Поиск DuckDuckGo + fetch URL |
| Clipboard | Копировать/вставить текст |
| Screenshot | Скриншот экрана |
| Network | IP, ping, WiFi |
| DateTime | Время/дата |
| FocuZ | Pomodoro таймер |
| Daemon | Мониторинг системы |
| SmartHome | MQTT/HA (placeholder) |

## Скиллы (5)

| Скилл | Описание |
|-------|----------|
| Brainstorm | Дизайн задачи |
| Plan | Разбиение на шаги |
| TDD | Тестирование |
| Review | Ревью кода |
| Debug | Отладка |

## Горячие клавиши

| Комбинация | Действие |
|------------|----------|
| **Ctrl+Alt+N** | Переключение Mini ↔ Hub |

## Режимы виджета

- **Mini** (320x200) — быстрый чат
- **Hub** (700x500) — полный терминал с туулами

## Структура

```
NEXUS-V2/
├── nexus/
│   ├── core/          # Agent, LLM, Memory, Config, Events
│   ├── tools/         # 11 тулов
│   ├── skills/        # 5 скиллов
│   ├── ui/            # Widget, HUD, Theme
│   ├── daemon/        # FileWatcher, SystemMonitor
│   └── main.py
├── models/            # Qwen2.5 3B GGUF (~2GB)
├── install.bat
├── start.bat
└── README.md
```

## Модель

**Qwen2.5-3B-Instruct** (Q4_K_M, ~2GB)
- Multilingual: RU, EN, ZH
- Function calling
- RAM: ~3GB при работе
- Скорость: 10-20 сек на ответ (CPU)
