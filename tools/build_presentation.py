#!/usr/bin/env python3
"""
Generate a 14-slide 16:9 Industrial 4.0 defense PPTX for a 2-person team:
Smart Industrial Acoustic-Vibration Fusion Predictive Maintenance Terminal (ALIENTEK DNESP32S3).
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

C_BG     = RGBColor(0x09, 0x10, 0x1A)
C_CARD   = RGBColor(0x11, 0x1D, 0x2E)
C_CARD2  = RGBColor(0x17, 0x27, 0x3D)
C_BORDER = RGBColor(0x28, 0x44, 0x64)
C_CYAN   = RGBColor(0x00, 0xE0, 0xFF)
C_GREEN  = RGBColor(0x00, 0xE6, 0x8A)
C_AMBER  = RGBColor(0xFF, 0xC1, 0x07)
C_RED    = RGBColor(0xFF, 0x4D, 0x6A)
C_TEXT   = RGBColor(0xEA, 0xF2, 0xFB)
C_MUTED  = RGBColor(0x8B, 0xA4, 0xC0)
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
FONT_CN  = "Microsoft YaHei"


def set_bg(slide, color=C_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_box(slide, l, t, w, h, fill=C_CARD, bd=C_BORDER, radius=True):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(l), Inches(t), Inches(w), Inches(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if bd:
        shp.line.color.rgb = bd; shp.line.width = Pt(1.2)
    else:
        shp.line.fill.background()
    if radius:
        try: shp.adjustments[0] = 0.06
        except Exception: pass
    return shp


def add_text(slide, l, t, w, h, text, size=18, color=C_TEXT, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text; r.font.name = FONT_CN; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
    return tb


def add_bullets(slide, l, t, w, h, items, size=14.5, color=C_TEXT, space_after=9):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run(); r1.text = "▪ " + lead + "："; r1.font.name = FONT_CN; r1.font.size = Pt(size); r1.font.bold = True; r1.font.color.rgb = C_CYAN
            r2 = p.add_run(); r2.text = body; r2.font.name = FONT_CN; r2.font.size = Pt(size); r2.font.color.rgb = color
        else:
            r = p.add_run(); r.text = "▪ " + item; r.font.name = FONT_CN; r.font.size = Pt(size); r.font.color.rgb = color
    return tb


def add_header(slide, pn, tot, title, sub, speaker, col):
    set_bg(slide)
    add_box(slide, 0, 0, 13.333, 0.08, fill=col, bd=None, radius=False)
    add_text(slide, 0.55, 0.24, 9.2, 0.55, title, size=26, color=C_WHITE, bold=True)
    add_text(slide, 0.55, 0.79, 9.2, 0.35, sub, size=13, color=C_MUTED)
    b = add_box(slide, 10.35, 0.30, 2.45, 0.46, fill=C_CARD2, bd=col)
    b.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = b.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = speaker; r.font.name = FONT_CN; r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = col
    add_box(slide, 0.55, 1.22, 12.23, 0.02, fill=C_BORDER, bd=None, radius=False)
    add_text(slide, 0.55, 7.05, 9.2, 0.3, "基于 ESP32-S3 的智能工业声振融合故障预测终端  |  2人答辩汇报", size=10.5, color=C_MUTED)
    add_text(slide, 11.4, 7.05, 1.4, 0.3, f"{pn:02d} / {tot:02d}", size=10.5, color=C_CYAN, bold=True, align=PP_ALIGN.RIGHT)


def build(out_path: str) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 14

    # 1. Cover
    s = prs.slides.add_slide(blank); set_bg(s)
    add_box(s, 0, 0, 13.333, 0.14, fill=C_CYAN, bd=None, radius=False)
    add_box(s, 0.7, 1.0, 3.2, 0.42, fill=C_CARD2, bd=C_CYAN)
    add_text(s, 0.7, 1.05, 3.2, 0.35, "工业 4.0 预测性维护 (PHM) 项目答辩", size=13.5, color=C_CYAN, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 0.7, 1.75, 11.9, 0.9, "智能工业声振融合故障预测终端", size=42, color=C_WHITE, bold=True)
    add_text(s, 0.7, 2.70, 11.8, 0.6,
             "基于正点原子 ESP32-S3 (N16R8) 的双模态 FFT · Welford 端侧自学习 · 故障黑匣子与全中文数字孪生大屏",
             size=17.5, color=C_GREEN)

    roles = [
        ("成员一 · 系统架构与硬件底座（第 1~7 页）",
         "• 工业设备预测性维护背景与四大痛点\n• 双核异构 FreeRTOS 总体架构\n• 12 类板载硬件协同与总线互斥\n• 180° 正屏 ST7789 与内置 16×16 中文字库", C_CYAN),
        ("成员二 · 声振融合算法与实机演示（第 8~14 页）",
         "• 64点振动 FFT + 256点声学高频磨损 FFT\n• Welford 端侧自学习基线与 6 维 Z-Score 融合\n• 5 类故障分类与 TF 卡黑匣子 CSV 留存\n• 同步全中文数字孪生大屏 & 现场 4 步演示", C_GREEN),
    ]
    for i, (rt, rd, col) in enumerate(roles):
        x = 0.7 + i * 6.05
        add_box(s, x, 3.85, 5.75, 2.20, fill=C_CARD, bd=col)
        add_text(s, x + 0.22, 4.02, 5.3, 0.42, rt, size=16.5, color=col, bold=True)
        add_text(s, x + 0.22, 4.55, 5.3, 1.35, rd, size=14, color=C_TEXT)
    add_text(s, 0.7, 6.45, 11.8, 0.4,
             "汇报小组：2人团队  |  硬件平台：正点原子 ATK-DNESP32S3 (16MB Flash / 8MB OPI PSRAM)  |  零第三方库 Arduino 工程",
             size=12.5, color=C_MUTED)

    # 2. Division
    s = prs.slides.add_slide(blank)
    add_header(s, 2, TOTAL, "汇报脉络与 2 人分工", "紧扣工业 4.0 痛点，上下半场完成“硬件底座 → 融合算法 → 实机孪生”闭环", "主讲：成员一", C_CYAN)
    parts = [
        ("上半场", "背景痛点、双核架构与硬件底座", "成员一（第 1~7 页，约 3.5 分钟）",
         "阐述传统旋转机械点检痛点、双核 FreeRTOS 异构任务架构、正点原子 12 类元件全协同、I2C0/SPI2 共享总线防冲突与自研 16×16 中文正屏渲染。", C_CYAN),
        ("下半场", "声振融合算法、黑匣子与现场演示", "成员二（第 8~14 页，约 4.5 分钟）",
         "拆解双路实时 FFT 特征提取、Welford 端侧自学习 6 维基线与 5 类故障诊断、TF 卡黑匣子落盘、实时数字孪生大屏并协同完成 4 步现场实机演示。", C_GREEN),
    ]
    for i, (num, t, who, d, col) in enumerate(parts):
        y = 1.75 + i * 2.45
        add_box(s, 0.65, y, 1.65, 2.05, fill=C_CARD2, bd=col)
        add_text(s, 0.65, y + 0.72, 1.65, 0.6, num, size=22, color=col, bold=True, align=PP_ALIGN.CENTER)
        add_box(s, 2.45, y, 10.25, 2.05, fill=C_CARD, bd=C_BORDER)
        add_text(s, 2.70, y + 0.22, 6.2, 0.45, t, size=20, color=C_WHITE, bold=True)
        add_text(s, 8.6, y + 0.26, 3.85, 0.38, who, size=14, color=col, bold=True, align=PP_ALIGN.RIGHT)
        add_text(s, 2.70, y + 0.82, 9.75, 1.05, d, size=14.5, color=C_TEXT)

    # 3. Pain points
    s = prs.slides.add_slide(blank)
    add_header(s, 3, TOTAL, "工业背景与旋转机械监测痛点", "从“坏了再修”升级为端侧低成本预测性维护 (PHM)", "主讲：成员一", C_CYAN)
    pains = [
        ("单一传感器易误报漏报", "电机松动主要表现为低频振动，而轴承早期缺油/微裂纹先出现 2~8kHz 高频异响，单一模态无法全覆盖。", C_RED),
        ("传统方案部署成本高", "工业级声振采集卡动辄数万元且需布线接工控机，中小企业与实验室产线难以大面积铺开。", C_AMBER),
        ("云端训练门槛高", "不同电机工况差异大，提前采集标注海量故障样本非常困难，急需开机即学的端侧无监督基线算法。", C_CYAN),
        ("缺乏故障瞬态取证", "偶发冲击或异常啸叫转瞬即逝，维修人员赶到现场时已恢复正常，急需事故“黑匣子”自动存盘。", C_GREEN),
    ]
    for i, (pt, pd, col) in enumerate(pains):
        x = 0.65 + (i % 2) * 6.15; y = 1.55 + (i // 2) * 2.55
        add_box(s, x, y, 5.85, 2.25, fill=C_CARD, bd=col)
        add_text(s, x + 0.25, y + 0.22, 5.3, 0.45, pt, size=20, color=col, bold=True)
        add_text(s, x + 0.25, y + 0.80, 5.35, 1.25, pd, size=14.5, color=C_TEXT)

    # 4. Architecture
    s = prs.slides.add_slide(blank)
    add_header(s, 4, TOTAL, "双核异构 FreeRTOS 总体系统架构", "Core 1 专注声振高速采样与 FFT 推理，Core 0 并行驱动中文彩屏与实时数字孪生大屏", "主讲：成员一", C_CYAN)
    add_box(s, 0.65, 1.55, 5.85, 5.10, fill=C_CARD, bd=C_GREEN)
    add_text(s, 0.88, 1.75, 5.4, 0.45, "Core 1 · 声振感知与推理核 (优先级 10)", size=18, color=C_GREEN, bold=True)
    add_bullets(s, 0.88, 2.35, 5.4, 4.1, [
        ("100Hz 三轴振动采集", "实时读取 QMA6100P (±4G 高灵敏度)，EMA 剥离重力分量得到纯动态振动波形。"),
        ("16kHz 声学连续采集", "通过 ES8388 全双工 I2S0 DMA 采集环境/设备声学信号，关闭 ALC 保持真实声压。"),
        ("双路实时 FFT 特征提取", "每 100ms 并行运行 64 点振动 FFT 与 256 点声学 FFT，提取 6 维物理健康特征。"),
        ("Welford 端侧自学习", "在线更新健康基线均值与标准差，零云端依赖输出 0~100 健康度与 5 类故障诊断。"),
    ], size=13.8)

    add_box(s, 6.80, 1.55, 5.85, 5.10, fill=C_CARD, bd=C_CYAN)
    add_text(s, 7.03, 1.75, 5.4, 0.45, "Core 0 · 交互、黑匣子与孪生大屏核", size=18, color=C_CYAN, bold=True)
    add_bullets(s, 7.03, 2.35, 5.4, 4.1, [
        ("16 FPS 全中文正屏 UI", "8MB PSRAM 离屏渲染 240×240 RGB565，SPI2 40MHz 分块直推 ST7789 屏幕。"),
        ("同步工业数字孪生大屏", "发射 Wi-Fi 热点 ATK-PHM-Twin，与声振监测同时运行，浏览器 400ms 实时刷新。"),
        ("故障黑匣子自动落盘", "复合高危故障自动保存 /BLACKBOX/PHM_xxxx.csv 快照，支持网页免拔卡下载。"),
        ("多模态人机交互", "KEY0~3 按键、RV1 灵敏度旋钮、AP3216C 挥手消警静音、ES8388/蜂鸣器声光告警。"),
    ], size=13.8)

    # 5. Hardware
    s = prs.slides.add_slide(blank)
    add_header(s, 5, TOTAL, "硬件平台：正点原子 ATK-DNESP32S3 全板载集成", "零外接扩展板，完整调动 12 类板载元件构成工业级终端", "主讲：成员一", C_CYAN)
    rows = [
        ("振动模态感知", "QMA6100P 三轴加速度计 (I2C0 0x12)", "配置为 ±4G (2048 LSB/g) 200Hz 带宽，精准捕捉微小机械振动与冲击"),
        ("声学模态感知", "ES8388 编解码器 + 板载 MIC & 喇叭", "16kHz 全双工 I2S0：MIC 采集 0~8kHz 异响，喇叭合成多级工业告警音"),
        ("全中文显示", "1.3 寸 ST7789 IPS 彩屏 (SPI2 40MHz)", "180° 手持正屏修正 (+80 显存偏移) + 自研 16×16 中文点阵 5 视图"),
        ("防误触与消警", "AP3216C 光感接近 + RV1 蓝色电位器", "手掌靠近非接触一键消警静音；旋钮无级调节 1.8σ~5.0σ 告警灵敏度"),
        ("控制与指示", "XL9555 (I2C0 0x20) + KEY0~3 + 蜂鸣器", "4 按键短长按状态机、声光告警联动、LCD 复位与背光电源管理"),
        ("故障黑匣子", "MicroSD (TF) 卡槽 (共享 SPI2)", "自动/手动记录含 64 点波形与双路频谱的 CSV 文件，无卡优雅降级"),
    ]
    for i, (c1, c2, c3) in enumerate(rows):
        y = 1.48 + i * 0.88; bgc = C_CARD if i % 2 == 0 else C_CARD2
        add_box(s, 0.65, y, 2.2, 0.76, fill=bgc, bd=C_BORDER, radius=False)
        add_box(s, 2.88, y, 4.1, 0.76, fill=bgc, bd=C_BORDER, radius=False)
        add_box(s, 7.01, y, 5.7, 0.76, fill=bgc, bd=C_BORDER, radius=False)
        add_text(s, 0.75, y + 0.18, 2.0, 0.4, c1, size=14, color=C_CYAN, bold=True)
        add_text(s, 2.98, y + 0.18, 3.9, 0.4, c2, size=13, color=C_WHITE, bold=True)
        add_text(s, 7.12, y + 0.18, 5.5, 0.45, c3, size=13, color=C_TEXT)

    # 6. Engineering challenges
    s = prs.slides.add_slide(blank)
    add_header(s, 6, TOTAL, "硬件底层三大工程难点与解决方案", "确保高频率声振采集、刷屏、写卡与 Wi-Fi 大屏并发不卡顿", "主讲：成员一", C_CYAN)
    cards = [
        ("难点一：I2C0 与 SPI2 总线并发仲裁",
         [("I2C0 互斥保护", "Core 1 以 100Hz 读 QMA6100P，Core 0 以 50Hz 扫 XL9555/AP3216C，通过 FreeRTOS 互斥锁保证零总线死锁。"),
          ("SPI2 原子仲裁", "40MHz ST7789 刷屏与 16MHz TF 卡落盘黑匣子共用 SPI2，通过 g_spi2_mutex 串行化，杜绝花屏与写坏文件。")], C_CYAN),
        ("难点二：ES8388 全双工防啸叫与真实声压",
         [("切断模拟直通", "配置混音器 0x27/0x2A=0x90 阻断 MIC 直接旁路到喇叭，彻底消除声学反馈啸叫。"),
          ("关闭硬件 ALC", "写入 0x12=0x00 禁用自动增益，保证测得的 dBFS 声压忠实反映设备异响强弱。")], C_GREEN),
        ("难点三：正屏显存偏移与全中文渲染",
         [("180° 手持正屏", "设置 ST7789 MADCTL=0xC0 并补齐 +80 行 GRAM 偏移，正拿板子画面清晰正立。"),
          ("自动扫描中文字库", "Python 脚本扫描源码自动生成 16×16 锐利点阵，UTF-8 二分查表毫秒级渲染，零外部字库依赖。")], C_AMBER),
    ]
    for i, (ct, bl, col) in enumerate(cards):
        x = 0.60 + i * 4.12
        add_box(s, x, 1.50, 3.90, 5.20, fill=C_CARD, bd=col)
        add_text(s, x + 0.18, 1.70, 3.55, 0.55, ct, size=16.5, color=col, bold=True)
        add_bullets(s, x + 0.18, 2.38, 3.55, 4.10, bl, size=13.5, space_after=11)

    # 7. Dual-modal sensing timeline
    s = prs.slides.add_slide(blank)
    add_header(s, 7, TOTAL, "声振双模态同步采集与无冲突数字孪生优势", "无需切换射频模式：端侧监测与电脑数字孪生大屏 100% 同步实时运行", "主讲：成员一", C_CYAN)
    add_box(s, 0.65, 1.60, 12.05, 2.25, fill=C_CARD2, bd=C_CYAN)
    add_text(s, 0.90, 1.76, 11.5, 0.4, "全链路数据流（0.1 秒端到端闭环）", size=17, color=C_CYAN, bold=True)
    add_text(s, 0.90, 2.28, 11.5, 1.35,
             "QMA6100P (100Hz 三轴) ──▶ EMA 剥离重力 ──▶ 64点振动 FFT (0~50Hz)  ──┐\n"
             "                                                                          ├──▶ 6维融合特征 ──▶ Welford Z-Score ──▶ 5类故障诊断\n"
             "ES8388 MIC (16kHz)    ──▶ 汉宁窗降泄漏 ──▶ 256点声学 FFT (0~8kHz) ──┘                         ├──▶ 1.3寸中文彩屏 & 声光告警\n"
             "                                                                                               └──▶ Wi-Fi 数字孪生大屏 & 黑匣子 CSV",
             size=13.2, color=C_GREEN)

    add_box(s, 0.65, 4.15, 5.85, 2.50, fill=C_CARD, bd=C_GREEN)
    add_text(s, 0.88, 4.35, 5.4, 0.4, "8MB PSRAM 保障并发流畅", size=17, color=C_GREEN, bold=True)
    add_bullets(s, 0.88, 4.85, 5.4, 1.6, [
        ("115KB 离屏显存", "完全存放在外部 OPI PSRAM，片内 SRAM 充裕。"),
        ("零阻塞交互", "Wi-Fi SoftAP 与 Core 1 声振采集物理独立，互不干扰。"),
    ], size=13.8)

    add_box(s, 6.80, 4.15, 5.85, 2.50, fill=C_CARD, bd=C_AMBER)
    add_text(s, 7.03, 4.35, 5.4, 0.4, "为什么极适合现场答辩演示？", size=17, color=C_AMBER, bold=True)
    add_bullets(s, 7.03, 4.85, 5.4, 1.6, [
        ("无需真实工业电机", "桌面静置学习 4 秒，轻敲模拟机械松动、吹哨模拟轴承异响！"),
        ("大屏零延迟同步", "评委同时看到板端中文屏幕 + 投影大屏波形曲线跳变！"),
    ], size=13.8)

    # 8. Dual FFT features
    s = prs.slides.add_slide(blank)
    add_header(s, 8, TOTAL, "核心算法一：双模态实时 FFT 与 6 维物理特征提取", "从时域冲击指标到频域轴承高频磨损带，构建可解释的工业特征空间", "主讲：成员二", C_GREEN)
    add_box(s, 0.65, 1.55, 5.85, 5.10, fill=C_CARD, bd=C_CYAN)
    add_text(s, 0.88, 1.75, 5.4, 0.45, "振动模态：3 维机械故障特征", size=18, color=C_CYAN, bold=True)
    add_bullets(s, 0.88, 2.35, 5.4, 4.1, [
        ("① 动态振动有效值 (Vib RMS)", "剥离 1g 重力后的振动能量，反映转子偏心、不对中与底座松动程度。"),
        ("② 振动峰值与冲击因子 (Peak / Crest)", "Crest = Peak / RMS，对齿轮断齿、轴承点蚀引起的瞬态尖峰冲击极为敏感。"),
        ("③ 64点振动 FFT 主频能量 (0~50Hz)", "采用汉宁窗 + 原地 Radix-2 FFT，定位转轴基频及倍频共振能量。"),
    ], size=14, space_after=12)

    add_box(s, 6.80, 1.55, 5.85, 5.10, fill=C_CARD, bd=C_AMBER)
    add_text(s, 7.03, 1.75, 5.4, 0.45, "声学模态：3 维异响磨损特征", size=18, color=C_AMBER, bold=True)
    add_bullets(s, 7.03, 2.35, 5.4, 4.1, [
        ("④ 声学有效声压 (dBFS)", "衡量设备整体运行噪声水平，捕捉异常撞击、干摩擦与啸叫。"),
        ("⑤ 高频能量占比 (HF Ratio, 2~8kHz)", "轴承早期润滑不足或金属微摩擦会率先激发 2~8kHz 高频声发射！"),
        ("⑥ 频谱质心 (Spectral Centroid)", "能量加权平均频率，当设备从低沉嗡鸣变为尖锐嘶鸣时质心显著上移。"),
    ], size=14, space_after=12)

    # 9. Welford Online Learning & Fusion
    s = prs.slides.add_slide(blank)
    add_header(s, 9, TOTAL, "核心算法二：Welford 端侧自学习与多模态融合诊断", "开机 4 秒自适应任意设备工况，彻底摆脱“必须提前标定样本”的痛点", "主讲：成员二", C_GREEN)
    add_box(s, 0.65, 1.55, 5.85, 5.10, fill=C_CARD, bd=C_GREEN)
    add_text(s, 0.88, 1.75, 5.4, 0.45, "Welford 在线基线自学习算法", size=17.5, color=C_GREEN, bold=True)
    add_bullets(s, 0.88, 2.32, 5.4, 4.1, [
        ("数值稳定零缓存", "单遍递推更新 6 维特征的均值 μ 与二阶矩 M2，无需在内存保存历史原始矩阵："),
        ("递推公式", "δ = x - μ_{n-1}\nμ_n = μ_{n-1} + δ / n\nM2_n = M2_{n-1} + δ · (x - μ_n)\nσ = max( sqrt(M2 / (n-1)), σ_min )"),
        ("物理下限防过拟合", "为每维特征设置物理最小标准差 σ_min，避免绝对安静桌面导致 σ≈0 误报警。"),
    ], size=13.5, space_after=10)

    add_box(s, 6.80, 1.55, 5.85, 5.10, fill=C_CARD, bd=C_CYAN)
    add_text(s, 7.03, 1.75, 5.4, 0.45, "多模态 Z-Score 融合与 5 类状态机", size=17.5, color=C_CYAN, bold=True)
    add_bullets(s, 7.03, 2.32, 5.4, 4.1, [
        ("模态内 RMS Z-Score", "分别计算振动异常度 Z_vib 与声学异常度 Z_aud，按 0.55 / 0.45 加权融合得到综合异常度 Z_fus。"),
        ("0~100 健康度评分", "将 Z_fus 经 EMA 平滑映射为直观的 0~100 健康度得分，并绘制 60 秒演化曲线。"),
        ("5 类可解释诊断", "• 健康运行 (80~100)   • 轻微劣化 (60~79)\n• 机械振动异常 (仅 Z_vib 超阈)\n• 声学异响异常 (仅 Z_aud 超阈)\n• 复合高危故障 (双模态共振 -> 红屏报警+黑匣子)"),
    ], size=13.5, space_after=10)

    # 10. Blackbox
    s = prs.slides.add_slide(blank)
    add_header(s, 10, TOTAL, "故障黑匣子（Blackbox）自动留存与追溯", "捕捉转瞬即逝的故障瞬态，自动写入标准 CSV 供 MATLAB / Excel 离线复盘", "主讲：成员二", C_GREEN)
    add_box(s, 0.65, 1.55, 12.05, 1.85, fill=C_CARD2, bd=C_AMBER)
    add_text(s, 0.88, 1.68, 11.6, 0.38, "TF 卡 /BLACKBOX/PHM_0001.csv 标准文件格式", size=16, color=C_AMBER, bold=True)
    add_text(s, 0.88, 2.15, 11.6, 1.1,
             "# 触发原因,复合高危自动触发,健康度,34,状态,复合高危故障,融合异常度,6.42\n"
             "# 振动RMS(g),0.2840,振动峰值(g),0.6120,冲击因子,2.15,振动主频(Hz),14.1\n"
             "# 声学RMS(dBFS),-24.60,高频占比,0.612,频谱质心(Hz),3420.5,声学主频(Hz),2812.5\n"
             "idx,vib_wave_g,vib_spec_pct,aud_spec_pct  (紧随 64 点完整振动波形 + 32 频段双模态频谱)",
             size=13.2, color=C_TEXT)

    add_box(s, 0.65, 3.70, 5.85, 2.95, fill=C_CARD, bd=C_GREEN)
    add_text(s, 0.88, 3.90, 5.4, 0.4, "自动 + 手动双触发机制", size=17, color=C_GREEN, bold=True)
    add_bullets(s, 0.88, 4.40, 5.4, 2.1, [
        ("高危自动触发", "检测到「复合高危故障」时自动落盘（带 10 秒防重复写保护）。"),
        ("手动即时存证", "现场巡检人员可随时按 KEY3 或在电脑大屏一键抓拍当前故障快照。"),
    ], size=14)

    add_box(s, 6.80, 3.70, 5.85, 2.95, fill=C_CARD, bd=C_CYAN)
    add_text(s, 7.03, 3.90, 5.4, 0.4, "免拔卡无线同步下载", size=17, color=C_CYAN, bold=True)
    add_bullets(s, 7.03, 4.40, 5.4, 2.1, [
        ("网页直连下载", "大屏自动列出全部 PHM_xxxx.csv 文件及大小，点击即可流式下载。"),
        ("无卡优雅降级", "即使未插 TF 卡，内存故障事件时间轴与网页诊断报告依然完整可用。"),
    ], size=14)

    # 11. 5 Chinese LCD Views
    s = prs.slides.add_slide(blank)
    add_header(s, 11, TOTAL, "板端全中文 5 大仪器视图", "1.3 寸正立 IPS 彩屏 · 16×16 锐利中文字库 · 按 KEY0 一键巡检切换", "主讲：成员二", C_GREEN)
    views = [
        ("视图 1：健康总览", "大字显示 0~100 健康度评分、5 类中文诊断结论与振动/声学双异常度进度条。", C_GREEN),
        ("视图 2：振动频谱", "上半屏实时动态振动波形，下半屏 0~50Hz 32 段振动 FFT，显示 RMS/峰值/冲击因子。", C_CYAN),
        ("视图 3：声学频谱", "0~8kHz 32 段声学频谱（琥珀/红高亮 2~8kHz 轴承磨损带）、声压、高频比与质心。", C_AMBER),
        ("视图 4：基线模型", "可视化 6 维特征各自的实时 Z-Score 异常条，旋 RV1 电位器实时看阈值变化。", C_CYAN),
        ("视图 5：孪生黑匣", "展示数字孪生热点 ATK-PHM-Twin、192.168.4.1、TF 卡黑匣子次数与接近传感器值。", C_RED),
    ]
    for i, (vt, vd, col) in enumerate(views):
        x = 0.55 + (i % 3) * 4.15 if i < 3 else 2.60 + (i - 3) * 4.15
        y = 1.50 if i < 3 else 4.20
        add_box(s, x, y, 3.92, 2.40, fill=C_CARD, bd=col)
        add_text(s, x + 0.18, y + 0.18, 3.55, 0.42, vt, size=16.5, color=col, bold=True)
        add_text(s, x + 0.18, y + 0.72, 3.55, 1.50, vd, size=13.5, color=C_TEXT)

    # 12. Digital Twin + Live Demo
    s = prs.slides.add_slide(blank)
    add_header(s, 12, TOTAL, "全中文工业数字孪生大屏与 2 人实机演示", "电脑连 Wi-Fi「ATK-PHM-Twin」访问 192.168.4.1，400ms 同步刷新零延迟", "主讲：成员二", C_GREEN)
    add_box(s, 0.65, 1.55, 7.35, 5.10, fill=C_CARD, bd=C_CYAN)
    add_text(s, 0.88, 1.75, 6.9, 0.45, "电脑数字孪生大屏六大看板", size=18, color=C_CYAN, bold=True)
    add_bullets(s, 0.88, 2.32, 6.9, 4.15, [
        ("5 项核心 KPI 顶栏", "健康度评分、实时诊断结论、振动 RMS、声学 dBFS、高频轴承磨损占比。"),
        ("振动波形 + 0~50Hz FFT", "左波形右频谱同屏展示，敲击桌面瞬间看到冲击波与频谱柱拉起。"),
        ("0~8kHz 声学频谱图", "2~8kHz 高频磨损区以琥珀/红色高亮区分，吹哨/摩擦立竿见影。"),
        ("60 秒健康度趋势曲线", "记录设备从健康 → 劣化 → 恢复的完整健康演化轨迹。"),
        ("6 维异常度 + 远程控制", "支持网页远程点击「重新自学习基线」「手动存黑匣子」「导出中文诊断报告」。"),
    ], size=13.8, space_after=9)

    add_box(s, 8.25, 1.55, 4.45, 5.10, fill=C_CARD2, bd=C_GREEN)
    add_text(s, 8.48, 1.75, 4.0, 0.45, "2 人现场实机演示 4 步剧本", size=18, color=C_GREEN, bold=True)
    add_bullets(s, 8.48, 2.35, 4.0, 4.10, [
        ("Step 1 4秒自学习", "成员一将板子放桌面按 KEY1，4 秒学完健康基线，健康分稳居 98 分！"),
        ("Step 2 模拟机械振动", "成员一轻敲桌面/晃动板子，大屏瞬间报「机械振动异常」，振动 FFT 飙升！"),
        ("Step 3 模拟轴承异响", "成员二靠近咪头吹高频哨音，瞬间切换「声学异响异常」，高频磨损比跳红！"),
        ("Step 4 复合故障+挥手消警", "同时晃动+发声触发「复合高危故障」声光报警，挥手靠近右下角一键消警并导出报告！"),
    ], size=13.2, space_after=10)

    # 13. Summary
    s = prs.slides.add_slide(blank)
    add_header(s, 13, TOTAL, "实测技术指标与工业落地价值", "端侧边缘计算 + 零第三方库依赖 + 工业 4.0 数字孪生闭环", "主讲：成员二", C_GREEN)
    kpis = [
        ("4.0 秒", "Welford 端侧自学习时长\n自适应任意旋转机械工况", C_CYAN),
        ("100ms", "声振双模态融合推理周期\n64点振动 + 256点声学 FFT", C_GREEN),
        ("5 类", "可解释工业故障精准分类\n区分机械振动与声学异响", C_AMBER),
        ("12 类", "板载元件全协同集成\nArduino 零库依赖 CI 通过", C_RED),
    ]
    for i, (kv, kd, col) in enumerate(kpis):
        x = 0.65 + i * 3.08
        add_box(s, x, 1.65, 2.86, 2.25, fill=C_CARD, bd=col)
        add_text(s, x + 0.15, 1.90, 2.56, 0.65, kv, size=28, color=col, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.15, 2.70, 2.56, 1.0, kd, size=13, color=C_TEXT, align=PP_ALIGN.CENTER)

    add_box(s, 0.65, 4.25, 12.05, 2.45, fill=C_CARD2, bd=C_BORDER)
    add_text(s, 0.90, 4.42, 11.5, 0.42, "应用场景与后续演进", size=17, color=C_CYAN, bold=True)
    add_bullets(s, 0.90, 4.92, 11.5, 1.65, [
        ("典型落地场景", "实验室电机/水泵/风机/3D 打印机与数控主轴的低成本在线状态监测与早期故障预警。"),
        ("演进路线", "接入 MQTT 上报企业工业物联网平台、在 ESP32-S3 PIE 向量指令上部署轻量级 TinyML 轴承故障分类网络。"),
    ], size=14)

    # 14. Thank you
    s = prs.slides.add_slide(blank); set_bg(s)
    add_box(s, 0, 0, 13.333, 0.14, fill=C_GREEN, bd=None, radius=False)
    add_text(s, 1.0, 2.0, 11.333, 1.0, "感谢各位老师与评委聆听！", size=44, color=C_WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 1.0, 3.2, 11.333, 0.6, "欢迎现场体验实机与提问交流 (Q&A)", size=22, color=C_CYAN, align=PP_ALIGN.CENTER)
    add_box(s, 2.7, 4.35, 7.933, 1.45, fill=C_CARD, bd=C_BORDER)
    add_text(s, 2.9, 4.55, 7.533, 1.1,
             "开源仓库：github.com/yuanshenpalyer/atk-esp32s3-industrial-phm\n"
             "数字孪生热点：ATK-PHM-Twin（密码：12345678）  |  大屏地址：http://192.168.4.1",
             size=14.5, color=C_GREEN, align=PP_ALIGN.CENTER)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    prs.save(out_path)
    print(f"Generated Industrial PHM 2-person 14-slide PPTX: {out_path}")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "..", "docs", "智能工业声振融合故障预测终端_2人答辩PPT.pptx")
    build(out)
