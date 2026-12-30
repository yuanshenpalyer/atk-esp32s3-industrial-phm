#include "ui_zh.h"
#include "board_pins.h"
#include "blackbox_logger.h"
#include "zh_font16.h"

#include <esp_heap_caps.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

static uint16_t *s_fb = nullptr;

static inline uint16_t rgb565_be(uint8_t r, uint8_t g, uint8_t b)
{
    uint16_t c = (uint16_t)(((r & 0xF8U) << 8) | ((g & 0xFCU) << 3) | (b >> 3));
    return (uint16_t)((c >> 8) | (c << 8));
}

#define COL_BG      rgb565_be(8, 13, 20)
#define COL_PANEL   rgb565_be(16, 26, 40)
#define COL_BORDER  rgb565_be(44, 70, 98)
#define COL_GRID    rgb565_be(24, 42, 58)
#define COL_TEXT    rgb565_be(232, 240, 250)
#define COL_MUTED   rgb565_be(130, 152, 176)
#define COL_CYAN    rgb565_be(0, 224, 255)
#define COL_GREEN   rgb565_be(0, 255, 136)
#define COL_AMBER   rgb565_be(255, 196, 0)
#define COL_RED     rgb565_be(255, 62, 86)
#define COL_WHITE   rgb565_be(255, 255, 255)

static const uint8_t k_ascii5x7[95][5] = {
    {0x00,0x00,0x00,0x00,0x00},{0x00,0x00,0x5F,0x00,0x00},{0x00,0x07,0x00,0x07,0x00},
    {0x14,0x7F,0x14,0x7F,0x14},{0x24,0x2A,0x7F,0x2A,0x12},{0x23,0x13,0x08,0x64,0x62},
    {0x36,0x49,0x55,0x22,0x50},{0x00,0x05,0x03,0x00,0x00},{0x00,0x1C,0x22,0x41,0x00},
    {0x00,0x41,0x22,0x1C,0x00},{0x14,0x08,0x3E,0x08,0x14},{0x08,0x08,0x3E,0x08,0x08},
    {0x00,0x50,0x30,0x00,0x00},{0x08,0x08,0x08,0x08,0x08},{0x00,0x60,0x60,0x00,0x00},
    {0x20,0x10,0x08,0x04,0x02},{0x3E,0x51,0x49,0x45,0x3E},{0x00,0x42,0x7F,0x40,0x00},
    {0x42,0x61,0x51,0x49,0x46},{0x21,0x41,0x45,0x4B,0x31},{0x18,0x14,0x12,0x7F,0x10},
    {0x27,0x45,0x45,0x45,0x39},{0x3C,0x4A,0x49,0x49,0x30},{0x01,0x71,0x09,0x05,0x03},
    {0x36,0x49,0x49,0x49,0x36},{0x06,0x49,0x49,0x29,0x1E},{0x00,0x36,0x36,0x00,0x00},
    {0x00,0x56,0x36,0x00,0x00},{0x08,0x14,0x22,0x41,0x00},{0x14,0x14,0x14,0x14,0x14},
    {0x00,0x41,0x22,0x14,0x08},{0x02,0x01,0x51,0x09,0x06},{0x32,0x49,0x79,0x41,0x3E},
    {0x7E,0x11,0x11,0x11,0x7E},{0x7F,0x49,0x49,0x49,0x36},{0x3E,0x41,0x41,0x41,0x22},
    {0x7F,0x41,0x41,0x22,0x1C},{0x7F,0x49,0x49,0x49,0x41},{0x7F,0x09,0x09,0x09,0x01},
    {0x3E,0x41,0x49,0x49,0x7A},{0x7F,0x08,0x08,0x08,0x7F},{0x00,0x41,0x7F,0x41,0x00},
    {0x20,0x40,0x41,0x3F,0x01},{0x7F,0x08,0x14,0x22,0x41},{0x7F,0x40,0x40,0x40,0x40},
    {0x7F,0x02,0x0C,0x02,0x7F},{0x7F,0x04,0x08,0x10,0x7F},{0x3E,0x41,0x41,0x41,0x3E},
    {0x7F,0x09,0x09,0x09,0x06},{0x3E,0x41,0x51,0x21,0x5E},{0x7F,0x09,0x19,0x29,0x46},
    {0x46,0x49,0x49,0x49,0x31},{0x01,0x01,0x7F,0x01,0x01},{0x3F,0x40,0x40,0x40,0x3F},
    {0x1F,0x20,0x40,0x20,0x1F},{0x3F,0x40,0x38,0x40,0x3F},{0x63,0x14,0x08,0x14,0x63},
    {0x07,0x08,0x70,0x08,0x07},{0x61,0x51,0x49,0x45,0x43},{0x00,0x7F,0x41,0x41,0x00},
    {0x02,0x04,0x08,0x10,0x20},{0x00,0x41,0x41,0x7F,0x00},{0x04,0x02,0x01,0x02,0x04},
    {0x40,0x40,0x40,0x40,0x40},{0x00,0x01,0x02,0x04,0x00},{0x20,0x54,0x54,0x54,0x78},
    {0x7F,0x48,0x44,0x44,0x38},{0x38,0x44,0x44,0x44,0x20},{0x38,0x44,0x44,0x48,0x7F},
    {0x38,0x54,0x54,0x54,0x18},{0x08,0x7E,0x09,0x01,0x02},{0x0C,0x52,0x52,0x52,0x3E},
    {0x7F,0x08,0x04,0x04,0x78},{0x00,0x44,0x7D,0x40,0x00},{0x20,0x40,0x44,0x3D,0x00},
    {0x7F,0x10,0x28,0x44,0x00},{0x00,0x41,0x7F,0x40,0x00},{0x7C,0x04,0x18,0x04,0x78},
    {0x7C,0x08,0x04,0x04,0x78},{0x38,0x44,0x44,0x44,0x38},{0x7C,0x14,0x14,0x14,0x08},
    {0x08,0x14,0x14,0x18,0x7C},{0x7C,0x08,0x04,0x04,0x08},{0x48,0x54,0x54,0x54,0x20},
    {0x04,0x3F,0x44,0x40,0x20},{0x3C,0x40,0x40,0x20,0x7C},{0x1C,0x20,0x40,0x20,0x1C},
    {0x3C,0x40,0x30,0x40,0x3C},{0x44,0x28,0x10,0x28,0x44},{0x0C,0x50,0x50,0x50,0x3C},
    {0x44,0x64,0x54,0x4C,0x44},{0x00,0x08,0x36,0x41,0x00},{0x00,0x00,0x7F,0x00,0x00},
    {0x00,0x41,0x36,0x08,0x00},{0x10,0x08,0x08,0x10,0x08},
};

static inline void px(int x, int y, uint16_t c)
{
    if ((unsigned)x < LCD_W && (unsigned)y < LCD_H) s_fb[y * LCD_W + x] = c;
}

static void fill_rect(int x, int y, int w, int h, uint16_t c)
{
    if (x < 0) { w += x; x = 0; }
    if (y < 0) { h += y; y = 0; }
    if (x + w > LCD_W) w = LCD_W - x;
    if (y + h > LCD_H) h = LCD_H - y;
    if (w <= 0 || h <= 0) return;
    for (int r = y; r < y + h; r++) {
        uint16_t *dst = &s_fb[r * LCD_W + x];
        for (int i = 0; i < w; i++) dst[i] = c;
    }
}

static void draw_rect(int x, int y, int w, int h, uint16_t c)
{
    fill_rect(x, y, w, 1, c);
    fill_rect(x, y + h - 1, w, 1, c);
    fill_rect(x, y, 1, h, c);
    fill_rect(x + w - 1, y, 1, h, c);
}

static void draw_line(int x0, int y0, int x1, int y1, uint16_t c)
{
    int dx = abs(x1 - x0), sx = x0 < x1 ? 1 : -1;
    int dy = -abs(y1 - y0), sy = y0 < y1 ? 1 : -1;
    int err = dx + dy;
    while (true) {
        px(x0, y0, c);
        if (x0 == x1 && y0 == y1) break;
        int e2 = 2 * err;
        if (e2 >= dy) { err += dy; x0 += sx; }
        if (e2 <= dx) { err += dx; y0 += sy; }
    }
}

static void draw_ascii_char(int x, int y, char ch, uint16_t c, int scale)
{
    if (ch < 32 || ch > 126) ch = '?';
    const uint8_t *g = k_ascii5x7[ch - 32];
    for (int col = 0; col < 5; col++) {
        uint8_t bits = g[col];
        for (int row = 0; row < 7; row++) {
            if (bits & (1U << row)) {
                if (scale == 1) px(x + col, y + row, c);
                else fill_rect(x + col * scale, y + row * scale, scale, scale, c);
            }
        }
    }
}

static void draw_ascii_big(int x, int y, const char *s, uint16_t c, int scale)
{
    int cx = x;
    while (*s) { draw_ascii_char(cx, y, *s++, c, scale); cx += 6 * scale; }
}

static const uint8_t *find_zh16(uint16_t uni)
{
    int lo = 0, hi = ZH_FONT16_COUNT - 1;
    while (lo <= hi) {
        int mid = (lo + hi) >> 1;
        uint16_t v = k_zh_font16[mid].unicode;
        if (v == uni) return k_zh_font16[mid].bitmap;
        if (v < uni) lo = mid + 1;
        else         hi = mid - 1;
    }
    return nullptr;
}

static void draw_utf8(int x, int y, const char *s, uint16_t c)
{
    int cx = x;
    const uint8_t *p = (const uint8_t *)s;
    while (*p && cx < LCD_W - 4) {
        if (*p < 0x80) {
            draw_ascii_char(cx + 1, y + 4, (char)*p, c, 1);
            cx += 7; p++;
        } else if ((*p & 0xE0) == 0xC0 && p[1]) {
            cx += 7; p += 2;
        } else if ((*p & 0xF0) == 0xE0 && p[1] && p[2]) {
            uint16_t uni = ((uint16_t)(p[0] & 0x0F) << 12) |
                           ((uint16_t)(p[1] & 0x3F) << 6) |
                           (uint16_t)(p[2] & 0x3F);
            const uint8_t *bmp = find_zh16(uni);
            if (bmp) {
                for (int r = 0; r < 16; r++) {
                    uint16_t bits = ((uint16_t)bmp[r * 2] << 8) | bmp[r * 2 + 1];
                    for (int col = 0; col < 16; col++) {
                        if (bits & (1U << (15 - col))) px(cx + col, y + r, c);
                    }
                }
            } else {
                draw_rect(cx + 2, y + 2, 12, 12, c);
            }
            cx += 16; p += 3;
        } else {
            p++;
        }
    }
}

bool ui_phm_init(void)
{
    s_fb = (uint16_t *)heap_caps_calloc(LCD_W * LCD_H, sizeof(uint16_t), MALLOC_CAP_SPIRAM);
    if (!s_fb) s_fb = (uint16_t *)calloc(LCD_W * LCD_H, sizeof(uint16_t));
    return (s_fb != nullptr);
}

void ui_phm_render_boot(const char *msg_zh)
{
    if (!s_fb) return;
    fill_rect(0, 0, LCD_W, LCD_H, COL_BG);
    draw_rect(8, 8, LCD_W - 16, LCD_H - 16, COL_CYAN);
    draw_utf8(24, 52, "智能工业声振融合", COL_CYAN);
    draw_utf8(32, 80, "故障预测诊断终端", COL_GREEN);
    draw_utf8(44, 126, "正点原子", COL_AMBER);
    draw_ascii_big(114, 128, "ESP32-S3", COL_WHITE, 1);
    draw_utf8(40, 174, msg_zh, COL_TEXT);
    hal_lcd_flush(s_fb);
}

static uint16_t state_color(phm_diag_state_t st)
{
    switch (st) {
    case PHM_STATE_LEARNING:      return COL_CYAN;
    case PHM_STATE_HEALTHY:       return COL_GREEN;
    case PHM_STATE_EARLY_WEAR:    return COL_AMBER;
    case PHM_STATE_VIB_FAULT:     return COL_AMBER;
    case PHM_STATE_AUD_FAULT:     return COL_AMBER;
    case PHM_STATE_CRIT_COMPOUND: return COL_RED;
    default:                      return COL_MUTED;
    }
}

static void draw_header(const char *title_zh, const phm_snapshot_t *s, bool muted)
{
    fill_rect(0, 0, LCD_W, 24, COL_PANEL);
    fill_rect(0, 24, LCD_W, 1, COL_BORDER);
    draw_utf8(6, 4, title_zh, COL_CYAN);

    if (s->state == PHM_STATE_CRIT_COMPOUND) {
        fill_rect(134, 4, 50, 16, COL_RED);
        draw_utf8(142, 4, "告警", COL_WHITE);
    } else if (s->state == PHM_STATE_LEARNING) {
        fill_rect(134, 4, 50, 16, rgb565_be(18, 54, 78));
        draw_utf8(142, 4, "学习", COL_CYAN);
    } else {
        draw_utf8(142, 4, "监测", COL_GREEN);
    }

    if (muted) {
        fill_rect(188, 4, 46, 16, COL_AMBER);
        draw_utf8(195, 4, "静音", COL_BG);
    } else {
        draw_utf8(195, 4, "正常", COL_MUTED);
    }
}

static void draw_footer(const char *hint_zh)
{
    fill_rect(0, 220, LCD_W, 20, COL_PANEL);
    fill_rect(0, 219, LCD_W, 1, COL_BORDER);
    draw_utf8(6, 222, hint_zh, COL_MUTED);
}

/* ==================== 视图 1: 健康总览 ==================== */
static void render_health(const phm_snapshot_t *s, bool muted)
{
    draw_header("健康总览", s, muted);
    uint16_t sc = state_color(s->state);

    /* 顶部健康度大卡片 */
    fill_rect(8, 30, 224, 68, COL_PANEL);
    draw_rect(8, 30, 224, 68, sc);
    draw_utf8(16, 36, "健康评分", COL_MUTED);

    char num[12];
    if (s->state == PHM_STATE_LEARNING) {
        snprintf(num, sizeof(num), "%2u%%", (unsigned)s->learn_progress_pct);
        draw_ascii_big(16, 58, num, COL_CYAN, 3);
        draw_utf8(102, 42, "正在自学习", COL_CYAN);
        draw_utf8(102, 66, "请保持平稳", COL_MUTED);
    } else {
        snprintf(num, sizeof(num), "%3u", (unsigned)s->health_score);
        draw_ascii_big(14, 58, num, sc, 3);
        draw_utf8(98, 38, "诊断结论:", COL_MUTED);
        draw_utf8(98, 62, phm_state_name_zh(s->state), sc);
    }

    /* 双模态实时异常度进度条 */
    char buf[40];
    fill_rect(8, 104, 224, 50, COL_PANEL);
    draw_rect(8, 104, 224, 50, COL_BORDER);
    snprintf(buf, sizeof(buf), "振动异常:%.1f (%.2fg)", s->vib_z_score, s->vib_rms_g);
    draw_utf8(14, 108, buf, COL_CYAN);
    int vw = (int)((s->vib_z_score / (s->sigma_thresh * 1.6f)) * 212.0f);
    if (vw > 212) vw = 212; if (vw < 0) vw = 0;
    fill_rect(14, 132, 212, 12, COL_BG);
    fill_rect(14, 132, vw, 12, (s->vib_z_score >= s->sigma_thresh) ? COL_RED : COL_GREEN);

    fill_rect(8, 158, 224, 50, COL_PANEL);
    draw_rect(8, 158, 224, 50, COL_BORDER);
    snprintf(buf, sizeof(buf), "声学异常:%.1f (%.0fdB)", s->aud_z_score, s->aud_rms_dbfs);
    draw_utf8(14, 162, buf, COL_AMBER);
    int aw = (int)((s->aud_z_score / (s->sigma_thresh * 1.6f)) * 212.0f);
    if (aw > 212) aw = 212; if (aw < 0) aw = 0;
    fill_rect(14, 186, 212, 12, COL_BG);
    fill_rect(14, 186, aw, 12, (s->aud_z_score >= s->sigma_thresh) ? COL_RED : COL_CYAN);

    draw_footer("K0页 K1学习 K2静音 K3黑匣");
}

/* ==================== 视图 2: 振动波形与 FFT ==================== */
static void render_vib_fft(const phm_snapshot_t *s, bool muted)
{
    draw_header("振动频谱", s, muted);

    /* 上半: 动态振动时域波形 */
    const int wx = 6, wy = 28, ww = 228, wh = 76;
    fill_rect(wx, wy, ww, wh, rgb565_be(6, 15, 14));
    draw_rect(wx, wy, ww, wh, COL_BORDER);
    int mid = wy + wh / 2;
    for (int x = wx + 2; x < wx + ww - 2; x += 4) px(x, mid, COL_GRID);

    int prev_y = mid;
    for (int i = 0; i < 64; i++) {
        int x = wx + 3 + (i * (ww - 6)) / 63;
        float v = s->vib_wave[i] / 0.8f;
        if (v > 1.0f) v = 1.0f; if (v < -1.0f) v = -1.0f;
        int y = mid - (int)(v * (wh / 2 - 4));
        if (i > 0) draw_line(wx + 3 + ((i - 1) * (ww - 6)) / 63, prev_y, x, y, COL_GREEN);
        prev_y = y;
    }

    char info[44];
    snprintf(info, sizeof(info), "RMS:%.2fg 峰:%.2fg 冲:%.1f", s->vib_rms_g, s->vib_peak_g, s->vib_crest);
    draw_utf8(8, 108, info, COL_CYAN);

    /* 下半: 32 段振动 FFT (0..50 Hz) */
    const int fx = 6, fy = 128, fw = 228, fh = 86;
    fill_rect(fx, fy, fw, fh, COL_PANEL);
    draw_rect(fx, fy, fw, fh, COL_BORDER);
    int base = fy + fh - 6;
    for (int b = 0; b < 32; b++) {
        int bh = (s->vib_spec[b] * (fh - 22)) / 100;
        uint16_t col = (s->vib_spec[b] > 75) ? COL_RED : ((s->vib_spec[b] > 45) ? COL_AMBER : COL_CYAN);
        if (bh > 0) fill_rect(fx + 4 + b * 7, base - bh, 5, bh, col);
    }
    snprintf(info, sizeof(info), "主频:%.1fHz (0-50Hz)", s->vib_dom_hz);
    draw_utf8(fx + 6, fy + 2, info, COL_TEXT);

    draw_footer("K0页 K1学习 K2静音 K3黑匣");
}

/* ==================== 视图 3: 声学频谱 ==================== */
static void render_aud_fft(const phm_snapshot_t *s, bool muted)
{
    draw_header("声学频谱", s, muted);

    const int fx = 6, fy = 30, fw = 228, fh = 114;
    fill_rect(fx, fy, fw, fh, rgb565_be(10, 14, 24));
    draw_rect(fx, fy, fw, fh, COL_BORDER);
    int base = fy + fh - 6;
    for (int b = 0; b < 32; b++) {
        int bh = (s->aud_spec[b] * (fh - 24)) / 100;
        /* b >= 8 对应 2~8 kHz 轴承高频磨损区，用琥珀/红色标识 */
        uint16_t col = (b >= 8) ? ((s->aud_spec[b] > 65) ? COL_RED : COL_AMBER) : COL_CYAN;
        if (bh > 0) fill_rect(fx + 4 + b * 7, base - bh, 5, bh, col);
    }
    draw_utf8(fx + 6, fy + 3, "0-8kHz 声学频谱", COL_TEXT);

    char buf[44];
    fill_rect(6, 150, 228, 64, COL_PANEL);
    draw_rect(6, 150, 228, 64, COL_BORDER);
    snprintf(buf, sizeof(buf), "声压:%.1fdB 主频:%.0fHz", s->aud_rms_dbfs, s->aud_dom_hz);
    draw_utf8(12, 154, buf, COL_GREEN);
    snprintf(buf, sizeof(buf), "高频磨损比:%2.0f%%", s->aud_hf_ratio * 100.0f);
    draw_utf8(12, 174, buf, (s->aud_hf_ratio > 0.45f) ? COL_RED : COL_AMBER);
    snprintf(buf, sizeof(buf), "频谱质心:%.0fHz", s->aud_centroid_hz);
    draw_utf8(12, 194, buf, COL_MUTED);

    draw_footer("K0页 K1学习 K2静音 K3黑匣");
}

/* ==================== 视图 4: 6维自学习基线异常度 ==================== */
static void render_baseline(const phm_snapshot_t *s, bool muted)
{
    draw_header("基线模型", s, muted);

    char hdr[40];
    snprintf(hdr, sizeof(hdr), "阈值:%.1f 融合:%.1f", s->sigma_thresh, s->fusion_z);
    draw_utf8(10, 28, hdr, COL_AMBER);

    static const char *names[PHM_FEATURE_DIM] = {
        "振动有效", "振动峰值", "主频能量", "声学声压", "高频磨损", "频谱质心"
    };

    for (int i = 0; i < PHM_FEATURE_DIM; i++) {
        int y = 52 + i * 26;
        draw_utf8(8, y, names[i], COL_TEXT);
        fill_rect(80, y + 3, 114, 12, COL_PANEL);
        draw_rect(80, y + 3, 114, 12, COL_BORDER);
        int bw = (int)((s->feat_z[i] / (s->sigma_thresh * 1.8f)) * 110.0f);
        if (bw > 110) bw = 110; if (bw < 0) bw = 0;
        uint16_t col = (s->feat_z[i] >= s->sigma_thresh) ? COL_RED :
                       ((s->feat_z[i] >= s->sigma_thresh * 0.65f) ? COL_AMBER : COL_GREEN);
        if (bw > 0) fill_rect(82, y + 5, bw, 8, col);

        char zv[8];
        snprintf(zv, sizeof(zv), "%.1f", s->feat_z[i]);
        draw_ascii_big(200, y + 5, zv, col, 1);
    }

    draw_footer("旋RV1调阈值 K1重学基线");
}

/* ==================== 视图 5: 数字孪生大屏与故障黑匣子 ==================== */
static void render_twin_box(const phm_snapshot_t *s, const hal_sensors_t *sens, bool muted)
{
    draw_header("孪生黑匣", s, muted);

    fill_rect(8, 30, 224, 82, COL_PANEL);
    draw_rect(8, 30, 224, 82, COL_CYAN);
    draw_utf8(14, 34, "电脑全中文数字孪生大屏", COL_CYAN);
    draw_utf8(14, 54, "热点:ATK-PHM-Twin", COL_GREEN);
    draw_utf8(14, 74, "密码:12345678", COL_TEXT);
    draw_utf8(14, 92, "网址:192.168.4.1", COL_AMBER);

    fill_rect(8, 118, 224, 96, COL_PANEL);
    draw_rect(8, 118, 224, 96, COL_BORDER);
    draw_utf8(14, 122, "故障黑匣子与传感器", COL_AMBER);

    char line[44];
    if (sens->sd_ok) {
        char fn[24];
        blackbox_get_last_file(fn, sizeof(fn));
        snprintf(line, sizeof(line), "TF卡正常 已存%lu次", (unsigned long)blackbox_get_saved_count());
        draw_utf8(14, 144, line, COL_GREEN);
        snprintf(line, sizeof(line), "最新:%.14s", fn);
        draw_utf8(14, 164, line, COL_TEXT);
    } else {
        draw_utf8(14, 146, "TF卡未插(仅内存告警)", COL_RED);
        snprintf(line, sizeof(line), "累计告警:%lu次", (unsigned long)s->total_fault_cnt);
        draw_utf8(14, 166, line, COL_TEXT);
    }

    snprintf(line, sizeof(line), "接近:%u 光照:%u", (unsigned)sens->ps_raw, (unsigned)sens->als_raw);
    draw_utf8(14, 188, line, COL_MUTED);

    draw_footer("K0页 K3存黑匣 挥手静音");
}

void ui_phm_render(phm_view_t view,
                   const phm_snapshot_t *snap,
                   const hal_sensors_t *sens,
                   bool muted)
{
    if (!s_fb || !snap || !sens) return;
    fill_rect(0, 0, LCD_W, LCD_H, COL_BG);
    switch (view) {
    case VIEW_HEALTH:   render_health(snap, muted);          break;
    case VIEW_VIB_FFT:  render_vib_fft(snap, muted);         break;
    case VIEW_AUD_FFT:  render_aud_fft(snap, muted);         break;
    case VIEW_BASELINE: render_baseline(snap, muted);        break;
    case VIEW_TWIN_BOX: render_twin_box(snap, sens, muted);  break;
    default:            render_health(snap, muted);          break;
    }
    hal_lcd_flush(s_fb);
}
