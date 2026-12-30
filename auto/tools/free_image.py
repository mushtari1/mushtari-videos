"""Free picture on the CPU (FREE MODE, user 2026-12-25 "sab muft banao").
Default model: segmind/Segmind-Vega + segmind/Segmind-VegaRT (both Apache-2.0), 4 LCM steps, native SDXL-size output.
User 2026-12-30: "free mein bhi achhi se achhi tasveer rakho" -> Vega replaced sd-turbo as default (cleaner, cinematic light).
Fallback: FREE_IMAGE_MODEL=sdturbo uses stabilityai/sd-turbo (faster, lower quality).
Run with the OmniVoice venv python:  <venv>/bin/python -I auto/tools/free_image.py "<prompt>" out.png [9:16|16:9|1:1]
About 2.5 min per picture on 4 CPUs, about 7 GB RAM: run one at a time.
Good for places and objects; it cannot keep a real person's face, so character scenes should reuse saved pictures."""
import os, sys
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import torch
from PIL import Image
torch.set_num_threads(os.cpu_count() or 4)
prompt, out = sys.argv[1], sys.argv[2]; aspect = sys.argv[3] if len(sys.argv) > 3 else "9:16"
FINAL = {"9:16": (1080, 1920), "16:9": (1920, 1080)}.get(aspect, (1440, 1440))
STYLE = ", cinematic digital painting, soft natural light, rich detail, depth of field, film still"
NEG = "text, letters, words, watermark, signature, logo, blurry, deformed, extra fingers, ugly, low quality"
if os.environ.get("FREE_IMAGE_MODEL", "vega") == "sdturbo":
    from diffusers import AutoPipelineForText2Image
    w, h = {"9:16": (576, 1024), "16:9": (1024, 576)}.get(aspect, (768, 768))
    p = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32)
    im = p(prompt=prompt[:300] + ", no text, no letters, no watermark, no signature", num_inference_steps=2, guidance_scale=0.0, width=w, height=h).images[0]
    im = im.crop((0, 0, w, int(h * 0.97)))  # sd-turbo sometimes paints a fake signature in the bottom strip
else:
    from diffusers import StableDiffusionXLPipeline, LCMScheduler
    w, h = {"9:16": (768, 1344), "16:9": (1344, 768)}.get(aspect, (1024, 1024))
    p = StableDiffusionXLPipeline.from_pretrained("segmind/Segmind-Vega", variant="fp16", torch_dtype=torch.float32)
    p.load_lora_weights("segmind/Segmind-VegaRT", weight_name="pytorch_lora_weights.safetensors"); p.fuse_lora()
    p.scheduler = LCMScheduler.from_config(p.scheduler.config)
    im = p(prompt=prompt[:280] + STYLE, negative_prompt=NEG, num_inference_steps=4, guidance_scale=1.0, width=w, height=h).images[0]
im.resize(FINAL, Image.LANCZOS).save(out); print("OK", out)
