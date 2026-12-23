"""Caspian Studio: a Gradio music studio powered by ACE-Step 1.5 XL."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Any

# Must be imported before torch for ZeroGPU CUDA interception.
try:
    import spaces
except ImportError:
    class _SpacesFallback:
        @staticmethod
        def GPU(*, duration: int = 60, **kwargs: Any):
            return lambda fn: fn
    spaces = _SpacesFallback()

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
os.environ.setdefault("ACESTEP_CONFIG_PATH", "acestep-v15-xl-sft")
os.environ.setdefault("ACESTEP_LM_MODEL_PATH", "acestep-5Hz-lm-4B")

import gradio as gr

ROOT = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("ACESTEP_DATA_DIR", "/data" if Path("/data").exists() else ROOT / "data"))
OUTPUT_DIR = DATA_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DIT_MODEL = os.environ["ACESTEP_CONFIG_PATH"]
LM_MODEL = os.environ["ACESTEP_LM_MODEL_PATH"]
dit_handler = llm_handler = None
generate_music = GenerationParams = GenerationConfig = None
BOOT_ERROR = ""
MODEL_STATUS = "Подготовка моделей ACE-Step…"

try:
    ACE_SOURCE = ROOT / "_ace_step_source"
    if not (ACE_SOURCE / "acestep").is_dir():
        subprocess.run(
            ["git", "clone", "--depth", "1", "https://github.com/ACE-Music/ACE-Step-1.5.git", str(ACE_SOURCE)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
    sys.path.insert(0, str(ACE_SOURCE))

    import acestep
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.inference import GenerationParams, GenerationConfig, generate_music

    nano_vllm = Path(acestep.__file__).resolve().parent / "third_parts" / "nano-vllm"
    if nano_vllm.exists():
        sys.path.insert(0, str(nano_vllm))

    dit_handler = AceStepHandler(persistent_storage_path=str(DATA_DIR))
    llm_handler = LLMHandler(persistent_storage_path=str(DATA_DIR))
    try:
        use_flash_attention = bool(dit_handler.is_flash_attention_available())
    except Exception:
        use_flash_attention = False

    dit_message, dit_ok = dit_handler.initialize_service(
        project_root=str(ACE_SOURCE),
        config_path=DIT_MODEL,
        device="auto",
        use_flash_attention=use_flash_attention,
        compile_model=False,
        offload_to_cpu=False,
        offload_dit_to_cpu=False,
    )
    if not dit_ok:
        raise RuntimeError(f"DiT init failed: {dit_message}")

    lm_message, lm_ok = llm_handler.initialize(
        checkpoint_dir=dit_handler._get_checkpoint_dir(),
        lm_model_path=LM_MODEL,
        backend="pt",
        device="auto",
        offload_to_cpu=False,
        dtype=dit_handler.dtype,
    )
    if not lm_ok:
        raise RuntimeError(f"LM init failed: {lm_message}")
    MODEL_STATUS = f"Готово · {DIT_MODEL} + {LM_MODEL}"
except Exception as exc:
    BOOT_ERROR = f"{type(exc).__name__}: {exc}"
    MODEL_STATUS = "Не удалось загрузить модель. Открой логи приложения для деталей."


CSS = """
.gradio-container {max-width:1440px!important;background:#0b0c12!important}
body,.dark {background:#0b0c12!important}
#app-shell {gap:18px}
#sidebar {background:#11131c;border:1px solid #25283a;border-radius:20px;padding:22px;min-height:82vh}
#main-panel {background:#11131c;border:1px solid #25283a;border-radius:20px;padding:26px}
.brand {font-size:24px;font-weight:800;letter-spacing:-.8px;color:#f5f4ff}
.brand span,.eyebrow {color:#a78bfa}
.eyebrow {text-transform:uppercase;letter-spacing:2px;font-size:11px;font-weight:800}
.hero {font-size:clamp(30px,4vw,46px);line-height:1.05;font-weight:850;letter-spacing:-1.6px;color:#faf9ff;margin:8px 0 10px}
.subtle {color:#9699ad}
#prompt textarea {font-size:16px!important;line-height:1.5!important}
#generate-btn {border:0!important;border-radius:14px!important;background:linear-gradient(100deg,#8b5cf6,#6366f1)!important;color:white!important;font-weight:800!important;min-height:54px}
#track-output {border:1px solid #34354d;border-radius:16px;padding:12px;background:#0c0e16}
#status {color:#c4b5fd}
@media(max-width:760px){#sidebar{min-height:auto}#main-panel{padding:16px}}
"""


def generate(
    prompt: str,
    lyrics: str,
    instrumental: bool,
    language: str,
    duration: float,
    bpm: float | None,
    seed: float,
    progress=gr.Progress(),
):
    if BOOT_ERROR or dit_handler is None or llm_handler is None:
        return None, None, f"Модель не готова: {BOOT_ERROR or MODEL_STATUS}"
    if not prompt or not prompt.strip():
        return None, None, "Добавь описание жанра, настроения, инструментов и звучания."
    try:
        chosen_seed = int(seed) if seed is not None and int(seed) >= 0 else -1
        params = GenerationParams(
            task_type="text2music",
            thinking=True,
            caption=prompt.strip()[:512],
            lyrics=(lyrics or "").strip()[:4096],
            instrumental=bool(instrumental),
            vocal_language=language or "unknown",
            duration=float(duration),
            bpm=int(bpm) if bpm is not None and int(bpm) > 0 else None,
            inference_steps=50,
            guidance_scale=7.0,
            seed=chosen_seed,
            use_cot_metas=True,
            use_cot_caption=True,
            use_cot_lyrics=not bool((lyrics or "").strip()) and not instrumental,
            use_cot_language=True,
            use_constrained_decoding=True,
        )
        config = GenerationConfig(
            batch_size=1,
            use_random_seed=chosen_seed < 0,
            seeds=[chosen_seed] if chosen_seed >= 0 else None,
            audio_format="mp3",
        )
        progress(0.1, desc="ACE-Step 1.5 XL создаёт музыку…")
        result = generate_music(
            dit_handler, llm_handler, params=params, config=config,
            save_dir=str(OUTPUT_DIR), progress=progress,
        )
        if not result.success or not result.audios:
            return None, None, f"Ошибка генерации: {result.error or result.status_message}"
        path = result.audios[0].get("path")
        if not path or not Path(path).is_file():
            return None, None, "Модель завершила работу, но MP3 не найден."
        actual = result.audios[0].get("params", {}).get("seed", chosen_seed)
        return path, path, f"Готово · seed {actual}"
    except Exception as exc:
        return None, None, f"Ошибка: {type(exc).__name__}: {exc}"


# ZeroGPU allocates the real GPU only while this event handler runs.
generate_on_gpu = spaces.GPU(duration=240)(generate)

with gr.Blocks(
    theme=gr.themes.Soft(primary_hue="violet", secondary_hue="indigo", neutral_hue="slate"),
    css=CSS,
    title="Caspian Studio — AI Music",
) as demo:
    with gr.Row(elem_id="app-shell", equal_height=True):
        with gr.Column(scale=1, min_width=210, elem_id="sidebar"):
            gr.HTML('<div class="brand">caspian<span>♪</span></div>')
            gr.Markdown("**СТУДИЯ**\n\n✦  Создать\n\n♫  Мои треки\n\n▤  Коллекция")
            gr.Markdown("---")
            gr.Markdown("**ДВИЖОК**\n\nACE-Step 1.5 XL\n\nXL-SFT · LM 4B\n\n<small>Открытая модель · без подписки</small>")
            gr.Markdown("---")
            gr.Markdown("<small class='subtle'>Бесплатный ZeroGPU может иметь очередь и дневной лимит.</small>")
        with gr.Column(scale=4, min_width=320, elem_id="main-panel"):
            gr.HTML('<div class="eyebrow">AI MUSIC WORKSPACE</div><div class="hero">Создай свой<br>следующий звук.</div><div class="subtle">Опиши идею — ACE-Step соберёт полноценную композицию.</div>')
            gr.Markdown("### Твоя идея")
            prompt = gr.Textbox(
                label="Описание трека",
                placeholder="Например: атмосферный synth-pop на русском, мерцающие синтезаторы, плотный бас, живые ударные, большой припев и меланхоличное настроение…",
                lines=4, max_lines=8, elem_id="prompt",
            )
            with gr.Row():
                instrumental = gr.Checkbox(label="Только инструментал", value=False)
                language = gr.Dropdown(
                    label="Язык вокала",
                    choices=[("Автоопределение", "unknown"), ("Русский", "ru"), ("English", "en"),
                             ("Español", "es"), ("日本語", "ja"), ("中文", "zh"), ("Français", "fr")],
                    value="ru", scale=2,
                )
            with gr.Accordion("Тонкая настройка", open=False):
                with gr.Row():
                    duration = gr.Slider(label="Длительность", minimum=30, maximum=180, value=90, step=15)
                    bpm = gr.Number(label="Темп BPM (необязательно)", value=None, precision=0, minimum=30, maximum=300)
                    seed = gr.Number(label="Seed (−1 = случайный)", value=-1, precision=0)
                lyrics = gr.Textbox(
                    label="Текст песни (необязательно)",
                    placeholder="Оставь пустым — модель попробует придумать вокальную часть. Для инструментала включи переключатель выше.",
                    lines=5, max_lines=12,
                )
            create = gr.Button("✦  Создать трек", variant="primary", elem_id="generate-btn")
            status = gr.Markdown(MODEL_STATUS, elem_id="status")
            with gr.Group(elem_id="track-output"):
                gr.Markdown("### Твой результат")
                audio = gr.Audio(label="Прослушать", type="filepath", interactive=False)
                download = gr.File(label="Скачать MP3", interactive=False)

    create.click(
        fn=generate_on_gpu,
        inputs=[prompt, lyrics, instrumental, language, duration, bpm, seed],
        outputs=[audio, download, status],
        concurrency_limit=1,
    )

demo.queue(max_size=8, default_concurrency_limit=1)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "7860")))
