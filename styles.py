CUSTOM_CSS = """
body, .gradio-container {
    background-color: #556958 !important;
    background-image: radial-gradient(rgba(255, 255, 255, 0.04) 1px, transparent 0) !important;
    background-size: 16px 16px !important;
    color: #1a261c !important;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
}
/* Бледно-зелёная шапка */
.app-header, .app-header * {
    background: #d9e6db !important;
    color: #1a2e1e !important;
    border-color: #b4c9b7 !important;
}
.app-header {
    padding: 14px 18px;
    border-radius: 14px;
    border: 1.5px solid #b4c9b7 !important;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}
/* Бледно-зелёные кнопки выбора суры и аята */
.wrap {
    background-color: #e6f0e7 !important;
    border: 1.5px solid #b4c9b7 !important;
    border-radius: 12px !important;
    box-shadow: none !important;
    padding: 4px 10px !important;
}
.wrap-inner, .wrap input, .wrap select, .secondary-wrap {
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
    color: #1a2e1e !important;
    font-weight: 600 !important;
}
/* Карточки */
.block, .form, .panel {
    background-color: #f4f7f4 !important;
    border: 1.5px solid #b4c9b7 !important;
    border-radius: 14px !important;
    box-shadow: none !important;
}
/* Серый блок записи с красной кнопкой */
.audio-container, [data-testid="waveform"], .empty.large {
    background-color: #e5e7eb !important;
    border: 1.5px solid #cbd5e1 !important;
    border-radius: 14px !important;
}
button.record-button, .record-button, button[aria-label*="Record"], button[aria-label*="Запись"] {
    background-color: #dc2626 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}
/* Кнопка проверки */
button.primary {
    background-color: #3b523f !important;
    border: none !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    padding: 12px 20px !important;
}
button.primary:disabled {
    background-color: #cfd9d0 !important;
    color: #5c6e5f !important;
}
/* Заголовки таблицы как две скруглённые кнопочки по центру (для ПК и смартфона) */
table {
    width: 100% !important;
    table-layout: fixed !important;
    border-collapse: separate !important;
    border-spacing: 6px 4px !important;
    border: none !important;
    background: transparent !important;
}
th {
    background-color: #465949 !important;
    color: #ffffff !important;
    font-weight: 600 !important;
    border-radius: 12px !important;
    padding: 10px 6px !important;
    border: none !important;
    text-align: center !important;
    vertical-align: middle !important;
    white-space: normal !important;
    word-wrap: break-word !important;
    font-size: clamp(12px, 3.2vw, 15px) !important;
}
th * {
    justify-content: center !important;
    text-align: center !important;
    margin: 0 auto !important;
}
td {
    background-color: #ffffff !important;
    color: #1a261c !important;
    border-radius: 8px !important;
    text-align: center !important;
}
label, label span, [data-testid="block-label"] {
    background: transparent !important;
    color: #1a2e1e !important;
    font-weight: 600 !important;
}
textarea, input[type="text"] {
    background-color: #ffffff !important;
    color: #1a261c !important;
    border: 1px solid #b4c9b7 !important;
}
"""

TATAR_BORDER_SVG = ""
