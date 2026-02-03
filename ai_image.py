# ai_image_generator.py
import os
from openai import OpenAI
import base64

client = OpenAI()

def generate_flat_image(topic: str, out_path: str):
    prompt = f"""
Create a clean, flat 2D vector-style illustration.

Subject:
 {topic} 

Style:
- Flat 2D
- generate in a4 size (A4_WIDTH = 2480 A4_HEIGHT = 3508)
- Simple cartoon
- Solid colors only
- No gradients
- No shading
- No highlights
- No textures
- No outlines
- 8–12 colors max
- Large simple shapes
- High contrast
- Child friendly

Exclude:
Realism, shadows, lighting, gradients, text, watermark, outline 
"""

    result = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size="1024x1024"
    )

    img_base64 = result.data[0].b64_json
    img_bytes = base64.b64decode(img_base64)

    with open(out_path, "wb") as f:
        f.write(img_bytes)

    return out_path
