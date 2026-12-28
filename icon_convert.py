"""
将白底黑字+红C的频道图标转为透明底标准 PNG (640x320, 96 DPI)

使用示例:
  1. 最简用法（默认输出到 tv_icons/<原文件名>.png，黑字转白）:
     python3 make_icon.py /Users/roger/Downloads/兵器科技.png

  2. 自定义输出文件名/路径:
     python3 make_icon.py /Users/roger/Downloads/兵器科技.png -o tv_icons/CCTV兵器科技.png

  3. 保留原黑字不转白:
     python3 make_icon.py /Users/roger/Downloads/兵器科技.png --keep-black
"""

import argparse
from pathlib import Path
from PIL import Image

CANVAS_SIZE = (640, 320)  # 画布宽高：640x320
MAX_SIZE = (600, 290)     # 图标最大显示尺寸（留出少量安全边距）

def process_icon(input_path: Path, output_path: Path, to_white: bool = True):
    if not input_path.is_file():
        print(f"错误: 找不到文件 {input_path}")
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)

    im = Image.open(input_path).convert("RGBA")
    pixels = im.load()
    w, h = im.size

    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            # 已经透明的像素直接跳过
            if a < 20:
                pixels[x, y] = (255, 255, 255, 0)
            # 1. 白底及浅灰抗锯齿边缘 -> 透明
            elif r > 220 and g > 220 and b > 220:
                pixels[x, y] = (255, 255, 255, 0)
            # 2. 红色 "C" 保留原色
            elif r > 150 and g < 80 and b < 80:
                pixels[x, y] = (r, g, b, 255)
            # 3. 黑色文字、字母与底部弧线 -> 转纯白或保留原色
            elif to_white:
                pixels[x, y] = (255, 255, 255, 255)
            else:
                pixels[x, y] = (r, g, b, 255)

    # 自动裁掉四周多余透明边，再等比缩放到 MAX_SIZE
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    im.thumbnail(MAX_SIZE, Image.Resampling.LANCZOS)

    # 居中贴入 640x320 透明底画布
    canvas = Image.new("RGBA", CANVAS_SIZE, (0, 0, 0, 0))
    offset = (
        (CANVAS_SIZE[0] - im.width) // 2,
        (CANVAS_SIZE[1] - im.height) // 2,
    )
    canvas.paste(im, offset, im)

    # 索引色量化压缩（通常可压到 10~15KB），并写入 96 DPI
    compressed = canvas.quantize(colors=64, method=Image.Quantize.FASTOCTREE)
    compressed.save(output_path, "PNG", optimize=True, dpi=(96, 96))

    size_kb = output_path.stat().st_size / 1024
    print(f"已生成: {output_path} ({CANVAS_SIZE[0]}x{CANVAS_SIZE[1]}, {size_kb:.1f} KB)")

def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", type=Path, help="输入图片路径")
    parser.add_argument(
        "-o", "--output",
        type=Path,
        default=None,
        help="输出路径（默认: tv_icons/<原文件名>.png）"
    )
    parser.add_argument(
        "--keep-black",
        action="store_true",
        help="保留黑色文字，不转为纯白"
    )
    args = parser.parse_args()

    output_path = args.output if args.output else Path("tv_icons") / f"{args.input.stem}.png"
    process_icon(args.input, output_path, to_white=not args.keep_black)

if __name__ == "__main__":
    main()