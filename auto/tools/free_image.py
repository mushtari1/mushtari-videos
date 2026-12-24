"""Free picture on the CPU: stabilityai/sd-turbo (FREE MODE, user 2026-12-25 "sab muft banao").
Run with the OmniVoice venv python:  <venv>/bin/python -I auto/tools/free_image.py "<prompt>" out.png [9:16|16:9|1:1]
Good for places and objects; it cannot keep a real person's face, so character scenes should reuse saved pictures."""
import os, sys
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
import torch
from diffusers import AutoPipelineForText2Image
from PIL import Image
torch.set_num_threads(os.cpu_count() or 4)
prompt, out = sys.argv[1], sys.argv[2]; aspect = sys.argv[3] if len(sys.argv) > 3 else "9:16"
w, h, W, H = {"9:16": (576, 1024, 1080, 1920), "16:9": (1024, 576, 1920, 1080)}.get(aspect, (768, 768, 1440, 1440))
p = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32)
neg_hint = ", no text, no letters, no watermark, no signature"
im = p(prompt=prompt[:300] + neg_hint, num_inference_steps=2, guidance_scale=0.0, width=w, height=h).images[0]
im = im.crop((0, 0, w, int(h * 0.97)))  # the model sometimes paints a fake signature in the bottom strip
im.resize((W, H), Image.LANCZOS).save(out); print("OK", out)
