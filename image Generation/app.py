import torch
import gradio as gr
from diffusers import StableDiffusionPipeline
from PIL import Image
import os
import uuid

# =========================
# LOAD MODEL
# =========================
model_id = "runwayml/stable-diffusion-v1-5"

pipe = StableDiffusionPipeline.from_pretrained(
    model_id,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
)

if torch.cuda.is_available():
    pipe = pipe.to("cuda")

# Create history folder
if not os.path.exists("generated_images"):
    os.makedirs("generated_images")

# =========================
# STYLE PROMPTS
# =========================
styles = {
    "Realistic": "highly detailed, 8k, ultra realistic",
    "Anime": "anime style, studio ghibli inspired",
    "Oil Painting": "oil painting, artistic brush strokes",
    "Cyberpunk": "cyberpunk, neon lights, futuristic city",
    "Watercolor": "watercolor painting, soft colors"
}

# =========================
# IMAGE GENERATION
# =========================
def generate_image(prompt, negative_prompt, style, guidance, steps, batch_size, upscale):

    full_prompt = f"{prompt}, {styles[style]}"
    images = pipe(
        full_prompt,
        negative_prompt=negative_prompt,
        guidance_scale=guidance,
        num_inference_steps=steps,
        num_images_per_prompt=batch_size
    ).images

    output_images = []

    for img in images:

        if upscale:
            img = img.resize((img.width * 2, img.height * 2))

        filename = f"generated_images/{uuid.uuid4()}.png"
        img.save(filename)

        output_images.append(img)

    return output_images

# =========================
# DOWNLOAD FUNCTION
# =========================
def get_latest_image():
    files = os.listdir("generated_images")
    files.sort(key=lambda x: os.path.getctime(os.path.join("generated_images", x)))
    latest = os.path.join("generated_images", files[-1])
    return latest

# =========================
# UI
# =========================
with gr.Blocks(title="AI Art Generator Pro 🎨") as demo:

    gr.Markdown("# 🎨 AI Art Generator Pro")
    gr.Markdown("Generate stunning AI art with styles, batch mode, and upscaling.")

    with gr.Row():
        prompt = gr.Textbox(label="Prompt")
        negative_prompt = gr.Textbox(label="Negative Prompt")

    style = gr.Dropdown(list(styles.keys()), value="Realistic", label="Art Style")

    guidance = gr.Slider(1, 15, value=7.5, label="Guidance Scale")
    steps = gr.Slider(10, 50, value=30, label="Inference Steps")
    batch_size = gr.Slider(1, 4, value=1, step=1, label="Batch Size")

    upscale = gr.Checkbox(label="Enable 2x Upscaling")

    generate_btn = gr.Button("Generate Image 🚀")

    gallery = gr.Gallery(label="Generated Images", columns=2)
    download_btn = gr.File(label="Download Latest Image")

    generate_btn.click(
        fn=generate_image,
        inputs=[prompt, negative_prompt, style, guidance, steps, batch_size, upscale],
        outputs=gallery
    )

    download_btn.value = get_latest_image

demo.launch()