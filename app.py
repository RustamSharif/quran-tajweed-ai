import difflib
import gradio as gr
import torch
from librosa.core import load
from quran_muaalem import Muaalem
from quran_transcript import MoshafAttributes, quran_phonetizer
from quran_data import get_ayah_choices, get_ayah_uthmani, get_surah_choices, parse_surah_num
from styles import CUSTOM_CSS, TATAR_BORDER_SVG

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Загружаем ИИ-учителя таджвида на: {device.upper()}...")
muaalem = Muaalem(device=device)

MOSHAF_CONFIG = MoshafAttributes(
    rewaya="hafs", madd_monfasel_len=4, madd_mottasel_len=4, madd_mottasel_waqf=4, madd_aared_len=4
)

SIFAT_NAMES = {
    "moqalqal": "Калькаля (отскок)", "maghnoon": "Гунна (назализация)",
    "mofakham": "Тафхим (твёрдо)", "low_mofakham": "Лёгкий тафхим",
    "moraqaq": "Таркык (мягко)", "hams": "Хамс (придыхание)", "jahr": "Джахр (звонко)",
}


def render_mushaf_html(surah_label, aya_num):
    surah_num = parse_surah_num(surah_label)
    uthmani_text = get_ayah_uthmani(surah_num, aya_num)
    return f"""
    <div style="background: var(--card); border: 1px solid var(--border); border-left: 6px solid var(--primary); border-radius: 12px; padding: 12px 16px;">
        {TATAR_BORDER_SVG}
        <div dir="rtl" style="background: var(--primary-light); color: var(--text); padding: 18px 16px; border-radius: 8px; margin: 10px 0; text-align: center; font-size: 32px; line-height: 2.0; font-family: 'Amiri', 'Traditional Arabic', serif;">
            {uthmani_text} <span style="color: var(--primary); font-weight: 700; font-size: 24px;">﴿{aya_num}﴾</span>
        </div>
        {TATAR_BORDER_SVG}
    </div>
    """


def build_diff_html(expected, predicted):
    matcher = difflib.SequenceMatcher(None, expected, predicted)
    html_parts = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        exp_c, pred_c = expected[i1:i2], predicted[j1:j2]
        if tag == "equal":
            html_parts.append(f'<span style="color: #1b5e20; background: #e8f5e9; padding: 2px 5px; border-radius: 5px;">{exp_c}</span>')
        elif tag == "delete":
            html_parts.append(f'<span style="color: #b71c1c; background: #ffebee; text-decoration: underline wavy #d32f2f; padding: 2px 5px; border-radius: 5px;">{exp_c}</span>')
        elif tag == "replace":
            html_parts.append(f'<span style="color: #b71c1c; background: #ffebee; border-bottom: 2px solid #d32f2f; padding: 2px 5px; border-radius: 5px;">{exp_c} ➔ {pred_c}</span>')
        elif tag == "insert":
            html_parts.append(f'<span style="color: #8d6e00; background: #fff8e1; border: 1px solid #ffb300; padding: 2px 5px; border-radius: 5px;">+{pred_c}</span>')

    legend = '<div style="font-size: 13px; color: #4a594a; margin-bottom: 10px; display: flex; gap: 14px;"><span><b style="color: #1b5e20;">■</b> Верно</span><span><b style="color: #d32f2f;">■</b> Ошибка / мадд</span><span><b style="color: #ffb300;">■</b> Лишний звук</span></div>'
    return f'<div style="background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px;">{legend}<div dir="rtl" style="font-size: 26px; line-height: 2.0; letter-spacing: 2px; text-align: right;">{"".join(html_parts)}</div></div>'


def on_surah_change(surah_label):
    surah_num = parse_surah_num(surah_label)
    return gr.update(choices=get_ayah_choices(surah_num), value=1), render_mushaf_html(surah_label, 1)


def format_sifat_table(sifat_list):
    rows = []
    for sifa in sifat_list:
        sound = getattr(sifa, "phonemes_group", "") or ""
        tags = [SIFAT_NAMES[getattr(sifa, a).text] for a in ["qalqla", "ghonna", "tafkheem_or_taqeeq", "hams_or_jahr"] if getattr(sifa, a, None) and getattr(sifa, a).text in SIFAT_NAMES]
        if len(sound) >= 2 and len(set(sound)) == 1 and sound[0] in "اۦۥ":
            tags.append(f"Мадд (~{len(sound)} оглас.)")
        rows.append([sound, ", ".join(tags) if tags else "Обычный звук"])
    return rows


def check_tajweed(audio_path, surah_label, aya_num):
    if audio_path is None:
        return "Пожалуйста, сначала запишите голос с микрофона.", "", []
    uthmani_ref = get_ayah_uthmani(parse_surah_num(surah_label), aya_num)
    phonetizer_out = quran_phonetizer(uthmani_ref, MOSHAF_CONFIG, remove_spaces=True)
    expected_phonemes = phonetizer_out.phonemes

    wave, _ = load(audio_path, sr=16000, mono=True)
    outs = muaalem([wave], [phonetizer_out], sampling_rate=16000)
    predicted_phonemes = outs[0].phonemes.text

    score = round(difflib.SequenceMatcher(None, expected_phonemes, predicted_phonemes).ratio() * 100, 1)
    if score >= 95:
        verdict = f"✅ Превосходно! Точность таджвида: {score}%. Мадды, харакаты и сифаты соблюдены."
    elif score >= 80:
        verdict = f"⚠️ Хорошо ({score}%), но есть неточности. Посмотрите красные отметки ниже."
    else:
        verdict = f"❌ Есть ошибки таджвида или огласовок ({score}%). Обратите внимание на красные участки."

    return verdict, build_diff_html(expected_phonemes, predicted_phonemes), format_sifat_table(outs[0].sifat)


def on_audio_ready(audio_path):
    if audio_path is not None:
        return gr.update(value="🔍 Проверить таджвид", interactive=True)
    return gr.update(value="⏳ Запишите голос или дождитесь загрузки...", interactive=False)


surah_choices = get_surah_choices()
default_surah = surah_choices[0]

with gr.Blocks(title="Quran Tajweed AI") as demo:
    gr.HTML('<div class="app-header"><span style="font-weight: 700; font-size: 1.2em;">🕌 AI-учитель таджвида</span><span style="font-size: 0.85em; background: rgba(255,255,255,0.18); padding: 5px 12px; border-radius: 6px; border: 1px solid #b8860b;">114 сур • Риваят Хафс</span></div>')

    with gr.Row():
        surah_dropdown = gr.Dropdown(choices=surah_choices, value=default_surah, label="Сура", scale=3, container=False)
        ayah_dropdown = gr.Dropdown(choices=get_ayah_choices(1), value=1, label="Аят", scale=1, container=False)

    mushaf_display = gr.HTML(value=render_mushaf_html(default_surah, 1))
    audio_input = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Запись", container=False)
    check_btn = gr.Button("⏳ Запишите голос или дождитесь загрузки...", variant="primary", interactive=False)

    verdict_out = gr.Textbox(label="Вердикт AI-учителя")
    diff_out = gr.HTML(label="Визуальный разбор ошибок")
    sifat_out = gr.Dataframe(headers=["Распознанный звук", "Правила таджвида и сифаты"], label="Позвуковая таблица сифатов")

    audio_input.change(fn=on_audio_ready, inputs=[audio_input], outputs=[check_btn])
    surah_dropdown.change(fn=on_surah_change, inputs=[surah_dropdown], outputs=[ayah_dropdown, mushaf_display])
    ayah_dropdown.change(fn=render_mushaf_html, inputs=[surah_dropdown, ayah_dropdown], outputs=[mushaf_display])
    check_btn.click(fn=check_tajweed, inputs=[audio_input, surah_dropdown, ayah_dropdown], outputs=[verdict_out, diff_out, sifat_out])

if __name__ == "__main__":
    demo.launch(css=CUSTOM_CSS)
