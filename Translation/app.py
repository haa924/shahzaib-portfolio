import gradio as gr
import spaces
from deep_translator import GoogleTranslator

# ------------------ DICTIONARY ------------------

languages = {
    "Auto Detect": "auto",
    "English": "en",
    "Urdu": "ur",
    "Hindi": "hi",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Chinese": "zh-CN"
}

# ------------------ FUNCTIONS ------------------

# ZeroGPU decorator fix:
@spaces.GPU
def translate_text(text, source_lang, target_lang):
    if not text.strip():
        return gr.Warning("Please enter text to translate!")
    
    src = languages.get(source_lang, "auto")
    tgt = languages.get(target_lang, "en")

    try:
        translated = GoogleTranslator(source=src, target=tgt).translate(text)
        return translated
    except Exception as e:
        raise gr.Error(str(e))


def swap_languages(source_lang, target_lang):
    return target_lang, source_lang


def clear_all():
    return "", ""

# ------------------ CUSTOM STYLING (CSS) ------------------

custom_css = """
#container {
    background-color: #ecf0f1;
    padding: 20px;
    border-radius: 10px;
}
.title-header {
    color: #2c3e50;
    text-align: center;
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 10px;
}
.btn-swap {
    background-color: #f39c12 !important;
    color: white !important;
}
.btn-translate {
    background-color: #3498db !important;
    color: white !important;
}
.btn-clear {
    background-color: #e74c3c !important;
    color: white !important;
}
.btn-copy {
    background-color: #2ecc71 !important;
    color: white !important;
}
.footer-text {
    text-align: center;
    color: gray;
    font-size: 12px;
    margin-top: 15px;
}
"""

# ------------------ GRADIO INTERFACE ------------------

with gr.Blocks(css=custom_css, title="AI Machine Translation System") as demo:
    with gr.Column(elem_id="container"):
        
        # Title
        gr.Markdown("# 🌍 AI Machine Translation System", elem_classes=["title-header"])

        # Input Section
        input_text = gr.Textbox(
            lines=6, 
            placeholder="Enter text...", 
            label="Enter Text", 
            interactive=True
        )

        # Language Selection Row
        with gr.Row():
            source_lang = gr.Dropdown(
                choices=list(languages.keys()), 
                value="Auto Detect", 
                label="Source Language",
                interactive=True
            )
            target_lang = gr.Dropdown(
                choices=list(languages.keys()), 
                value="English", 
                label="Target Language",
                interactive=True
            )
            swap_btn = gr.Button("⇄ Swap", elem_classes=["btn-swap"], scale=0)

        # Action Buttons Row
        with gr.Row():
            translate_btn = gr.Button("Translate", elem_classes=["btn-translate"])
            clear_btn = gr.Button("Clear", elem_classes=["btn-clear"])
            copy_btn = gr.Button("Copy Output", elem_classes=["btn-copy"])

        # Output Section
        output_text = gr.Textbox(
            lines=6, 
            label="Translated Text", 
            interactive=False
        )

        # Footer
        gr.Markdown("Semester Project - Machine Translation System", elem_classes=["footer-text"])

    # ------------------ EVENT BINDINGS ------------------

    translate_btn.click(
        fn=translate_text, 
        inputs=[input_text, source_lang, target_lang], 
        outputs=output_text
    )

    swap_btn.click(
        fn=swap_languages, 
        inputs=[source_lang, target_lang], 
        outputs=[source_lang, target_lang]
    )

    clear_btn.click(
        fn=clear_all, 
        outputs=[input_text, output_text]
    )

    copy_btn.click(
        fn=None, 
        inputs=[output_text], 
        js="(text) => { navigator.clipboard.writeText(text); alert('Translated text copied to clipboard!'); }"
    )

demo.launch()