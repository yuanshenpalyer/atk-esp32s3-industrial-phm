#!/usr/bin/env python3
"""
Generate a redesigned, executive-grade 14-slide 16:9 Industrial 4.0 defense PPTX
for a 2-person team:
  Smart Industrial Acoustic-Vibration Fusion Predictive Maintenance Terminal (ESP32-S3).

Design System:
  - Cover (Slide 1) & Closing (Slide 14): Deep Executive Industrial Navy (#0B1628)
  - Content Slides (Slides 2~13): Clean Light Engineering Canvas (#F6F9FC) with
    high-DPI embedded vector diagrams, real oscilloscope/FFT graphics, pixel-faithful
    5-screen Chinese IPS LCD mockups, and a real capture of the Digital Twin Web UI.
  - Strict Privacy Policy: ZERO personal info, ZERO usernames, ZERO repo URLs,
    clean empty PPTX author metadata.
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement

ASSET_DIR = "/tmp/phm_ppt_assets"
FONT_CN   = "Microsoft YaHei"

# Palette — Executive Industrial 4.0
C_DARK_BG   = RGBColor(0x0B, 0x16, 0x28)
C_DARK_CARD = RGBColor(0x11, 0x22, 0x3A)
C_DARK_BD   = RGBColor(0x21, 0x3D, 0x61)

C_LIGHT_BG  = RGBColor(0xF6, 0xF9, 0xFC)
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_TINT_SL   = RGBColor(0xEF, 0xF5, 0xFB)
C_BORDER    = RGBColor(0xD4, 0xE1, 0xEE)
C_BORDER_MD = RGBColor(0xB7, 0xCE, 0xE5)

C_NAVY      = RGBColor(0x0F, 0x23, 0x42)
C_BODY      = RGBColor(0x2F, 0x45, 0x62)
C_MUTED     = RGBColor(0x61, 0x78, 0x94)
C_DARK_TXT  = RGBColor(0xE8, 0xF1, 0xFA)
C_DARK_MUT  = RGBColor(0x8B, 0xA8, 0xC7)

C_BLUE      = RGBColor(0x15, 0x65, 0xC0)
C_BLUE_BG   = RGBColor(0xE3, 0xF2, 0xFD)
C_TEAL      = RGBColor(0x00, 0x89, 0x7B)
C_TEAL_BG   = RGBColor(0xE6, 0xF7, 0xF4)
C_CYAN_LT   = RGBColor(0x00, 0xE0, 0xFF)
C_GREEN_LT  = RGBColor(0x00, 0xE6, 0x8A)
C_AMBER     = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_BG  = RGBColor(0xFF, 0xF4, 0xE5)
C_AMBER_LT  = RGBColor(0xFF, 0xC1, 0x07)
C_RED       = RGBColor(0xD9, 0x30, 0x4F)
C_RED_BG    = RGBColor(0xFE, 0xE2, 0xE2)


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, l, t, w, h, fill=C_WHITE, bd=C_BORDER, bd_pt=1.0, radius=True, r_adj=0.06):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(l), Inches(t), Inches(w), Inches(h))
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if bd is not None:
        shp.line.color.rgb = bd
        shp.line.width = Pt(bd_pt)
    else:
        shp.line.fill.background()
    if radius:
        try:
            shp.adjustments[0] = r_adj
        except Exception:
            pass
    return shp


def add_text(slide, l, t, w, h, text, size=15, color=C_BODY, bold=False,
             align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_sp=1.18):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_sp
        r = p.add_run()
        r.text = line
        r.font.name = FONT_CN
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_pill(slide, l, t, w, h, text, bg, fg, bd=None, size=11.5, bold=True):
    shp = add_rect(slide, l, t, w, h, fill=bg, bd=bd, bd_pt=1.0, radius=True, r_adj=0.45)
    tf = shp.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_CN
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = fg
    return shp


def add_bullets(slide, l, t, w, h, items, size=13, color=C_BODY, lead_color=C_NAVY,
                space_after=7, line_sp=1.22):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_sp
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = "▸ " + lead + "："
            r1.font.name = FONT_CN
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_CN
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "▸ " + item
            r.font.name = FONT_CN
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_img(slide, fname, l, t, w=None, h=None):
    path = os.path.join(ASSET_DIR, fname)
    kwargs = {}
    if w is not None:
        kwargs["width"] = Inches(w)
    if h is not None:
        kwargs["height"] = Inches(h)
    return slide.shapes.add_picture(path, Inches(l), Inches(t), **kwargs)


def set_cell_border(cell, color_hex="D4E1EE", width="9525"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        ln = OxmlElement(f"a:{edge}")
        ln.set("w", width)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = OxmlElement("a:solidFill")
        srgbClr = OxmlElement("a:srgbClr")
        srgbClr.set("val", color_hex)
        solidFill.append(srgbClr)
        ln.append(solidFill)
        tcPr.append(ln)


def add_header(slide, pn, tot, title, sub, speaker, accent=C_BLUE, accent_bg=C_BLUE_BG):
    set_bg(slide, C_LIGHT_BG)
    # Top accent strip
    add_rect(slide, 0, 0, 13.333, 0.07, fill=accent, bd=None, radius=False)
    # Left title bar indicator
    add_rect(slide, 0.55, 0.26, 0.08, 0.42, fill=accent, bd=None, radius=True, r_adj=0.4)
    # Title & subtitle
    add_text(slide, 0.74, 0.20, 9.3, 0.48, title, size=23, color=C_NAVY, bold=True)
    add_text(slide, 0.74, 0.71, 9.5, 0.34, sub, size=12.5, color=C_MUTED)
    # Right speaker badge
    add_pill(slide, 10.55, 0.27, 2.23, 0.40, speaker, bg=accent_bg, fg=accent, bd=accent, size=12)
    # Divider line
    add_rect(slide, 0.55, 1.15, 12.23, 0.015, fill=C_BORDER, bd=None, radius=False)
    # Footer (Zero personal info)
    add_rect(slide, 0.55, 6.96, 12.23, 0.012, fill=C_BORDER, bd=None, radius=False)
    add_text(slide, 0.55, 7.03, 9.5, 0.28,
             "智能工业声振融合故障预测终端  |  ESP32-S3 边缘预测性维护（2人小组答辩）",
             size=10, color=C_MUTED)
    add_text(slide, 11.45, 7.03, 1.33, 0.28, f"{pn:02d} / {tot:02d}",
             size=10.5, color=accent, bold=True, align=PP_ALIGN.RIGHT)


def build(out_path: str) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Clean PPTX metadata (strictly zero personal info)
    prs.core_properties.author = ""
    prs.core_properties.last_modified_by = ""
    prs.core_properties.title = "智能工业声振融合故障预测终端"
    prs.core_properties.subject = "工业 4.0 预测性维护 (PHM) 2人小组答辩"
    prs.core_properties.comments = ""

    blank = prs.slide_layouts[6]
    TOTAL = 14

    # =========================================================================
    # SLIDE 1: EXECUTIVE DARK COVER
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, C_DARK_BG)
    # Top dual-tone bar
    add_rect(s, 0, 0, 8.2, 0.09, fill=C_CYAN_LT, bd=None, radius=False)
    add_rect(s, 8.2, 0, 5.133, 0.09, fill=C_GREEN_LT, bd=None, radius=False)

    # Hero illustration on right (1:1 aspect ratio)
    add_img(s, "cover_hero.png", 7.65, 0.92, w=5.15, h=5.15)

    # Left typography
    add_pill(s, 0.65, 0.92, 3.65, 0.40, "工业 4.0 预测性维护 (PHM) 项目答辩",
             bg=C_DARK_CARD, fg=C_CYAN_LT, bd=C_CYAN_LT, size=12)

    add_text(s, 0.65, 1.56, 6.85, 1.55,
             "智能工业声振融合\n故障预测终端",
             size=40, color=C_WHITE, bold=True, line_sp=1.15)

    add_text(s, 0.65, 3.22, 6.75, 0.78,
             "基于 ESP32-S3 的双模态实时 FFT · Welford 端侧自学习基线\n故障黑匣子自动留存 · 全中文实时数字孪生大屏",
             size=14.5, color=C_GREEN_LT, line_sp=1.35)

    add_rect(s, 0.65, 4.16, 2.2, 0.045, fill=C_CYAN_LT, bd=None, radius=False)

    # Two sleek speaker cards on cover
    cover_roles = [
        ("成员一 · 上半场（第 1~7 页）",
         "工业痛点 · 双核 FreeRTOS 架构 · 12类板载硬件协同 · 中文正屏底层攻坚",
         C_CYAN_LT, 4.42),
        ("成员二 · 下半场（第 8~14 页）",
         "双模态 FFT 特征 · Welford 自学习 · 故障黑匣子 · 数字孪生 4 步实机演示",
         C_GREEN_LT, 5.40),
    ]
    for title_r, desc_r, col_r, y_r in cover_roles:
        add_rect(s, 0.65, y_r, 6.65, 0.84, fill=C_DARK_CARD, bd=C_DARK_BD, bd_pt=1.1, radius=True, r_adj=0.10)
        add_rect(s, 0.65, y_r, 0.08, 0.84, fill=col_r, bd=None, radius=False)
        add_text(s, 0.88, y_r + 0.10, 6.25, 0.30, title_r, size=13.5, color=col_r, bold=True)
        add_text(s, 0.88, y_r + 0.44, 6.25, 0.34, desc_r, size=11.5, color=C_DARK_TXT)

    # Bottom technical metadata bar (Zero personal info)
    add_rect(s, 0.65, 6.48, 12.03, 0.012, fill=C_DARK_BD, bd=None, radius=False)
    add_text(s, 0.65, 6.62, 12.03, 0.35,
             "硬件平台：正点原子 ATK-DNESP32S3 (16MB Flash / 8MB OPI PSRAM)   |   零第三方库工程   |   2人研发小组汇报",
             size=11.5, color=C_DARK_MUT)

    # =========================================================================
    # SLIDE 2: 汇报脉络与 2 人分工 (Roadmap + 2 Half Cards)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 2, TOTAL, "汇报脉络与 2 人分工",
               "紧扣工业 4.0 预测性维护痛点，上下半场形成「硬件底座 → 融合算法 → 实机孪生」完整闭环",
               "上半场 · 成员一", C_BLUE, C_BLUE_BG)

    # Top 4-phase roadmap strip
    phases = [
        ("01", "工业痛点与架构", "P01 ~ P04 · 痛点/双核解耦", C_BLUE),
        ("02", "板载硬件与底层", "P05 ~ P07 · 12元件/总线互斥", C_BLUE),
        ("03", "声振融合与黑匣子", "P08 ~ P10 · 双FFT/Welford", C_TEAL),
        ("04", "数字孪生实机演示", "P11 ~ P14 · 5视图/4步实演", C_TEAL),
    ]
    for i, (num, pt, pd, col) in enumerate(phases):
        x = 0.55 + i * 3.12
        add_rect(s, x, 1.38, 2.86, 1.02, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, 1.38, 2.86, 0.07, fill=col, bd=None, radius=False)
        add_pill(s, x + 0.14, 1.56, 0.50, 0.30, num, bg=col, fg=C_WHITE, size=11)
        add_text(s, x + 0.72, 1.54, 2.02, 0.34, pt, size=14.5, color=C_NAVY, bold=True)
        add_text(s, x + 0.14, 1.98, 2.58, 0.32, pd, size=11, color=C_MUTED)
        if i < 3:
            add_text(s, x + 2.86, 1.66, 0.26, 0.42, "➜", size=16, color=C_BORDER_MD, bold=True, align=PP_ALIGN.CENTER)

    # Two detailed speaker responsibility cards
    halves = [
        ("上半场 · 成员一", "第 1 ~ 7 页  |  约 3.5 分钟", "系统架构与全板载硬件底座", C_BLUE, C_BLUE_BG, [
            ("工业运维四大痛点", "解析传统点检漏报、部署昂贵、样本难标定与瞬态难取证难题"),
            ("双核 FreeRTOS 解耦", "Core 1 独占 100ms 实时感知推理，Core 0 驱动彩屏与数字孪生"),
            ("12 类板载硬件协同", "零外接模块整合振动、声学、显示、旋钮、接近与 TF 卡"),
            ("底层三大工程攻坚", "I2C0/SPI2 并发互斥、ES8388 防啸叫、180° 正屏与 16×16 中文字库"),
        ]),
        ("下半场 · 成员二", "第 8~14 页 | 约 4.5 分钟(含实演)", "声振融合算法、黑匣子与实机演示", C_TEAL, C_TEAL_BG, [
            ("双路实时 FFT 特征", "64点机械振动 FFT + 256点声学 FFT，提炼 6 维物理健康特征"),
            ("Welford 端侧自学习", "开机 4 秒在线建立 μ/σ 基线，融合 Z-Score 实现 5 类精准诊断"),
            ("故障黑匣子自动落盘", "高危瞬间写标准 CSV 至 TF 卡，支持浏览器免拔卡一键下载"),
            ("双人协同 4 步实演", "4秒自学习 → 机械振动 → 轴承异响 → 复合高危+挥手消警"),
        ]),
    ]
    for i, (who, dur, sub_h, col, bg_c, items) in enumerate(halves):
        x = 0.55 + i * 6.28
        add_rect(s, x, 2.66, 5.95, 4.08, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, 2.66, 5.95, 0.72, fill=bg_c, bd=None, radius=False)
        add_rect(s, x, 2.66, 0.10, 0.72, fill=col, bd=None, radius=False)
        add_text(s, x + 0.24, 2.74, 2.35, 0.34, who, size=16.5, color=col, bold=True)
        add_text(s, x + 2.55, 2.78, 3.22, 0.30, dur, size=11.2, color=C_MUTED, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s, x + 0.24, 3.07, 5.45, 0.28, sub_h, size=12, color=C_NAVY, bold=True)
        add_bullets(s, x + 0.22, 3.52, 5.50, 3.05, items, size=13, lead_color=col, space_after=10)

    # =========================================================================
    # SLIDE 3: 工业背景与旋转机械监测四大痛点
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 3, TOTAL, "工业背景与旋转机械监测四大痛点",
               "推动电机、风机、水泵运维从「坏了再修」升级为百元级端侧预测性维护（PHM）",
               "上半场 · 成员一", C_BLUE, C_BLUE_BG)

    pains = [
        ("痛点 01", "单一传感器极易漏报与误报",
         "底座松动与转子偏心主要表现为低频振动（0~50Hz），而轴承早期缺油与微裂纹会率先激发 2~8kHz 高频声学异响；单模态感知存在天然盲区。",
         C_RED, C_RED_BG),
        ("痛点 02", "传统工业监测方案成本高昂",
         "传统工业声振采集卡加装工控机与现场布线动辄数万元，中小企业产线、高校实验室电机与教学设备难以规模化部署。",
         C_AMBER, C_AMBER_BG),
        ("痛点 03", "云端监督训练样本门槛极高",
         "不同设备转速、负载与安装底座千差万别，预先采集并标注海量故障样本几乎不可行，亟需开机即可自适应建模的端侧无监督算法。",
         C_BLUE, C_BLUE_BG),
        ("痛点 04", "偶发故障瞬态难以现场取证",
         "卡滞冲击或间歇性尖啸往往只持续数秒，维修人员到场时设备已恢复平稳，缺少自动定格波形与频谱的事故「黑匣子」。",
         C_TEAL, C_TEAL_BG),
    ]
    for i, (tag, pt, pd, col, tbg) in enumerate(pains):
        x = 0.55 + (i % 2) * 6.28
        y = 1.38 + (i // 2) * 2.02
        add_rect(s, x, y, 5.95, 1.84, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, y, 0.09, 1.84, fill=col, bd=None, radius=False)
        add_pill(s, x + 0.24, y + 0.20, 0.92, 0.30, tag, bg=tbg, fg=col, size=11)
        add_text(s, x + 1.28, y + 0.17, 4.45, 0.38, pt, size=16.5, color=C_NAVY, bold=True)
        add_text(s, x + 0.24, y + 0.68, 5.48, 1.02, pd, size=13, color=C_BODY, line_sp=1.32)

    # Bottom contrast bar
    add_rect(s, 0.55, 5.56, 12.23, 1.18, fill=C_NAVY, bd=None, radius=True, r_adj=0.10)
    add_text(s, 0.80, 5.68, 11.7, 0.30, "本终端核心破局价值：百元级单板打造工业级边缘 PHM 闭环",
             size=13.5, color=C_CYAN_LT, bold=True)
    contrasts = [
        ("声振双模态融合", "低频振动 + 2~8kHz 高频声学互补"),
        ("百元级零外扩", "一块 ESP32-S3 板载集成 12 类器件"),
        ("4 秒开机自学习", "Welford 无监督算法零云端依赖"),
        ("黑匣子 + 数字孪生", "CSV 自动留存与大屏 400ms 同步"),
    ]
    for i, (ct, cd) in enumerate(contrasts):
        cx = 0.80 + i * 2.98
        add_text(s, cx, 6.04, 2.85, 0.28, "✓ " + ct, size=12.5, color=C_GREEN_LT, bold=True)
        add_text(s, cx, 6.34, 2.85, 0.28, cd, size=10.8, color=C_DARK_TXT)

    # =========================================================================
    # SLIDE 4: 双核异构 FreeRTOS 总体系统架构
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 4, TOTAL, "双核异构 FreeRTOS 总体系统架构",
               "Core 1 独占声振高速采集与 100ms FFT 推理，Core 0 并发驱动中文彩屏、黑匣子与数字孪生大屏",
               "上半场 · 成员一", C_BLUE, C_BLUE_BG)

    add_img(s, "arch_diagram.png", 0.55, 1.32, w=12.23, h=4.11)

    highlights = [
        ("算力硬隔离", "Core 1 绑定高优先级实时感知核（Priority 10），彻底隔离 Wi-Fi 与刷屏抖动。", C_TEAL),
        ("并发零死锁", "通过 s_i2c_mutex 与 g_spi2_mutex 严格仲裁共享总线，传感、刷屏与写卡互不冲突。", C_BLUE),
        ("显存外置优化", "115KB 离屏显存常驻 8MB OPI PSRAM，释放片内 SRAM 专供算法与 Web 服务。", C_AMBER),
    ]
    for i, (ht, hd, col) in enumerate(highlights):
        x = 0.55 + i * 4.14
        add_rect(s, x, 5.62, 3.95, 1.12, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, 5.62, 0.08, 1.12, fill=col, bd=None, radius=False)
        add_text(s, x + 0.20, 5.71, 3.60, 0.30, ht, size=14, color=col, bold=True)
        add_text(s, x + 0.20, 6.03, 3.60, 0.62, hd, size=11.5, color=C_BODY, line_sp=1.22)

    # =========================================================================
    # SLIDE 5: 硬件平台：正点原子 ATK-DNESP32S3 全板载集成
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 5, TOTAL, "硬件平台：正点原子 ATK-DNESP32S3 全板载集成",
               "零外接扩展板与飞线，完整协同 12 类板载硬件构成便携式工业预测性维护终端",
               "上半场 · 成员一", C_BLUE, C_BLUE_BG)

    add_img(s, "board_diagram.png", 0.55, 1.36, w=5.45, h=5.30)

    # Native editable PPTX Table on Right
    rows_data = [
        ("功能模块", "板载核心器件与总线", "工程参数配置与系统作用"),
        ("振动模态", "QMA6100P (I2C0 0x12)", "±4G (2048 LSB/g) · 200Hz 带宽，高信噪比捕捉微振动"),
        ("声学模态", "ES8388 + MIC & 喇叭", "16kHz 全双工 I2S0：MIC 采异响，喇叭合成多级告警音"),
        ("中文显示", "1.3\" ST7789 (SPI2 40MHz)", "180° 手持正屏 (+80偏移) + 自研 16×16 点阵 5 大视图"),
        ("接近消警", "AP3216C 光感接近 (0x1E)", "滞回阈值 (260/140) 实现手掌靠近非接触一键消警静音"),
        ("灵敏度调", "RV1 蓝色电位器 (ADC1)", "实时无级调节异常判定阈值 1.8σ ~ 5.0σ，适配现场工况"),
        ("扩展控制", "XL9555 + KEY0~3 + BEEP", "4 按键短长按状态机、声光告警联动与 LCD 电源复位管理"),
        ("黑匣存储", "MicroSD 卡槽 (共享 SPI2)", "自动/手动记录含 64 点波形与双路频谱的 CSV，无卡优雅降级"),
    ]
    tbl_shape = s.shapes.add_table(len(rows_data), 3, Inches(6.20), Inches(1.36), Inches(6.58), Inches(5.30))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.18)
    tbl.columns[1].width = Inches(2.22)
    tbl.columns[2].width = Inches(3.18)

    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = C_NAVY
                set_cell_border(cell, "0F2342", "9525")
            else:
                cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 1 else C_TINT_SL
                set_cell_border(cell, "D4E1EE", "9525")
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (r_idx == 0 or c_idx == 0) else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            run.font.name = FONT_CN
            if r_idx == 0:
                run.font.size = Pt(11.5)
                run.font.bold = True
                run.font.color.rgb = C_WHITE
            elif c_idx == 0:
                run.font.size = Pt(11.5)
                run.font.bold = True
                run.font.color.rgb = C_BLUE
            elif c_idx == 1:
                run.font.size = Pt(10.8)
                run.font.bold = True
                run.font.color.rgb = C_NAVY
            else:
                run.font.size = Pt(10.6)
                run.font.color.rgb = C_BODY

    # =========================================================================
    # SLIDE 6: 硬件底层三大工程难点与解决方案
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 6, TOTAL, "硬件底层三大工程难点与解决方案",
               "攻克总线并发冲突、声学反馈啸叫与正屏中文点阵渲染，确保 7×24 小时工业级稳健运行",
               "上半场 · 成员一", C_BLUE, C_BLUE_BG)

    pillars = [
        ("01", "I2C0 / SPI2 共享总线仲裁", C_BLUE, C_BLUE_BG,
         "Core 1 以 100Hz 高频读 QMA6100P，Core 0 以 50Hz 扫按键/接近传感器；同时 40MHz 刷屏与 16MHz TF 卡落盘共用 SPI2，极易发生花屏与总线锁死。",
         [("I2C0 互斥锁", "400kHz 总线全链路接入 s_i2c_mutex，跨核读写严格原子化。"),
          ("SPI2 串行调度", "屏幕分块 DMA 刷写与 TF 卡 CSV 写入共用 g_spi2_mutex。")],
         "实测效果：连续运行零花屏、零 I2C NACK 死锁、黑匣子文件零损坏"),
        ("02", "ES8388 全双工防啸叫优化", C_TEAL, C_TEAL_BG,
         "板载 MIC 与扬声器同板相邻，默认混音器会把输入音频直通到功放造成刺耳啸叫；且默认开启硬件 ALC 自动增益会抹平真实异响强弱。",
         [("阻断模拟直通", "配置寄存器 0x27/0x2A=0x90 彻底切断 MIC 模拟旁路，杜绝声学啸叫。"),
          ("禁用硬件 ALC", "写入 0x12=0x00 固定前端增益，确保 dBFS 声压忠实反映设备异响。")],
         "实测效果：声压动态响应线性真实，告警音与采样清晰互不自激"),
        ("03", "180° 正屏与全中文渲染", C_AMBER, C_AMBER_BG,
         "默认 ST7789 扫描方向在手持正放时倒置且 240×320 显存存在 80 行偏移；同时 Arduino 零外部字库依赖下需要高质量中文仪表界面。",
         [("显存偏移修正", "配置 MADCTL=0xC0 并精确补偿 +80 行 GRAM 偏移，正拿板子画面正立。"),
          ("自动扫描字库", "Python 工具扫描源码提取全部汉字生成 16×16 锐利点阵，UTF-8 二分查表渲染。")],
         "实测效果：16 FPS 丝滑刷新、零缺字乱码、零第三方库一键编译"),
    ]
    for i, (num, title_p, col, bg_c, prob, sols, gain) in enumerate(pillars):
        x = 0.55 + i * 4.14
        add_rect(s, x, 1.38, 3.95, 5.36, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, 1.38, 3.95, 0.78, fill=bg_c, bd=None, radius=False)
        add_rect(s, x, 1.38, 3.95, 0.07, fill=col, bd=None, radius=False)
        add_pill(s, x + 0.16, 1.58, 0.52, 0.36, num, bg=col, fg=C_WHITE, size=12.5)
        add_text(s, x + 0.78, 1.53, 3.04, 0.46, title_p, size=13.8, color=C_NAVY, bold=True, valign=MSO_ANCHOR.MIDDLE)

        # Problem block
        add_pill(s, x + 0.18, 2.30, 1.05, 0.27, "工程挑战", bg=C_RED_BG, fg=C_RED, size=10.5)
        add_text(s, x + 0.18, 2.64, 3.58, 1.18, prob, size=11.8, color=C_BODY, line_sp=1.28)

        # Solution block
        add_pill(s, x + 0.18, 3.92, 1.05, 0.27, "底层方案", bg=bg_c, fg=col, size=10.5)
        add_bullets(s, x + 0.18, 4.26, 3.58, 1.62, sols, size=11.8, lead_color=col, space_after=6, line_sp=1.22)

        # Gain banner
        add_rect(s, x + 0.16, 5.98, 3.63, 0.60, fill=C_TINT_SL, bd=C_BORDER_MD, bd_pt=0.9, radius=True, r_adj=0.14)
        add_text(s, x + 0.24, 6.03, 3.47, 0.50, gain, size=11, color=C_NAVY, bold=True, valign=MSO_ANCHOR.MIDDLE, line_sp=1.2)

    # =========================================================================
    # SLIDE 7: 声振双模态同步采集与无冲突数字孪生优势
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 7, TOTAL, "全链路 100ms 同步数据流与数字孪生优势",
               "无需切模式、无需停监测：端侧声振推理与电脑浏览器数字孪生大屏 100% 并发同步运行",
               "上半场 · 成员一", C_BLUE, C_BLUE_BG)

    add_img(s, "pipeline_diagram.png", 0.55, 1.35, w=12.23, h=2.96)

    adv_cards = [
        ("8MB OPI PSRAM 护航并发流畅", C_TEAL, C_TEAL_BG, [
            ("显存零抢占", "240×240 双字节 RGB565 离屏画布（115KB）全量驻留外部 PSRAM，片内 SRAM 余量充裕。"),
            ("独立通道零冲突", "采用独立声学与振动传感通道，Wi-Fi SoftAP 热点与端侧推理 100% 并行无停顿。"),
        ]),
        ("高可信、强互动的现场演示设计", C_AMBER, C_AMBER_BG, [
            ("零工业台架依赖", "平放桌面 4 秒即可在线建基线；轻敲桌面精准模拟机械松动，高频口哨模拟轴承早期异响。"),
            ("双屏零延迟联动", "评委可同时看到手持板端中文仪表与投影数字孪生大屏曲线瞬间跳变，直观震撼。"),
        ]),
    ]
    for i, (at, col, bg_c, items) in enumerate(adv_cards):
        x = 0.55 + i * 6.28
        add_rect(s, x, 4.52, 5.95, 2.22, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, 4.52, 5.95, 0.48, fill=bg_c, bd=None, radius=False)
        add_rect(s, x, 4.52, 0.09, 0.48, fill=col, bd=None, radius=False)
        add_text(s, x + 0.24, 4.58, 5.5, 0.36, at, size=14.5, color=col, bold=True)
        add_bullets(s, x + 0.22, 5.12, 5.50, 1.50, items, size=12.5, lead_color=C_NAVY, space_after=8, line_sp=1.25)

    # =========================================================================
    # SLIDE 8: 核心算法一：双模态实时 FFT 与 6 维物理特征提取
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 8, TOTAL, "核心算法一：双模态实时 FFT 与 6 维物理特征提取",
               "手写原地 Radix-2 FFT + 汉宁窗降泄漏，从低频振动到高频声学构建可解释工业特征空间",
               "下半场 · 成员二", C_TEAL, C_TEAL_BG)

    add_img(s, "fft_dual_modal.png", 0.55, 1.36, w=6.55, h=5.24)

    # Right 2 stacked feature cards
    feat_cards = [
        ("振动模态 · 3 维机械故障特征", "QMA6100P · 100Hz", C_TEAL, C_TEAL_BG, 1.36, [
            ("① 动态振动 RMS", "EMA 剥离 1g 重力后计算均方根，量化转子偏心、不对中与底座松动强度。"),
            ("② 峰值与冲击因子", "Crest = Peak / RMS，对齿轮断齿、轴承滚道点蚀引发的尖峰脉冲极敏感。"),
            ("③ 0~50Hz 主频能量", "64 点汉宁窗 + 基 2 FFT，精准定位转轴基频及其倍频机械共振峰。"),
        ]),
        ("声学模态 · 3 维异响磨损特征", "ES8388 · 16kHz", C_AMBER, C_AMBER_BG, 4.08, [
            ("④ 有效声压 dBFS", "衡量设备运行整体噪声级，实时捕获异常撞击、干摩擦与机械卡滞。"),
            ("⑤ 高频磨损占比", "统计 2~8kHz 高频段能量占比，率先捕获轴承早期缺油与微摩擦声发射。"),
            ("⑥ 频谱质心 Hz", "功率加权平均频率；当设备由低沉嗡鸣转为尖锐嘶鸣时质心显著上移。"),
        ]),
    ]
    for title_f, badge_f, col, bg_c, y_f, items in feat_cards:
        add_rect(s, 7.30, y_f, 5.48, 2.52, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, 7.30, y_f, 5.48, 0.48, fill=bg_c, bd=None, radius=False)
        add_rect(s, 7.30, y_f, 0.09, 0.48, fill=col, bd=None, radius=False)
        add_text(s, 7.52, y_f + 0.09, 3.35, 0.32, title_f, size=14.0, color=col, bold=True)
        add_pill(s, 10.92, y_f + 0.10, 1.72, 0.28, badge_f, bg=C_WHITE, fg=col, bd=col, size=9.8)
        add_bullets(s, 7.48, y_f + 0.58, 5.15, 1.85, items, size=11.8, lead_color=C_NAVY, space_after=6, line_sp=1.22)

    # =========================================================================
    # SLIDE 9: 核心算法二：Welford 端侧自学习与多模态融合诊断
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 9, TOTAL, "核心算法二：Welford 端侧自学习与多模态融合诊断",
               "开机 4 秒（40 帧）无监督自适应任意设备健康基线，零云端依赖输出 5 类可解释工况诊断",
               "下半场 · 成员二", C_TEAL, C_TEAL_BG)

    add_img(s, "welford_fusion.png", 0.55, 1.36, w=6.55, h=5.19)

    # Right: 5-State Diagnostic Matrix Card
    add_rect(s, 7.30, 1.36, 5.48, 5.19, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
    add_rect(s, 7.30, 1.36, 5.48, 0.52, fill=C_NAVY, bd=None, radius=False)
    add_text(s, 7.50, 1.46, 5.10, 0.34, "5 类可解释故障状态机与健康度评分", size=14.5, color=C_WHITE, bold=True)

    states = [
        ("健康运行", "80 ~ 100 分", "声振双模态均在基线内，绿灯慢闪监测", C_TEAL, C_TEAL_BG),
        ("轻微劣化", "60 ~ 79 分", "综合异常度抬头（接近阈值），提示早期关注", C_BLUE, C_BLUE_BG),
        ("机械振动异常", "Z_vib ≥ θ", "仅振动模态超阈 → 指向底座松动/转子偏心", C_AMBER, C_AMBER_BG),
        ("声学异响异常", "Z_aud ≥ θ", "仅声学模态超阈 → 指向轴承缺油/高频摩擦", C_AMBER, C_AMBER_BG),
        ("复合高危故障", "双模态共振", "声振同时超阈 → 红屏急闪 + 声光告警 + 写黑匣子", C_RED, C_RED_BG),
    ]
    for i, (st_name, cond, desc, col, bg_c) in enumerate(states):
        sy = 2.02 + i * 0.72
        add_rect(s, 7.48, sy, 5.12, 0.62, fill=bg_c, bd=C_BORDER, bd_pt=0.8, radius=True, r_adj=0.12)
        add_rect(s, 7.48, sy, 0.08, 0.62, fill=col, bd=None, radius=False)
        add_text(s, 7.66, sy + 0.06, 1.65, 0.26, st_name, size=12.8, color=col, bold=True)
        add_pill(s, 11.16, sy + 0.07, 1.32, 0.24, cond, bg=C_WHITE, fg=col, bd=col, size=9.8)
        add_text(s, 7.66, sy + 0.34, 4.84, 0.24, desc, size=10.8, color=C_BODY)

    # Bottom RV1 sensitivity strip inside card
    add_rect(s, 7.48, 5.72, 5.12, 0.68, fill=C_TINT_SL, bd=C_BORDER_MD, bd_pt=1.0, radius=True, r_adj=0.12)
    add_text(s, 7.64, 5.78, 4.82, 0.25, "旋钮无级灵敏度调节（RV1 电位器）", size=11.8, color=C_BLUE, bold=True)
    add_text(s, 7.64, 6.06, 4.82, 0.26, "实时调节阈值 θ ∈ [1.8σ, 5.0σ]，适配静音实验室与嘈杂车间。",
             size=10.5, color=C_BODY)

    # =========================================================================
    # SLIDE 10: 故障黑匣子（Blackbox）自动留存与追溯
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 10, TOTAL, "故障黑匣子（Blackbox）自动留存与追溯",
               "精准定格转瞬即逝的故障瞬态，自动写入标准 CSV 供 Excel / MATLAB 离线深度复盘",
               "下半场 · 成员二", C_TEAL, C_TEAL_BG)

    add_img(s, "blackbox_workflow.png", 0.55, 1.35, w=12.23, h=2.66)

    # Bottom Left: Dark terminal styled CSV anatomy card
    add_rect(s, 0.55, 4.18, 7.65, 2.58, fill=C_DARK_BG, bd=C_DARK_BD, bd_pt=1.3, radius=True, r_adj=0.05)
    add_rect(s, 0.55, 4.18, 7.65, 0.42, fill=C_DARK_CARD, bd=None, radius=False)
    add_text(s, 0.75, 4.26, 7.25, 0.28, "标准 CSV 快照结构  —  /BLACKBOX/PHM_0001.csv",
             size=12.5, color=C_AMBER_LT, bold=True)
    csv_text = (
        "# 触发原因,复合高危自动触发,健康度,34,状态,复合高危故障,融合异常度,6.42\n"
        "# 振动RMS(g),0.2840,振动峰值(g),0.6120,冲击因子,2.15,振动主频(Hz),14.1\n"
        "# 声学RMS(dBFS),-24.60,高频占比,0.612,频谱质心(Hz),3420.5,声学主频(Hz),2812.5\n"
        "idx,vib_wave_g,vib_spec_pct,aud_spec_pct\n"
        "0, 0.0421, 14, 32   ...  （紧随 64 点完整动态振动波形 + 双路 32 段 FFT 频谱）"
    )
    add_text(s, 0.75, 4.74, 7.28, 1.88, csv_text, size=11.4, color=C_DARK_TXT, line_sp=1.42)

    # Bottom Right: Engineering reliability card
    add_rect(s, 8.42, 4.18, 4.36, 2.58, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
    add_rect(s, 8.42, 4.18, 4.36, 0.44, fill=C_TEAL_BG, bd=None, radius=False)
    add_rect(s, 8.42, 4.18, 0.08, 0.44, fill=C_TEAL, bd=None, radius=False)
    add_text(s, 8.62, 4.26, 4.00, 0.30, "工程可靠性与取证亮点", size=14, color=C_TEAL, bold=True)
    add_bullets(s, 8.60, 4.74, 4.02, 1.92, [
        ("防写爆保护", "高危自动触发带 10 秒防重复冷却，保护 TF 卡寿命。"),
        ("免拔卡下载", "浏览器点击文件名即可通过 HTTP 流式拉取 CSV。"),
        ("无卡降级", "未插卡时内存事件轴与中文报告导出依然完整可用。"),
    ], size=11.8, lead_color=C_NAVY, space_after=8, line_sp=1.22)

    # =========================================================================
    # SLIDE 11: 板端全中文 5 大仪器视图
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 11, TOTAL, "板端全中文 5 大仪器视图与多模态交互",
               "1.3 寸正立 IPS 彩屏 · 16×16 锐利中文字库 · 离屏 PSRAM 16 FPS 丝滑刷新",
               "下半场 · 成员二", C_TEAL, C_TEAL_BG)

    add_img(s, "lcd_5views.png", 0.55, 1.34, w=12.23, h=4.01)

    # Bottom 6-item physical interaction bar
    ctrls = [
        ("KEY0 短按", "循环切换 5 大中文视图", C_BLUE),
        ("KEY1 短按", "重启 4 秒基线自学习", C_TEAL),
        ("KEY2 短按", "物理一键静音 / 恢复", C_AMBER),
        ("KEY3 短按", "手动抓取黑匣子快照", C_RED),
        ("挥手 ALS&PS", "非接触式红外消警静音", C_RED),
        ("旋转 RV1", "无级调 1.8~5.0σ 阈值", C_BLUE),
    ]
    for i, (ck, cd, col) in enumerate(ctrls):
        x = 0.55 + i * 2.065
        add_rect(s, x, 5.56, 1.92, 1.16, fill=C_WHITE, bd=C_BORDER, bd_pt=1.1)
        add_rect(s, x, 5.56, 1.92, 0.06, fill=col, bd=None, radius=False)
        add_text(s, x + 0.08, 5.72, 1.76, 0.34, ck, size=13, color=col, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.08, 6.10, 1.76, 0.52, cd, size=10.8, color=C_BODY, align=PP_ALIGN.CENTER, line_sp=1.2)

    # =========================================================================
    # SLIDE 12: 全中文工业数字孪生大屏与 2 人实机演示
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 12, TOTAL, "全中文工业数字孪生大屏与 2 人实机演示",
               "电脑连热点 ATK-PHM-Twin 访问 192.168.4.1，400ms 实时同步波形、频谱、趋势与黑匣子",
               "下半场 · 成员二", C_TEAL, C_TEAL_BG)

    add_img(s, "web_twin_mockup.png", 0.55, 1.36, w=7.80, h=5.28)

    # Right: 4-Step Live Demo Playbook
    add_rect(s, 8.55, 1.36, 4.23, 5.28, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
    add_rect(s, 8.55, 1.36, 4.23, 0.50, fill=C_TEAL, bd=None, radius=False)
    add_text(s, 8.73, 1.45, 3.90, 0.34, "2 人现场实机演示 4 步剧本", size=14.5, color=C_WHITE, bold=True)

    demo_steps = [
        ("STEP 1 · 4 秒自学习", "成员一平放板子按 KEY1，4 秒建模完成，板端与大屏同步稳居「健康运行 98 分」。", C_TEAL),
        ("STEP 2 · 机械振动故障", "成员一轻敲桌面或晃动板子，大屏瞬时报「机械振动异常」，0~50Hz 频谱柱拉起。", C_BLUE),
        ("STEP 3 · 轴承高频异响", "成员二靠近咪头吹高频哨音，2~8kHz 琥珀磨损带飙升，瞬间切换「声学异响异常」。", C_AMBER),
        ("STEP 4 · 复合高危+挥手消警", "双人同时晃动+发声触发「复合高危故障」自动存黑匣子；挥手靠近 ALS&PS 静音并导出报告。", C_RED),
    ]
    for i, (dt, dd, col) in enumerate(demo_steps):
        dy = 1.98 + i * 0.98
        add_rect(s, 8.72, dy, 3.89, 0.88, fill=C_TINT_SL, bd=C_BORDER, bd_pt=0.8, radius=True, r_adj=0.10)
        add_rect(s, 8.72, dy, 0.08, 0.88, fill=col, bd=None, radius=False)
        add_text(s, 8.88, dy + 0.05, 3.65, 0.26, dt, size=11.8, color=col, bold=True)
        add_text(s, 8.88, dy + 0.32, 3.65, 0.52, dd, size=10.3, color=C_BODY, line_sp=1.18)

    # Hotspot footer badge inside right card
    add_rect(s, 8.72, 5.96, 3.89, 0.54, fill=C_NAVY, bd=None, radius=True, r_adj=0.14)
    add_text(s, 8.80, 6.01, 3.73, 0.44,
             "热点：ATK-PHM-Twin（密码 12345678）\n大屏地址：http://192.168.4.1",
             size=10.5, color=C_CYAN_LT, bold=True, align=PP_ALIGN.CENTER, line_sp=1.22)

    # =========================================================================
    # SLIDE 13: 实测技术指标与工业落地价值
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_header(s, 13, TOTAL, "实测技术指标与工业落地价值",
               "端侧实时边缘计算 · 零第三方库依赖 · 工业 4.0 预测性维护完整闭环",
               "下半场 · 成员二", C_TEAL, C_TEAL_BG)

    kpis = [
        ("4.0 秒", "端侧自学习时长", "Welford 在线 40 帧递推\n自适应任意旋转机械工况", C_BLUE, C_BLUE_BG),
        ("100 ms", "融合推理周期", "64点振动 + 256点声学 FFT\n10 Hz 连续端到端诊断", C_TEAL, C_TEAL_BG),
        ("5 类", "精准故障分类", "可解释区分机械松动振动\n与轴承早期高频声学异响", C_AMBER, C_AMBER_BG),
        ("12 类", "板载硬件全协同", "零外扩模块与零第三方库\n云端自动化编译一次通过", C_RED, C_RED_BG),
    ]
    for i, (val, title_k, desc_k, col, bg_c) in enumerate(kpis):
        x = 0.55 + i * 3.12
        add_rect(s, x, 1.42, 2.86, 2.18, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
        add_rect(s, x, 1.42, 2.86, 0.08, fill=col, bd=None, radius=False)
        add_text(s, x + 0.14, 1.66, 2.58, 0.62, val, size=31, color=col, bold=True, align=PP_ALIGN.CENTER)
        add_pill(s, x + 0.48, 2.34, 1.90, 0.30, title_k, bg=bg_c, fg=col, size=11.5)
        add_text(s, x + 0.16, 2.76, 2.54, 0.72, desc_k, size=11.5, color=C_BODY, align=PP_ALIGN.CENTER, line_sp=1.25)

    # Bottom 2 cards: Applications & Evolution Roadmap
    add_rect(s, 0.55, 3.88, 5.95, 2.84, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
    add_rect(s, 0.55, 3.88, 5.95, 0.50, fill=C_BLUE_BG, bd=None, radius=False)
    add_rect(s, 0.55, 3.88, 0.09, 0.50, fill=C_BLUE, bd=None, radius=False)
    add_text(s, 0.78, 3.96, 5.5, 0.34, "典型工业落地应用场景", size=15, color=C_BLUE, bold=True)
    add_bullets(s, 0.76, 4.54, 5.52, 2.05, [
        ("旋转机械在线巡检", "中小型电机、风机、水泵、空压机的低成本 7×24 状态监测。"),
        ("精密设备早期预警", "3D 打印机丝杆、数控机床主轴轴承缺油与微磨损早期捕获。"),
        ("高校实训与科研", "完整开放原始 CSV 波形与双路频谱，支撑智能运维算法教学。"),
    ], size=12.5, lead_color=C_NAVY, space_after=9, line_sp=1.25)

    add_rect(s, 6.83, 3.88, 5.95, 2.84, fill=C_WHITE, bd=C_BORDER, bd_pt=1.2)
    add_rect(s, 6.83, 3.88, 5.95, 0.50, fill=C_TEAL_BG, bd=None, radius=False)
    add_rect(s, 6.83, 3.88, 0.09, 0.50, fill=C_TEAL, bd=None, radius=False)
    add_text(s, 7.06, 3.96, 5.5, 0.34, "后续技术演进路线", size=15, color=C_TEAL, bold=True)
    add_bullets(s, 7.04, 4.54, 5.52, 2.05, [
        ("阶段一 · 工业云互联", "接入 MQTT / ThingsBoard 将多终端健康度汇聚至工厂中控大屏。"),
        ("阶段二 · 端侧 TinyML", "基于 ESP32-S3 PIE 向量指令部署轻量级 1D-CNN 精细轴承故障分类。"),
        ("阶段三 · 产线级协同", "多节点 ESP-NOW 组网，实现整条产线关键机组联动预测维护。"),
    ], size=12.5, lead_color=C_NAVY, space_after=9, line_sp=1.25)

    # =========================================================================
    # SLIDE 14: EXECUTIVE DARK CLOSING & Q&A (STRICTLY ZERO PERSONAL INFO)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    set_bg(s, C_DARK_BG)
    add_rect(s, 0, 0, 8.2, 0.09, fill=C_CYAN_LT, bd=None, radius=False)
    add_rect(s, 8.2, 0, 5.133, 0.09, fill=C_GREEN_LT, bd=None, radius=False)

    # Subtle decorative geometric bars
    add_rect(s, 5.66, 1.55, 2.0, 0.05, fill=C_CYAN_LT, bd=None, radius=False)

    add_text(s, 1.0, 1.92, 11.333, 0.95,
             "感谢各位老师与评委聆听！",
             size=44, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER)

    add_text(s, 1.0, 3.05, 11.333, 0.55,
             "欢迎现场体验实机演示与提问交流（Q&A）",
             size=20, color=C_CYAN_LT, bold=True, align=PP_ALIGN.CENTER)

    # Clean technical demo card (Zero personal info, zero usernames, zero URLs)
    add_rect(s, 1.55, 4.05, 10.233, 2.05, fill=C_DARK_CARD, bd=C_DARK_BD, bd_pt=1.3, radius=True, r_adj=0.08)
    add_rect(s, 1.55, 4.05, 10.233, 0.06, fill=C_GREEN_LT, bd=None, radius=False)

    add_text(s, 1.80, 4.34, 9.733, 0.38,
             "项目名称：基于 ESP32-S3 的智能工业声振融合故障预测终端",
             size=15.5, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 1.80, 4.88, 9.733, 0.38,
             "数字孪生热点：ATK-PHM-Twin（密码：12345678）  |  大屏地址：http://192.168.4.1",
             size=13.0, color=C_GREEN_LT, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 1.80, 5.44, 9.733, 0.36,
             "2 人研发小组答辩汇报   ·   声振双模态 FFT   ·   Welford 端侧自学习   ·   故障黑匣子",
             size=12.0, color=C_DARK_MUT, align=PP_ALIGN.CENTER)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    prs.save(out_path)
    print(f"Generated redesigned 14-slide Industrial PHM PPTX (zero personal info): {out_path}")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "docs", "智能工业声振融合故障预测终端_2人答辩PPT.pptx")
    build(out)
