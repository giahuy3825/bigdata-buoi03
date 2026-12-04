#!/usr/bin/env python3
"""Render real terminal logs from results_cluster/logs into crisp Ubuntu terminal PNG screenshots."""
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(ROOT, "results_cluster", "logs")
SHOT_DIR = os.path.join(ROOT, "results_cluster", "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)


def load_font(size=15):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
        "C:/Windows/Fonts/consola.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_terminal(title: str, log_file: str, out_png: str, max_lines: int = 58):
    src = os.path.join(LOG_DIR, log_file)
    if not os.path.exists(src):
        print(f"Skip missing log: {src}")
        return
    with open(src, "r", encoding="utf-8", errors="replace") as f:
        raw_lines = [line.rstrip("\r\n") for line in f]

    wrapped = []
    for line in raw_lines:
        if not line:
            wrapped.append("")
        else:
            wrapped.extend(textwrap.wrap(line, width=108, replace_whitespace=False, drop_whitespace=False) or [""])

    if len(wrapped) > max_lines:
        wrapped = wrapped[: max_lines - 1] + [f"... (xem day du trong {log_file})"]

    font = load_font(15)
    title_font = load_font(14)
    line_h = 21
    pad_x = 18
    pad_y = 14
    header_h = 36
    width = 1040
    height = max(320, header_h + pad_y * 2 + line_h * max(len(wrapped), 8))

    img = Image.new("RGB", (width, height), (30, 30, 36))
    draw = ImageDraw.Draw(img)

    # Window title bar
    draw.rectangle([0, 0, width, header_h], fill=(45, 45, 54))
    draw.ellipse([14, 11, 26, 23], fill=(235, 87, 87))
    draw.ellipse([34, 11, 46, 23], fill=(242, 201, 76))
    draw.ellipse([54, 11, 66, 23], fill=(39, 174, 96))
    draw.text((82, 10), f"hadoopuser@hadoop-master: ~ — {title}", fill=(225, 225, 232), font=title_font)

    y = header_h + pad_y
    for line in wrapped:
        color = (226, 232, 240)
        if line.startswith("$ "):
            color = (110, 231, 183)
        elif line.startswith("### "):
            color = (250, 204, 21)
        elif "LOI" in line or "Exception" in line or "does not exist" in line:
            color = (248, 113, 113)
        elif "| OK" in line or "HEALTHY" in line or "SUCCEEDED" in line:
            color = (134, 239, 172)
        draw.text((pad_x, y), line, fill=color, font=font)
        y += line_h

    out_path = os.path.join(SHOT_DIR, out_png)
    img.save(out_path)
    print(f"Rendered {out_path} ({width}x{height})")


JOBS = [
    ("BT01 - Kiem tra mang cum (hostname, ip addr, ping)", "bt01.log", "bt01_1.png", 62),
    ("BT02 - Kiem tra tien trinh Hadoop/Spark bang jps", "bt02.log", "bt02_1.png", 45),
    ("BT03 - Thao tac co ban voi HDFS", "bt03.log", "bt03_1.png", 50),
    ("BT04 - Bao cao dung luong HDFS (hdfs dfsadmin -report)", "bt04.log", "bt04_1.png", 55),
    ("BT05 - Quan sat luu tru block (hdfs fsck)", "bt05.log", "bt05_1.png", 50),
    ("BT06 - Kiem tra YARN bang WordCount MapReduce", "bt06.log", "bt06_1.png", 55),
    ("BT07 - Spark Standalone WordCount & Master JSON", "bt07.log", "bt07_5.png", 45),
    ("BT08 - PySpark tuong tac tren cum Standalone", "bt08.log", "bt08_1.png", 45),
    ("BT09 - Gioi han tai nguyen khi chay spark-submit", "bt09.log", "bt09_1.png", 50),
    ("BT10 - Dung cum dung thu tu & kiem tra jps", "bt10.log", "bt10_1.png", 55),
    ("BT11 (1/2) - Doc file cuc bo chi co tren master (Loi)", "bt11_part1.log", "bt11_1.png", 45),
    ("BT11 (2/2) - Doc file tu HDFS thanh cong", "bt11_part2.log", "bt11_2.png", 45),
    ("BT12 (1/2) - Spark tren YARN (--deploy-mode client)", "bt12_part1.log", "bt12_1.png", 45),
    ("BT12 (2/2) - Spark tren YARN (--deploy-mode cluster)", "bt12_part2.log", "bt12_2.png", 55),
    ("BT13 (1/2) - HDFS chiu loi: tai 100MB & dung DataNode slave2", "bt13_part1.log", "bt13_1.png", 50),
    ("BT13 (2/2) - HDFS chiu loi: kiem tra, doc tep & khoi phuc", "bt13_part2.log", "bt13_2.png", 55),
    ("BT14 (1/2) - Kich thuoc block 32 MB (tep 300 MB)", "bt14_part1.log", "bt14_1.png", 52),
    ("BT14 (2/2) - Block mac dinh 128 MB & setrep -w 1", "bt14_part2.log", "bt14_2.png", 55),
    ("BT15 - Chay script check_cluster.sh", "bt15.log", "bt15_1.png", 45),
]

if __name__ == "__main__":
    for title, log_file, out_png, max_lines in JOBS:
        render_terminal(title, log_file, out_png, max_lines)
