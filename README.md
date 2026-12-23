---
title: Caspian Studio
emoji: 🎵
colorFrom: violet
colorTo: indigo
sdk: gradio
sdk_version: 6.2.0
python_version: 3.11
app_file: app.py
pinned: false
license: mit
short_description: Personal AI music studio powered by ACE-Step 1.5 XL
---

# Caspian Studio

Личная AI-студия для генерации музыки: тёмный интерфейс в духе современных музыкальных редакторов, описание трека, опциональный текст песни, инструментальный режим, язык вокала, длительность, BPM и seed.

## Модель

По умолчанию используется связка:

- **DiT:** `acestep-v15-xl-sft` — XL-модель 4B с очень высоким качеством.
- **Language Model:** `acestep-5Hz-lm-4B` — старшая LM-модель для планирования композиции и понимания музыки.
- **Backend:** PyTorch (`pt`), необходимый для совместимости с ZeroGPU.

Модели скачиваются при первом запуске. Для XL + LM 4B официальная таблица ACE-Step указывает ориентир от 24 GB VRAM. На ZeroGPU результат зависит от доступной квоты и фактической среды; если инициализация не удастся, логи Space покажут причину.

## Важно о GitHub-хостинге

GitHub хранит исходный код, но **не предоставляет постоянно работающий GPU-сервер для такой модели**. GitHub Pages — статический хостинг; GitHub Actions запускает временные CI/CD-задачи и не заменяет постоянно работающий сервер генерации. Поэтому этот репозиторий подготовлен как исходный код приложения, а генерация рассчитана на бесплатный Hugging Face Space с ZeroGPU.

Бесплатный ZeroGPU не означает безлимитную генерацию: возможны очередь и дневная квота. В документации Hugging Face сказано, что подходящие бесплатные аккаунты могут размещать до двух ZeroGPU Spaces; доступность зависит от условий аккаунта (в том числе подтверждённой почты и возраста аккаунта).

## Запуск локально

Нужен Python 3.11, совместимая среда PyTorch и GPU. Установка зависимостей:

```bash
pip install -r requirements.txt
python app.py
```

При старте приложение само клонирует официальный репозиторий ACE-Step 1.5 в `_ace_step_source`. На машине без подходящей GPU модель XL + LM 4B может не запуститься или работать очень медленно.

## Бесплатное размещение в Hugging Face Spaces

1. Создай новый **Gradio Space** без стартовых файлов (SDK: Gradio, Python: 3.11).
2. В настройках Space выбери **ZeroGPU**, если этот вариант доступен аккаунту.
3. В GitHub открой `Settings → Secrets and variables → Actions`.
4. Добавь secret `HF_TOKEN` с токеном Hugging Face, у которого есть право записи в созданный Space.
5. Добавь variable `HF_SPACE` со значением `твой-hf-логин/caspian-studio` (точный ID своего Space).
6. Запусти workflow **Deploy to Hugging Face Space** во вкладке Actions или отправь новый commit в `main`.

Workflow только публикует код в Space. Само скачивание моделей и генерация происходят на инфраструктуре Space, а не на GitHub Actions.

## Настройки модели

По умолчанию используются `ACESTEP_CONFIG_PATH=acestep-v15-xl-sft` и `ACESTEP_LM_MODEL_PATH=acestep-5Hz-lm-4B`. Их можно переопределить переменными окружения. Не добавляй токены доступа в исходники или публичные файлы.

## Ссылки и лицензии

- [Официальный ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5)
- [Официальная документация Spaces](https://huggingface.co/docs/hub/spaces-overview)
- [ZeroGPU: условия и квоты](https://huggingface.co/docs/hub/spaces-zerogpu)

Код Caspian Studio распространяется по MIT. ACE-Step 1.5 и его модели имеют собственные условия лицензии; смотри актуальные документы в официальном репозитории и карточках моделей.
