---
title: Caspian Studio
emoji: 🎵
colorFrom: violet
colorTo: indigo
sdk: gradio
sdk_version: 6.2.0
python_version: 3.12
app_file: app.py
pinned: false
license: mit
short_description: Personal AI music studio powered by ACE-Step 1.5 XL
---

# Caspian Studio

Личная AI-студия генерации музыки с тёмным интерфейсом, полем идеи, текстом песни, выбором инструментала и вокального языка, настройкой длины, BPM и seed, а также прослушиванием и скачиванием результата.

## Движок

- **DiT:** `acestep-v15-xl-sft` — XL (4B) SFT.
- **LM:** `acestep-5Hz-lm-4B` — старшая языковая модель для планирования композиции и обработки музыкальных запросов.
- **Backend:** PyTorch (`pt`) для совместимости с ZeroGPU.

Обе модели публичные и имеют MIT-лицензию: [DiT](https://huggingface.co/ACE-Music/acestep-v15-xl-sft) · [LM 4B](https://huggingface.co/ACE-Music/acestep-5Hz-lm-4B). Идентификаторы и рекомендуемая конфигурация сверены с официальным репозиторием [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5).

## Где исполняется код

GitHub — это хранилище исходников и CI/CD, а не постоянно работающий GPU-сервер. GitHub Pages может отдавать статический сайт, но не исполняет Python-модель. Этот проект подготовлен как Gradio-приложение для Hugging Face ZeroGPU; workflow в GitHub публикует туда исходники, а генерация исполняется на стороне Space.

### Бесплатный хостинг — важное ограничение

По текущей документации Hugging Face, подходящие бесплатные личные аккаунты могут держать до **двух ZeroGPU Spaces**. Для бесплатного аккаунта указана дневная квота **5 минут GPU-времени**, а стандартный размер ZeroGPU `large` использует 48 GB VRAM. Очередь и фактическое время ожидания могут меняться. Это не безлимитный генератор.

В подключённом аккаунте Hugging Face уже обнаружены два Space с ZeroGPU. Чтобы опубликовать Caspian без подписки, сначала потребуется освободить один из двух слотов. Никакие существующие Space проектом не перезаписываются автоматически.

Документация: [Spaces Overview](https://huggingface.co/docs/hub/spaces-overview) · [ZeroGPU и квоты](https://huggingface.co/docs/hub/spaces-zerogpu).

## Публикация после освобождения ZeroGPU-слота

1. Создай Gradio Space с Python 3.12 и выбери ZeroGPU (если аккаунт соответствует условиям бесплатного доступа).
2. В GitHub открой `Settings → Secrets and variables → Actions`.
3. Добавь secret `HF_TOKEN` с правом записи в свой Space.
4. Добавь variable `HF_SPACE` со значением `твой-hf-логин/caspian-studio`.
5. Запусти workflow **Deploy to Hugging Face Space** во вкладке Actions или отправь новый commit в `main`.

Workflow только публикует код. Модели скачиваются Space при старте; сами запросы на генерацию исполняются на ZeroGPU.

## Локальный запуск

Нужны Python 3.12, PyTorch и совместимый GPU. Установка:

```bash
pip install -r requirements.txt
python app.py
```

При первом старте приложение клонирует официальный движок ACE-Step 1.5 в `_ace_step_source`. Модели автоматически скачиваются из Hugging Face Hub.

## Лицензии

Код Caspian Studio — MIT. ACE-Step и веса моделей распространяются на условиях их собственных карточек и лицензий; перед публичным коммерческим использованием проверь их условия и правила платформы.
