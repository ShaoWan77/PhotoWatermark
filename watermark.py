import os
import sys
import piexif
from PIL import Image, ImageDraw, ImageFont

def get_exif_datetime(image_path):
    try:
        exif_dict = piexif.load(image_path)
        datetime_str = exif_dict["0th"].get(piexif.ImageIFD.DateTime)
        if datetime_str:
            return datetime_str.decode("utf-8").split()[0].replace(":", "-")
    except Exception:
        return None
    return None

def add_watermark(image_path, output_dir, text):
    """在图片右下角添加文字水印并保存"""
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    # 设置字体（Windows下可用 Arial）
    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = image.width - text_w - 20
    y = image.height - text_h - 20

    # 黑底白字，避免看不清
    draw.text((x+2, y+2), text, font=font, fill="black")
    draw.text((x, y), text, font=font, fill="white")

    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.basename(image_path)
    out_path = os.path.join(output_dir, filename)
    image.save(out_path, "JPEG")
    print(f"{filename} -> {text}, 已保存到 {out_path}")

def process_directory(dir_path):
    """打印目录下每张图片的拍摄日期，并加水印保存"""
    if not os.path.isdir(dir_path):
        print(f"错误：{dir_path} 不是有效目录")
        return

    abs_dir = os.path.abspath(dir_path)
    dirname = os.path.basename(abs_dir)
    output_dir = os.path.join(abs_dir, dirname + "_watermark")
    
    for file in os.listdir(dir_path):
        if file.lower().endswith((".jpg", ".jpeg", ".png")):
            path = os.path.join(dir_path, file)
            date_text = get_exif_datetime(path) or "UnknownDate"
            add_watermark(path, output_dir, date_text)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python watermark.py <目录路径>")
        sys.exit(1)

    dir_path = sys.argv[1]
    process_directory(dir_path)
