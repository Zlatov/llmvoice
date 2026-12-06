# llmvoice — голосовые уведомления от CLI-агентов

Когда Qwen Code или Claude Code завершает работу либо требует уточнений,
llmvoice произносит краткую русскую фразу вслух вместо стандартного «пум».

**TTS-движок:** [Silero models](https://github.com/snakers4/silero-models) v5_6_ru, голос `xenia`.  
**Скорость:** ~3.4 секунды от команды до конца озвучки.

## Требования

- **Docker** (>= 20.10)
- **PipeWire** с PulseAudio-совместимостью (сокет `/run/user/1000/pulse/native`)
- **Python 3** на хосте (для скрипта `tts-notify`)

## Установка

```bash
cd ~/projects/my/llmvoice

# 1. Собрать образ
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose build

# 2. Запустить демона (модель загрузится один раз и останется в памяти)
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose up -d

# 3. Проверить, что сервер отвечает
curl http://localhost:8765/health
# → {"status":"ok"}

# 4. Установить хост-утилиту (уже сделано, если ~/.local/bin в PATH)
which tts-notify
# → /home/iadfeshchm/.local/bin/tts-notify
```

## Использование

```bash
tts-notify "Работа выполнена"
tts-notify "Необходимы уточнения"
```

Демон слушает `localhost:8765`. Переменные окружения (опционально):

| Переменная | По умолчанию | Описание |
|---|---|---|
| `LLMVOICE_HOST` | `localhost` | Адрес демона |
| `LLMVOICE_PORT` | `8765` | Порт демона |

## Управление демоном

```bash
cd ~/projects/my/llmvoice

# Запустить
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose up -d

# Остановить
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose down

# Статус
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose ps

# Логи
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose logs
```

> **Важно:** `env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME` нужен, потому что
> в shell этой машины экспортированы переменные проекта zenonline, которые
> ломают `docker compose` в других папках.

## Добавление в проекты агентов

Чтобы агент начал озвучивать результаты, скопируй `QWEN.md` (для Qwen Code)
или `CLAUDE.md` (для Claude Code) в корень нужного проекта. Файлы содержат
правила: в какой момент какую фразу произносить.

Сами файлы лежат здесь же, в `~/projects/my/llmvoice/`.

## Удаление

```bash
cd ~/projects/my/llmvoice

# Остановить и удалить контейнер
env -u COMPOSE_FILE -u COMPOSE_PROJECT_NAME docker compose down

# Удалить образ
docker rmi llmvoice-tts

# Удалить volume с кэшем моделей (опционально, ~100 МБ)
docker volume rm llmvoice_tts_torch_cache

# Удалить хост-утилиту
rm ~/.local/bin/tts-notify
```

## API демона

| Метод | Путь | Описание |
|---|---|---|
| `GET` | `/health` | Статус сервера |
| `POST` | `/speak` | Синтезировать и произнести текст |

`POST /speak` принимает JSON: `{"text": "фраза"}`.  
Возвращает: `{"status": "ok", "duration": 2.71, "text": "фраза"}`.

## Архитектура

```
tts-notify (хост) ──HTTP POST──▶ FastAPI :8765 (контейнер)
                                    │
                                    ├─ Silero model (в памяти)
                                    ├─ soundfile (запись WAV)
                                    └─ paplay (воспроизведение через
                                        /run/user/1000/pulse)
```

## Зависимости внутри контейнера

- `python:3.12-slim`
- `torch` (CPU-only, ~200 МБ)
- `silero-models` (через `torch.hub`, ~100 МБ, кэшируется в volume)
- `fastapi` + `uvicorn`
- `soundfile` + `libsndfile1`
- `pulseaudio-utils` (пакет `paplay`)