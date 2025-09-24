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

def add_watermark(image_path, output_dir, text, font_size=36, color="white", position="bottom-right"):
    """在图片上添加文字水印并保存"""
    image = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(image)

    # 设置字体
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # 获取文字大小
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    # 根据位置计算坐标
    margin = 20
    if position == "top-left":
        x, y = margin, margin
    elif position == "top-right":
        x, y = image.width - text_w - margin, margin
    elif position == "center":
        x, y = (image.width - text_w) // 2, (image.height - text_h) // 2
    elif position == "bottom-left":
        x, y = margin, image.height - text_h - margin
    else:  # 默认 bottom-right
        x, y = image.width - text_w - margin, image.height - text_h - margin

    # 画阴影 + 主文字
    draw.text((x+2, y+2), text, font=font, fill="black")
    draw.text((x, y), text, font=font, fill=color)

    # 保存
    os.makedirs(output_dir, exist_ok=True)
    filename = os.path.basename(image_path)
    out_path = os.path.join(output_dir, filename)
    image.save(out_path, "JPEG")
    print(f"{filename} -> {text}, 已保存到 {out_path}")

def process_directory(dir_path, font_size=36, color="white", position="bottom-right"):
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
            add_watermark(path, output_dir, date_text, font_size, color, position)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python watermark.py <目录路径> [字体大小] [颜色] [位置]")
        print("位置选项: top-left, top-right, center, bottom-left, bottom-right")
        sys.exit(1)

    dir_path = sys.argv[1]
    font_size = int(sys.argv[2]) if len(sys.argv) > 2 else 36
    color = sys.argv[3] if len(sys.argv) > 3 else "white"
    position = sys.argv[4] if len(sys.argv) > 4 else "bottom-right"

    process_directory(dir_path, font_size, color, position)
