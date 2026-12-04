import difflib
import gradio as gr
import torch
from librosa.core import load
from quran_muaalem import Muaalem
from quran_transcript import MoshafAttributes, quran_phonetizer
from quran_data import get_ayah_choices, get_ayah_uthmani, get_surah_choices, parse_surah_num
from styles import CUSTOM_CSS

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Загружаем ИИ-учителя таджвида на: {device.upper()}...")
muaalem = Muaalem(device=device)

MOSHAF_CONFIG = MoshafAttributes(
    rewaya="hafs", madd_monfasel_len=4, madd_mottasel_len=4, madd_mottasel_waqf=4, madd_aared_len=4
)


def render_mushaf_html(surah_label, aya_num):
    surah_num = parse_surah_num(surah_label)
    uthmani_text = get_ayah_uthmani(surah_num, aya_num)
    return f"""
    <div style="background: #f4f7f4; border: 1.5px solid #b4c9b7; border-left: 6px solid #3b523f; border-radius: 14px; padding: 14px 16px;">
        <div dir="rtl" style="background: #e6f0e7; color: #1a261c; padding: 18px 16px; border-radius: 10px; text-align: center; font-size: 32px; line-height: 2.0; font-family: 'Amiri', 'Traditional Arabic', serif;">
            {uthmani_text} <span style="color: #3b523f; font-weight: 700; font-size: 24px;">﴿{aya_num}﴾</span>
        </div>
    </div>
    """


def build_result_card(verdict, expected, predicted):
    """Объединяет вердикт AI-учителя и цветной разбор звуков в одну карточку."""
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

    return f"""
    <div style="background: #f4f7f4; border: 1.5px solid #b4c9b7; border-radius: 14px; padding: 16px;">
        <div style="font-weight: 700; font-size: 1.05rem; color: #1a2e1e; margin-bottom: 12px; padding-bottom: 10px; border-bottom: 1px solid #d5e2d7;">
            {verdict}
        </div>
        <div style="font-size: 13px; color: #4a594a; margin-bottom: 10px; display: flex; gap: 14px; flex-wrap: wrap;">
            <span><b style="color: #1b5e20;">■</b> Верно</span>
            <span><b style="color: #d32f2f;">■</b> Ошибка / недотянутый мадд</span>
            <span><b style="color: #ffb300;">■</b> Лишний звук</span>
        </div>
        <div dir="rtl" style="background: #ffffff; padding: 14px; border-radius: 10px; border: 1px solid #d5e2d7; font-size: 26px; line-height: 2.0; letter-spacing: 2px; text-align: right;">
            {"".join(html_parts)}
        </div>
    </div>
    """


def on_surah_change(surah_label):
    surah_num = parse_surah_num(surah_label)
    return gr.update(choices=get_ayah_choices(surah_num), value=1), render_mushaf_html(surah_label, 1)


def check_tajweed(audio_path, surah_label, aya_num):
    if audio_path is None:
        return '<div style="padding: 12px; color: #b71c1c;">Пожалуйста, сначала запишите голос с микрофона.</div>'
    uthmani_ref = get_ayah_uthmani(parse_surah_num(surah_label), aya_num)
    phonetizer_out = quran_phonetizer(uthmani_ref, MOSHAF_CONFIG, remove_spaces=True)
    expected_phonemes = phonetizer_out.phonemes

    wave, _ = load(audio_path, sr=16000, mono=True)
    outs = muaalem([wave], [phonetizer_out], sampling_rate=16000)
    predicted_phonemes = outs[0].phonemes.text

    score = round(difflib.SequenceMatcher(None, expected_phonemes, predicted_phonemes).ratio() * 100, 1)
    if score >= 95:
        verdict = f"✅ Превосходно! Точность таджвида: {score}%. Мадды, харакаты и буквы соблюдены."
    elif score >= 80:
        verdict = f"⚠️ Хорошо ({score}%), но есть неточности. Посмотрите красные отметки ниже."
    else:
        verdict = f"❌ Есть ошибки таджвида или огласовок ({score}%). Обратите внимание на красные участки."

    return build_result_card(verdict, expected_phonemes, predicted_phonemes)


def on_audio_ready(audio_path):
    if audio_path is not None:
        return gr.update(value="🔍 Проверить таджвид", interactive=True)
    return gr.update(value="⏳ Запишите голос или дождитесь загрузки...", interactive=False)


surah_choices = get_surah_choices()
default_surah = surah_choices[0]

with gr.Blocks(title="Quran Tajweed AI") as demo:
    gr.HTML('<div class="app-header"><span style="font-weight: 700; font-size: 1.15em;">🕌 AI-учитель таджвида</span><span style="font-size: 0.85em; padding: 4px 10px; border-radius: 8px; border: 1px solid #9ab39e;">114 сур • Риваят Хафс</span></div>')

    with gr.Row():
        surah_dropdown = gr.Dropdown(choices=surah_choices, value=default_surah, label="Выберите суру", scale=3, container=False)
        ayah_dropdown = gr.Dropdown(choices=get_ayah_choices(1), value=1, label="Номер аята", scale=1, container=False)

    mushaf_display = gr.HTML(value=render_mushaf_html(default_surah, 1))
    audio_input = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Запись вашей рецитации", container=False)
    check_btn = gr.Button("⏳ Запишите голос или дождитесь загрузки...", variant="primary", interactive=False)

    result_out = gr.HTML()

    audio_input.change(fn=on_audio_ready, inputs=[audio_input], outputs=[check_btn])
    surah_dropdown.change(fn=on_surah_change, inputs=[surah_dropdown], outputs=[ayah_dropdown, mushaf_display])
    ayah_dropdown.change(fn=render_mushaf_html, inputs=[surah_dropdown, ayah_dropdown], outputs=[mushaf_display])
    check_btn.click(fn=check_tajweed, inputs=[audio_input, surah_dropdown, ayah_dropdown], outputs=[result_out])

if __name__ == "__main__":
    demo.launch(css=CUSTOM_CSS)
