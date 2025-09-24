import os
import sys
import piexif

def get_exif_datetime(image_path):
    try:
        exif_dict = piexif.load(image_path)
        datetime_str = exif_dict["0th"].get(piexif.ImageIFD.DateTime)
        if datetime_str:
            return datetime_str.decode("utf-8").split()[0].replace(":", "-")
    except Exception:
        return None
    return None

def process_directory(dir_path):
    """打印目录下每张图片的拍摄日期"""
    if not os.path.isdir(dir_path):
        print(f"错误：{dir_path} 不是有效目录")
        return

    for file in os.listdir(dir_path):
        if file.lower().endswith((".jpg", ".jpeg", ".png")):
            path = os.path.join(dir_path, file)
            date_text = get_exif_datetime(path) or "UnknownDate"
            print(f"{file} -> {date_text}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python watermark.py <目录路径>")
        sys.exit(1)

    dir_path = sys.argv[1]
    process_directory(dir_path)
