from PIL import Image
from pathlib import Path

SCALE = 4  # downsample rate
INPUT_DIR = Path("images")
OUTPUT_DIR = Path("images_4")

OUTPUT_DIR.mkdir(exist_ok=True)

for img_path in INPUT_DIR.glob("*.jpg"):
    img = Image.open(img_path)

    new_size = (
        int(img.width / SCALE),
        int(img.height / SCALE),
    )

    img_resized = img.resize(new_size, Image.LANCZOS)
    img_resized.save(OUTPUT_DIR / img_path.name)

