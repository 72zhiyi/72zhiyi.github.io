"""把照片处理好再放进照片墙：摆正方向、缩小、清除定位等拍摄信息。

用法：
    pip install pillow pillow-heif
    python scripts/add_photos.py 照片或文件夹 [更多照片...]

原照片不会被改动，处理后的 JPG 存到 content/gallery/photos/。
"""
import re
import sys
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass  # 没装 pillow-heif 时只是不能处理 iPhone 的 HEIC

OUT = Path(__file__).resolve().parent.parent / "content" / "gallery" / "photos"
SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
MAX_SIZE = (2000, 2000)


def taken_on(image, source):
    """优先用拍摄日期，没有就用文件修改日期。"""
    exif = image.getexif()
    raw = exif.get_ifd(0x8769).get(0x9003) or exif.get(0x0132)
    try:
        return datetime.strptime(str(raw)[:10], "%Y:%m:%d").strftime("%Y-%m-%d")
    except ValueError:
        return datetime.fromtimestamp(source.stat().st_mtime).strftime("%Y-%m-%d")


def output_path(image, source):
    name = source.stem
    if not re.match(r"\d{4}-\d{2}-\d{2}(-|$)", name):
        date = taken_on(image, source)
        # 相机自动起的名字（IMG_1234、微信图片_2026...）不当作说明
        auto = re.match(r"(?i)(img|dsc|pxl|mvimg|mmexport|wx|微信图片|screenshot)?[\W\d_]*$", name)
        name = date if auto else f"{date}-{name}"
    path, n = OUT / f"{name}.jpg", 2
    while path.exists():
        path, n = OUT / f"{name} ({n}).jpg", n + 1
    return path


def convert(source):
    with Image.open(source) as image:
        target = output_path(image, source)
        icc = image.info.get("icc_profile")
        upright = ImageOps.exif_transpose(image)
        upright.thumbnail(MAX_SIZE)
        if upright.mode in ("RGBA", "LA", "P"):
            rgba = upright.convert("RGBA")
            upright = Image.new("RGB", rgba.size, "white")
            upright.paste(rgba, mask=rgba.getchannel("A"))
        elif upright.mode != "RGB":
            upright, icc = upright.convert("RGB"), None
        # 只复制像素到新图，EXIF / GPS / XMP 都不会带过去
        clean = Image.new("RGB", upright.size)
        clean.paste(upright)
        clean.save(target, "JPEG", quality=88, icc_profile=icc)
    print(f"{source.name}  ->  {target.name}")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sources = []
    for arg in map(Path, sys.argv[1:]):
        if arg.is_dir():
            sources += sorted(p for p in arg.iterdir() if p.suffix.lower() in SUFFIXES)
        else:
            sources.append(arg)
    OUT.mkdir(parents=True, exist_ok=True)
    failed = 0
    for source in sources:
        try:
            convert(source)
        except OSError as error:
            failed += 1
            print(f"处理失败 {source}：{error}", file=sys.stderr)
    if failed:
        sys.exit(f"{failed} 张处理失败。HEIC 照片需要先 pip install pillow-heif")


if __name__ == "__main__":
    main()
