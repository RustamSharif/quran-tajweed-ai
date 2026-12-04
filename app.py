import difflib
import gradio as gr
import torch
from librosa.core import load
from quran_muaalem import Muaalem
from quran_transcript import MoshafAttributes, quran_phonetizer
from quran_data import (
    get_ayah_choices,
    get_ayah_uthmani,
    get_surah_choices,
    parse_surah_num,
)

# 1. Настройка видеокарты RTX 3050
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Загружаем ИИ-учителя таджвида на: {device.upper()}...")

muaalem = Muaalem(device=device)

MOSHAF_CONFIG = MoshafAttributes(
    rewaya="hafs",
    madd_monfasel_len=4,
    madd_mottasel_len=4,
    madd_mottasel_waqf=4,
    madd_aared_len=4,
)

SIFAT_NAMES = {
    "moqalqal": "Калькаля (отскок)",
    "maghnoon": "Гунна (назализация)",
    "mofakham": "Тафхим (твёрдо)",
    "low_mofakham": "Лёгкий тафхим",
    "moraqaq": "Таркык (мягко)",
    "hams": "Хамс (придыхание)",
    "jahr": "Джахр (звонко)",
}

# Палитра: Тёмный кофе с молоком + Болотно-зелёный + Золото и татарский орнамент
CUSTOM_CSS = """
body, .gradio-container {
    background-color: #231a16 !important;
    background-image: radial-gradient(circle at 25px 25px, rgba(196, 164, 124, 0.05) 2%, transparent 0%),
                      radial-gradient(circle at 75px 75px, rgba(196, 164, 124, 0.05) 2%, transparent 0%) !important;
    background-size: 100px 100px !important;
    color: #f3ebe1 !important;
}
.block, .form, .panel {
    background-color: #2f241f !important;
    border: 1px solid #4a3b32 !important;
    border-radius: 14px !important;
}
label span, .markdown-text h2, .markdown-text p {
    color: #f3ebe1 !important;
}
input, textarea, select, .wrap-inner {
    background-color: #1c1411 !important;
    color: #f3ebe1 !important;
    border-color: #5c493e !important;
}
button.primary {
    background: linear-gradient(135deg, #3b5943 0%, #2c4433 100%) !important;
    border: 1px solid #597d63 !important;
    color: #f5f2eb !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3) !important;
}
button.primary:hover {
    background: linear-gradient(135deg, #476b50 0%, #34523d 100%) !important;
}
button.secondary {
    background-color: #3d3029 !important;
    border: 1px solid #5c493e !important;
    color: #e6d8c8 !important;
}
.ornament-divider {
    text-align: center;
    color: #c4a47c;
    font-size: 18px;
    letter-spacing: 8px;
    margin: 4px 0 12px 0;
    opacity: 0.85;
}
"""

# SVG-бордюр в стиле татарско-исламской геометрической вязи
TATAR_ORNAMENT_SVG = """
<svg width="100%" height="22" viewBox="0 0 400 22" preserveAspectRatio="xMidYMid slice" xmlns="http://w3.org">
  <defs>
    <pattern id="tatar-star" x="0" y="0" width="40" height="22" patternUnits="userSpaceOnUse">
      <path d="M20 2 L24 8 L31 8 L26 13 L28 20 L20 16 L12 20 L14 13 L9 8 L16 8 Z" fill="none" stroke="#c4a47c" stroke-width="1" opacity="0.55"/>
      <circle cx="20" cy="11" r="2" fill="#597d63" opacity="0.8"/>
      <path d="M0 11 Q10 3 20 11 T40 11" fill="none" stroke="#8c7156" stroke-width="0.8" opacity="0.4"/>
    </pattern>
  </defs>
  <rect width="400" height="22" fill="url(#tatar-star)"/>
</svg>
"""


def render_mushaf_html(surah_label, aya_num):
    """Отрисовывает карточку аята в стиле кофейного мусхафа с татарским орнаментом."""
    surah_num = parse_surah_num(surah_label)
    uthmani_text = get_ayah_uthmani(surah_num, aya_num)
    return f"""
    <div style="
        background: linear-gradient(180deg, #2c211c 0%, #241b17 100%);
        border: 2px solid #6e5849;
        border-radius: 16px;
        padding: 12px 18px;
        margin: 8px 0;
        box-shadow: inset 0 0 20px rgba(0,0,0,0.4);
    ">
        {TATAR_ORNAMENT_SVG}
        <div dir="rtl" style="
            color: #f7efe4;
            padding: 16px 8px;
            text-align: center;
            font-size: 32px;
            line-height: 2.2;
            font-family: 'Amiri', 'Traditional Arabic', 'Scheherazade', serif;
        ">
            {uthmani_text} <span style="color: #7da888; font-size: 24px;">﴿{aya_num}﴾</span>
        </div>
        {TATAR_ORNAMENT_SVG}
    </div>
    """


def build_diff_html(expected, predicted):
    """Создаёт наглядную цветную подсветку совпадений и ошибок в фонетике."""
    matcher = difflib.SequenceMatcher(None, expected, predicted)
    html_parts = []

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        exp_chunk = expected[i1:i2]
        pred_chunk = predicted[j1:j2]

        if tag == "equal":
            # Верно прочитанные звуки — мягкий болотно-зелёный
            html_parts.append(
                f'<span style="color: #8fd19e; background: rgba(59, 89, 67, 0.35); padding: 2px 4px; border-radius: 4px;">{exp_chunk}</span>'
            )
        elif tag == "delete":
            # Пропущенный звук или недотянутый мадд — терракотово-красный
            html_parts.append(
                f'<span title="Пропущено / недотянуто" style="color: #ff9999; background: rgba(168, 50, 50, 0.45); text-decoration: underline wavy #ff6b6b; padding: 2px 4px; border-radius: 4px;">{exp_chunk}</span>'
            )
        elif tag == "replace":
            # Ошибка в букве или огласовке — красный с подсказкой
            html_parts.append(
                f'<span title="Ожидалось: {exp_chunk} | Услышано: {pred_chunk}" style="color: #ffb3b3; background: rgba(180, 60, 45, 0.5); border-bottom: 2px solid #ff6b6b; padding: 2px 4px; border-radius: 4px;">{exp_chunk} ➔ {pred_chunk}</span>'
            )
        elif tag == "insert":
            # Лишний звук — янтарно-песочный
            html_parts.append(
                f'<span title="Лишний звук" style="color: #ffd480; background: rgba(168, 120, 40, 0.4); padding: 2px 4px; border-radius: 4px;">+{pred_chunk}</span>'
            )

    legend = """
    <div style="font-size: 13px; color: #cbbba8; margin-bottom: 10px; display: flex; gap: 14px; flex-wrap: wrap;">
        <span><b style="color: #8fd19e;">■</b> Верно</span>
        <span><b style="color: #ff9999;">■</b> Недотянутый мадд / пропуск</span>
        <span><b style="color: #ffb3b3;">■</b> Ошибка буквы/огласовки</span>
        <span><b style="color: #ffd480;">■</b> Лишний звук</span>
    </div>
    """

    return f"""
    <div style="background: #1c1411; border: 1px solid #4a3b32; border-radius: 12px; padding: 14px;">
        {legend}
        <div dir="rtl" style="font-size: 26px; line-height: 2.0; letter-spacing: 2px; text-align: right;">
            {"".join(html_parts)}
        </div>
    </div>
    """


def on_surah_change(surah_label):
    surah_num = parse_surah_num(surah_label)
    choices = get_ayah_choices(surah_num)
    html_box = render_mushaf_html(surah_label, 1)
    return gr.update(choices=choices, value=1), html_box


def format_sifat_table(sifat_list):
    rows = []
    for sifa in sifat_list:
        sound = getattr(sifa, "phonemes_group", "") or ""
        tags = []

        for attr in ["qalqla", "ghonna", "tafkheem_or_taqeeq", "hams_or_jahr"]:
            unit = getattr(sifa, attr, None)
            if unit and getattr(unit, "text", None) in SIFAT_NAMES:
                tags.append(SIFAT_NAMES[unit.text])

        if len(sound) >= 2 and len(set(sound)) == 1 and sound[0] in "اۦۥ":
            tags.append(f"Мадд (~{len(sound)} оглас.)")

        rows.append([sound, ", ".join(tags) if tags else "Обычный звук"])
    return rows


def check_tajweed(audio_path, surah_label, aya_num):
    if audio_path is None:
        return "Пожалуйста, сначала запишите голос с микрофона.", "", []

    surah_num = parse_surah_num(surah_label)
    uthmani_ref = get_ayah_uthmani(surah_num, aya_num)

    phonetizer_out = quran_phonetizer(uthmani_ref, MOSHAF_CONFIG, remove_spaces=True)
    expected_phonemes = phonetizer_out.phonemes

    wave, _ = load(audio_path, sr=16000, mono=True)
    outs = muaalem([wave], [phonetizer_out], sampling_rate=16000)

    predicted_phonemes = outs[0].phonemes.text
    sifat_table = format_sifat_table(outs[0].sifat)
    diff_html = build_diff_html(expected_phonemes, predicted_phonemes)

    similarity = difflib.SequenceMatcher(None, expected_phonemes, predicted_phonemes).ratio()
    score = round(similarity * 100, 1)

    if score >= 95:
        verdict = f"✅ Превосходно! Точность таджвида: {score}%. Мадды, харакаты и сифаты соблюдены."
    elif score >= 80:
        verdict = f"⚠️ Хорошо ({score}%), но есть неточности. Посмотрите красные отметки на разборе ниже."
    else:
        verdict = f"❌ Есть ошибки таджвида или огласовок ({score}%). Обратите внимание на красные участки."

    return verdict, diff_html, sifat_table


# Интерфейс приложения
surah_choices = get_surah_choices()
default_surah = surah_choices[0]

with gr.Blocks(title="Quran Tajweed AI") as demo:
    gr.HTML("""
        <div style="text-align: center; padding: 6px 0;">
            <h2 style="color: #f3ebe1; margin-bottom: 4px;">🕌 AI-учитель таджвида</h2>
            <div class="ornament-divider">✦ ❖ ✦ ❖ ✦</div>
        </div>
    """)

    with gr.Row():
        surah_dropdown = gr.Dropdown(
            choices=surah_choices,
            value=default_surah,
            label="Сура (114 сур)",
            scale=3,
        )
        ayah_dropdown = gr.Dropdown(
            choices=get_ayah_choices(1),
            value=1,
            label="Аят",
            scale=1,
        )

    mushaf_display = gr.HTML(value=render_mushaf_html(default_surah, 1))

    audio_input = gr.Audio(
        sources=["microphone", "upload"],
        type="filepath",
        label="Запись вашей рецитации",
    )

    def on_audio_ready(audio_path):
        """Активирует кнопку только тогда, когда аудиофайл полностью долетел до сервера."""
        if audio_path is not None:
            return gr.update(value="🔍 Проверить таджвид", interactive=True)
        return gr.update(value="⏳ Запишите голос или дождитесь загрузки...", interactive=False)

    check_btn = gr.Button(
        "⏳ Запишите голос или дождитесь загрузки...",
        variant="primary",
        interactive=False,
    )

    verdict_out = gr.Textbox(label="Вердикт AI-учителя")
    diff_out = gr.HTML(label="Визуальный разбор ошибок")

    sifat_out = gr.Dataframe(
        headers=["Распознанный звук", "Правила таджвида и сифаты"],
        label="Позвуковая таблица сифатов",
    )

    # Следим за готовностью аудиофайла
    audio_input.change(
        fn=on_audio_ready,
        inputs=[audio_input],
        outputs=[check_btn],
    )

    surah_dropdown.change(
        fn=on_surah_change,
        inputs=[surah_dropdown],
        outputs=[ayah_dropdown, mushaf_display],
    )
    ayah_dropdown.change(
        fn=render_mushaf_html,
        inputs=[surah_dropdown, ayah_dropdown],
        outputs=[mushaf_display],
    )
    check_btn.click(
        fn=check_tajweed,
        inputs=[audio_input, surah_dropdown, ayah_dropdown],
        outputs=[verdict_out, diff_out, sifat_out],
    )

if __name__ == "__main__":
    demo.launch(css=CUSTOM_CSS)
