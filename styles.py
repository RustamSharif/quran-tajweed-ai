CUSTOM_CSS = """
body, .gradio-container {
    background-color: #f4f4f5 !important;
    color: #18181b !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}
/* Графитово-оранжевая шапка в стиле логотипа Gradio */
.app-header {
    background: linear-gradient(135deg, #27272a 0%, #18181b 100%);
    color: #ffffff;
    padding: 16px 20px;
    border-radius: 14px;
    border-bottom: 3px solid #f97316;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}
/* Одинарные плашки выбора суры и аята без двойных линий */
.wrap {
    background-color: #ffffff !important;
    border: 1.5px solid #d4d4d8 !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    padding: 4px 10px !important;
}
.wrap:focus-within { border-color: #f97316 !important; }
.wrap-inner, .wrap input, .wrap select, .secondary-wrap {
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
    color: #18181b !important;
}
/* Чистые карточки и блок микрофона */
.block, .form, .panel, .audio-container, [data-testid="waveform"], .empty.large {
    background-color: #ffffff !important;
    border: 1.5px solid #e4e4e7 !important;
    border-radius: 14px !important;
    box-shadow: none !important;
}
label, [data-testid="block-label"] {
    background: transparent !important;
    color: #3f3f46 !important;
    font-weight: 600 !important;
}
/* Оранжевая кнопка записи */
button.record-button, .record-button, button[aria-label*="Record"], button[aria-label*="Запись"] {
    background: linear-gradient(135deg, #f97316 0%, #ea580c 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
}
/* Главная кнопка проверки */
button.primary {
    background: linear-gradient(135deg, #f97316 0%, #ea580c 100%) !important;
    border: none !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    padding: 12px 20px !important;
}
button.primary:disabled {
    background: #e4e4e7 !important;
    color: #a1a1aa !important;
}
"""

TATAR_BORDER_SVG = """
<svg width="100%" height="14" viewBox="0 0 600 14" preserveAspectRatio="none" xmlns="http://w3.org">
  <path d="M0 7 Q 150 0, 300 7 T 600 7" fill="none" stroke="#f97316" stroke-width="2" opacity="0.75"/>
  <path d="M0 10 Q 150 17, 300 10 T 600 10" fill="none" stroke="#27272a" stroke-width="1.2" opacity="0.35"/>
</svg>
"""
