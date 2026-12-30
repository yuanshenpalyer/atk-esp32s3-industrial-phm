#!/usr/bin/env python3
import glob, os, re
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
chars = set("智能工业声振融合故障预测诊断终端健康运行轻微劣化机械振动异常声学异响复合高危")
for ext in ("*.ino", "*.cpp", "*.h"):
    for fp in glob.glob(os.path.join(ROOT, ext)):
        if os.path.basename(fp) == "zh_font16.h":
            continue
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            for s in re.findall(r'"([^"]*)"', f.read()):
                for ch in s:
                    if "\u4e00" <= ch <= "\u9fff":
                        chars.add(ch)

CHARS = sorted(chars)
font = ImageFont.truetype("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 15, index=1)

entries = []
for ch in CHARS:
    img = Image.new("L", (16, 16), 0)
    draw = ImageDraw.Draw(img)
    bb = draw.textbbox((0, 0), ch, font=font)
    draw.text(((16 - (bb[2] - bb[0])) // 2 - bb[0], (16 - (bb[3] - bb[1])) // 2 - bb[1]), ch, fill=255, font=font)
    px = img.load()
    rows = bytearray(32)
    for r in range(16):
        bits = 0
        for c in range(16):
            if px[c, r] >= 115:
                bits |= (1 << (15 - c))
        rows[r * 2] = (bits >> 8) & 0xFF
        rows[r * 2 + 1] = bits & 0xFF
    entries.append((ord(ch), ch, bytes(rows)))

out_path = os.path.join(ROOT, "zh_font16.h")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("#pragma once\n#include <stdint.h>\n\n")
    f.write("typedef struct {\n    uint16_t unicode;\n    uint8_t  bitmap[32];\n} zh_glyph16_t;\n\n")
    f.write(f"#define ZH_FONT16_COUNT {len(entries)}\n\n")
    f.write("static const zh_glyph16_t k_zh_font16[ZH_FONT16_COUNT] = {\n")
    for cp, ch, bmp in entries:
        f.write(f"    {{0x{cp:04X}, {{{','.join(f'0x{b:02X}' for b in bmp)}}}}}, /* {ch} */\n")
    f.write("};\n")
print(f"Generated {out_path}: {len(entries)} glyphs ({len(entries)*34} bytes)")
