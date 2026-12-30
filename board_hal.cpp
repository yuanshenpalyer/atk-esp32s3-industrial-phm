#include "board_hal.h"
#include "board_pins.h"

#include <Wire.h>
#include <SD.h>
#include <math.h>
#include "driver/i2s_std.h"

SPIClass          g_spi2(HSPI);
SemaphoreHandle_t g_spi2_mutex = nullptr;
static SemaphoreHandle_t s_i2c_mutex = nullptr;

static uint16_t s_xl_out_shadow = 0xFFFF;
static bool     s_led_on   = false;
static bool     s_qma_ok   = false;
static bool     s_ap_ok    = false;
static bool     s_sd_ok    = false;
static bool     s_audio_ok = false;

static i2s_chan_handle_t s_i2s_tx = nullptr;
static i2s_chan_handle_t s_i2s_rx = nullptr;

static uint32_t s_last_ap_ms = 0;
static float    s_pot_ema    = 0.45f;
static bool     s_hand_near  = false;

/* ==================== 线程安全 I2C0 工具 ==================== */
static bool i2c_write_bytes(uint8_t addr, uint8_t reg, const uint8_t *buf, size_t len)
{
    if (!s_i2c_mutex) return false;
    xSemaphoreTake(s_i2c_mutex, portMAX_DELAY);
    Wire.beginTransmission(addr);
    Wire.write(reg);
    if (buf && len > 0) Wire.write(buf, len);
    uint8_t rc = Wire.endTransmission();
    xSemaphoreGive(s_i2c_mutex);
    return (rc == 0);
}

static bool i2c_write_byte(uint8_t addr, uint8_t reg, uint8_t val)
{
    return i2c_write_bytes(addr, reg, &val, 1);
}

static bool i2c_read_bytes(uint8_t addr, uint8_t reg, uint8_t *buf, size_t len)
{
    if (!s_i2c_mutex || !buf || len == 0) return false;
    xSemaphoreTake(s_i2c_mutex, portMAX_DELAY);
    Wire.beginTransmission(addr);
    Wire.write(reg);
    uint8_t rc = Wire.endTransmission(false);
    size_t got = 0;
    if (rc == 0) {
        got = Wire.requestFrom((int)addr, (int)len, (int)true);
        for (size_t i = 0; i < got && i < len; i++) buf[i] = Wire.read();
    }
    xSemaphoreGive(s_i2c_mutex);
    return (rc == 0 && got == len);
}

/* ==================== XL9555 IO 扩展芯片 ==================== */
static bool xl9555_init(void)
{
    uint8_t dummy[2];
    if (!i2c_read_bytes(ADDR_XL9555, 0x00, dummy, 2)) return false;
    s_xl_out_shadow = 0xFFFFU & ~XL_SLCD_PWR;
    uint8_t out_b[2] = {(uint8_t)(s_xl_out_shadow & 0xFF), (uint8_t)(s_xl_out_shadow >> 8)};
    i2c_write_bytes(ADDR_XL9555, 0x02, out_b, 2);
    uint8_t cfg_b[2] = {(uint8_t)(XL_DIR_CFG & 0xFF), (uint8_t)(XL_DIR_CFG >> 8)};
    return i2c_write_bytes(ADDR_XL9555, 0x06, cfg_b, 2);
}

static void xl9555_write_pin(uint16_t mask, int level)
{
    if (level) s_xl_out_shadow |= mask;
    else       s_xl_out_shadow &= ~mask;
    uint8_t out_b[2] = {(uint8_t)(s_xl_out_shadow & 0xFF), (uint8_t)(s_xl_out_shadow >> 8)};
    i2c_write_bytes(ADDR_XL9555, 0x02, out_b, 2);
}

static uint16_t xl9555_read_inputs(void)
{
    uint8_t in_b[2] = {0xFF, 0xFF};
    if (!i2c_read_bytes(ADDR_XL9555, 0x00, in_b, 2)) return 0xFFFF;
    return ((uint16_t)in_b[1] << 8) | in_b[0];
}

/* ==================== ST7789 1.3寸正屏驱动 ==================== */
static inline void lcd_cmd(uint8_t c)
{
    digitalWrite(PIN_LCD_DC, LOW);
    digitalWrite(PIN_LCD_CS, LOW);
    g_spi2.transfer(c);
    digitalWrite(PIN_LCD_CS, HIGH);
}

static inline void lcd_data(const uint8_t *d, size_t n)
{
    if (!d || n == 0) return;
    digitalWrite(PIN_LCD_DC, HIGH);
    digitalWrite(PIN_LCD_CS, LOW);
    g_spi2.writeBytes(d, n);
    digitalWrite(PIN_LCD_CS, HIGH);
}

static void lcd_cmd_data(uint8_t c, const uint8_t *d, size_t n)
{
    lcd_cmd(c);
    lcd_data(d, n);
}

static void lcd_init_st7789(void)
{
    pinMode(PIN_LCD_CS, OUTPUT);
    pinMode(PIN_LCD_DC, OUTPUT);
    digitalWrite(PIN_LCD_CS, HIGH);
    digitalWrite(PIN_LCD_DC, HIGH);

    xl9555_write_pin(XL_SLCD_RST, 0); delay(50);
    xl9555_write_pin(XL_SLCD_RST, 1); delay(120);

    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    g_spi2.beginTransaction(SPISettings(40000000, MSBFIRST, SPI_MODE0));

    lcd_cmd(0x11); delay(120);
    const uint8_t madctl = LCD_MADCTL_UPRIGHT; /* 180° 手持正屏 */
    lcd_cmd_data(0x36, &madctl, 1);
    const uint8_t colmod = 0x55; lcd_cmd_data(0x3A, &colmod, 1);
    const uint8_t porch[] = {0x0C, 0x0C, 0x00, 0x33, 0x33}; lcd_cmd_data(0xB2, porch, sizeof(porch));
    const uint8_t gctrl = 0x35; lcd_cmd_data(0xB7, &gctrl, 1);
    const uint8_t vcoms = 0x19; lcd_cmd_data(0xBB, &vcoms, 1);
    const uint8_t lcm   = 0x2C; lcd_cmd_data(0xC0, &lcm, 1);
    const uint8_t vdv   = 0x01; lcd_cmd_data(0xC2, &vdv, 1);
    const uint8_t vrh   = 0x12; lcd_cmd_data(0xC3, &vrh, 1);
    const uint8_t vdvs  = 0x20; lcd_cmd_data(0xC4, &vdvs, 1);
    const uint8_t fr    = 0x0F; lcd_cmd_data(0xC6, &fr, 1);
    const uint8_t pw[]  = {0xA4, 0xA1}; lcd_cmd_data(0xD0, pw, sizeof(pw));
    const uint8_t pvgam[] = {0xD0,0x04,0x0D,0x11,0x13,0x2B,0x3F,0x54,0x4C,0x18,0x0D,0x0B,0x1F,0x23};
    const uint8_t nvgam[] = {0xD0,0x04,0x0C,0x11,0x13,0x2C,0x3F,0x44,0x51,0x2F,0x1F,0x1F,0x20,0x23};
    lcd_cmd_data(0xE0, pvgam, sizeof(pvgam));
    lcd_cmd_data(0xE1, nvgam, sizeof(nvgam));
    lcd_cmd(0x21);
    lcd_cmd(0x29);

    g_spi2.endTransaction();
    xSemaphoreGive(g_spi2_mutex);
    xl9555_write_pin(XL_SLCD_PWR, 1);
}

void hal_lcd_flush(const uint16_t *fb_be_rgb565)
{
    if (!fb_be_rgb565 || !g_spi2_mutex) return;
    const uint16_t y0 = LCD_Y_OFFSET;
    const uint16_t y1 = LCD_Y_OFFSET + LCD_H - 1;
    const uint8_t caset[4] = {0, 0, (uint8_t)((LCD_W - 1) >> 8), (uint8_t)((LCD_W - 1) & 0xFF)};
    const uint8_t raset[4] = {(uint8_t)(y0 >> 8), (uint8_t)(y0 & 0xFF), (uint8_t)(y1 >> 8), (uint8_t)(y1 & 0xFF)};

    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    g_spi2.beginTransaction(SPISettings(40000000, MSBFIRST, SPI_MODE0));
    lcd_cmd_data(0x2A, caset, 4);
    lcd_cmd_data(0x2B, raset, 4);
    lcd_cmd(0x2C);

    digitalWrite(PIN_LCD_DC, HIGH);
    digitalWrite(PIN_LCD_CS, LOW);
    const size_t chunk_px = LCD_W * 24;
    for (int i = 0; i < 10; i++) {
        g_spi2.writeBytes((const uint8_t *)(fb_be_rgb565 + i * chunk_px), chunk_px * 2);
    }
    digitalWrite(PIN_LCD_CS, HIGH);
    g_spi2.endTransaction();
    xSemaphoreGive(g_spi2_mutex);
}

/* ==================== ES8388 全双工 I2S0 (16kHz 声学采集 + 报警合成) ==================== */
static bool es8388_init_duplex(void)
{
    bool ok = true;
    ok &= i2c_write_byte(ADDR_ES8388, 0x00, 0x80);
    ok &= i2c_write_byte(ADDR_ES8388, 0x00, 0x00);
    delay(40);
    ok &= i2c_write_byte(ADDR_ES8388, 0x01, 0x58);
    ok &= i2c_write_byte(ADDR_ES8388, 0x01, 0x50);
    ok &= i2c_write_byte(ADDR_ES8388, 0x02, 0x00); /* ADC + DAC 全部上电 */
    ok &= i2c_write_byte(ADDR_ES8388, 0x03, 0x00); /* MIC 偏置 + 左右 ADC 上电 */
    ok &= i2c_write_byte(ADDR_ES8388, 0x00, 0x06);
    ok &= i2c_write_byte(ADDR_ES8388, 0x04, 0x3C); /* 输出通道使能 */
    ok &= i2c_write_byte(ADDR_ES8388, 0x08, 0x00);
    ok &= i2c_write_byte(ADDR_ES8388, 0x2B, 0x80); /* 共用 LRCK */
    /* ADC 配置: +21dB PGA 增益, 通道 1 板载咪头, 16bit I2S, MCLK/Fs=256 */
    ok &= i2c_write_byte(ADDR_ES8388, 0x09, 0x77);
    ok &= i2c_write_byte(ADDR_ES8388, 0x0A, 0x00);
    ok &= i2c_write_byte(ADDR_ES8388, 0x0C, 0x4C);
    ok &= i2c_write_byte(ADDR_ES8388, 0x0D, 0x02);
    ok &= i2c_write_byte(ADDR_ES8388, 0x10, 0x00);
    ok &= i2c_write_byte(ADDR_ES8388, 0x11, 0x00);
    ok &= i2c_write_byte(ADDR_ES8388, 0x12, 0x00); /* 关闭 ALC 保持真实声压测量 */
    /* DAC 配置: 16bit I2S, 仅走数字混音 (阻断模拟直通防啸叫!) */
    ok &= i2c_write_byte(ADDR_ES8388, 0x17, 0x18);
    ok &= i2c_write_byte(ADDR_ES8388, 0x18, 0x02);
    ok &= i2c_write_byte(ADDR_ES8388, 0x1A, 0x00);
    ok &= i2c_write_byte(ADDR_ES8388, 0x1B, 0x00);
    ok &= i2c_write_byte(ADDR_ES8388, 0x27, 0x90);
    ok &= i2c_write_byte(ADDR_ES8388, 0x2A, 0x90);
    ok &= i2c_write_byte(ADDR_ES8388, 0x2E, 25);
    ok &= i2c_write_byte(ADDR_ES8388, 0x2F, 25);
    ok &= i2c_write_byte(ADDR_ES8388, 0x30, 22);
    ok &= i2c_write_byte(ADDR_ES8388, 0x31, 22);
    if (!ok) return false;

    i2s_chan_config_t chan_cfg = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    chan_cfg.dma_desc_num = 6;
    chan_cfg.dma_frame_num = 256;
    chan_cfg.auto_clear = true;
    if (i2s_new_channel(&chan_cfg, &s_i2s_tx, &s_i2s_rx) != ESP_OK) return false;

    i2s_std_config_t std_cfg = {
        .clk_cfg = {
            .sample_rate_hz = 16000,
            .clk_src = I2S_CLK_SRC_DEFAULT,
            .mclk_multiple = I2S_MCLK_MULTIPLE_256,
        },
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO),
        .gpio_cfg = {
            .mclk = (gpio_num_t)PIN_I2S_MCLK,
            .bclk = (gpio_num_t)PIN_I2S_BCK,
            .ws   = (gpio_num_t)PIN_I2S_WS,
            .dout = (gpio_num_t)PIN_I2S_DOUT,
            .din  = (gpio_num_t)PIN_I2S_DIN,
            .invert_flags = {false, false, false},
        },
    };
    if (i2s_channel_init_std_mode(s_i2s_tx, &std_cfg) != ESP_OK) return false;
    if (i2s_channel_init_std_mode(s_i2s_rx, &std_cfg) != ESP_OK) return false;
    if (i2s_channel_enable(s_i2s_tx) != ESP_OK) return false;
    if (i2s_channel_enable(s_i2s_rx) != ESP_OK) return false;

    xl9555_write_pin(XL_SPK_EN, 0); /* 开启板载喇叭 */
    return true;
}

size_t hal_audio_read_mono(int16_t *dst_mono, size_t samples, uint32_t timeout_ms)
{
    if (!s_audio_ok || !s_i2s_rx || !dst_mono || samples == 0) return 0;
    static int16_t st_buf[512 * 2];
    size_t n = (samples > 512) ? 512 : samples;
    size_t bytes_rd = 0;
    if (i2s_channel_read(s_i2s_rx, st_buf, n * 4, &bytes_rd, pdMS_TO_TICKS(timeout_ms)) != ESP_OK) {
        return 0;
    }
    size_t frames = bytes_rd / 4;
    for (size_t i = 0; i < frames; i++) {
        dst_mono[i] = (int16_t)(((int32_t)st_buf[i * 2] + (int32_t)st_buf[i * 2 + 1]) >> 1);
    }
    return frames;
}

static void play_sine(float freq_hz, uint32_t ms, float amp)
{
    if (!s_audio_ok || !s_i2s_tx) return;
    const uint32_t sr = 16000;
    uint32_t total = (sr * ms) / 1000;
    int16_t buf[256 * 2];
    float ph = 0.0f;
    const float inc = 6.2831853f * freq_hz / (float)sr;
    uint32_t done = 0;
    while (done < total) {
        uint32_t n = (total - done > 256) ? 256 : (total - done);
        for (uint32_t i = 0; i < n; i++) {
            float env = 1.0f;
            if (done + i < 64) env = (float)(done + i) / 64.0f;
            else if (total - (done + i) < 128) env = (float)(total - (done + i)) / 128.0f;
            int16_t s = (int16_t)(sinf(ph) * env * amp * 24000.0f);
            ph += inc;
            if (ph >= 6.2831853f) ph -= 6.2831853f;
            buf[i * 2] = s;
            buf[i * 2 + 1] = s;
        }
        size_t wr = 0;
        i2s_channel_write(s_i2s_tx, buf, n * 4, &wr, pdMS_TO_TICKS(40));
        done += n;
    }
}

void hal_play_tone(phm_tone_t tone, bool muted)
{
    if (muted) return;
    switch (tone) {
    case TONE_BOOT:
        play_sine(587.33f, 65, 0.50f);
        play_sine(880.00f, 95, 0.55f);
        break;
    case TONE_CLICK:
        play_sine(1200.0f, 20, 0.32f);
        break;
    case TONE_LEARN_DONE:
        play_sine(659.25f, 60, 0.50f);
        play_sine(783.99f, 60, 0.50f);
        play_sine(1046.5f, 110, 0.58f);
        break;
    case TONE_FAULT_WARN:
        play_sine(920.0f, 70, 0.55f);
        break;
    case TONE_FAULT_CRIT:
        hal_beep(35);
        play_sine(1560.0f, 80, 0.72f);
        play_sine(1040.0f, 80, 0.72f);
        break;
    }
}

/* ==================== QMA6100P 振动加速度计 & AP3216C ==================== */
static bool qma6100p_init(void)
{
    uint8_t id = 0;
    i2c_write_byte(ADDR_QMA6100P, 0x36, 0xB6); delay(5);
    i2c_write_byte(ADDR_QMA6100P, 0x36, 0x00); delay(10);
    if (!i2c_read_bytes(ADDR_QMA6100P, 0x00, &id, 1) || id != 0x90) return false;

    i2c_write_byte(ADDR_QMA6100P, 0x11, 0x80);
    i2c_write_byte(ADDR_QMA6100P, 0x11, 0x84);
    i2c_write_byte(ADDR_QMA6100P, 0x4A, 0x20);
    i2c_write_byte(ADDR_QMA6100P, 0x56, 0x01);
    i2c_write_byte(ADDR_QMA6100P, 0x5F, 0x80); delay(2);
    i2c_write_byte(ADDR_QMA6100P, 0x5F, 0x00); delay(10);
    i2c_write_byte(ADDR_QMA6100P, 0x0F, 0x02); /* +/-4G 提高工业微振动灵敏度 (2048 LSB/g) */
    i2c_write_byte(ADDR_QMA6100P, 0x10, 0x01); /* 200 Hz 带宽 */
    i2c_write_byte(ADDR_QMA6100P, 0x11, 0x84);
    return true;
}

bool hal_read_vib_xyz(float *ax, float *ay, float *az)
{
    if (!s_qma_ok) return false;
    uint8_t raw[6];
    if (!i2c_read_bytes(ADDR_QMA6100P, 0x01, raw, 6)) return false;
    int16_t rx = (int16_t)(((uint16_t)raw[1] << 8) | raw[0]) >> 2;
    int16_t ry = (int16_t)(((uint16_t)raw[3] << 8) | raw[2]) >> 2;
    int16_t rz = (int16_t)(((uint16_t)raw[5] << 8) | raw[4]) >> 2;
    /* +/-4G 量程: 2048 LSB/g */
    if (ax) *ax = (float)rx / 2048.0f;
    if (ay) *ay = (float)ry / 2048.0f;
    if (az) *az = (float)rz / 2048.0f;
    return true;
}

static bool ap3216c_init(void)
{
    uint8_t cfg = 0;
    if (!i2c_write_byte(ADDR_AP3216C, 0x00, 0x04)) return false;
    delay(30);
    i2c_write_byte(ADDR_AP3216C, 0x00, 0x03);
    return i2c_read_bytes(ADDR_AP3216C, 0x00, &cfg, 1) && (cfg == 0x03);
}

bool hal_init_all(void)
{
    pinMode(PIN_LED, OUTPUT);
    hal_led_set(false);
    analogReadResolution(12);
    pinMode(PIN_POT_ADC, INPUT);

    s_i2c_mutex  = xSemaphoreCreateMutex();
    g_spi2_mutex = xSemaphoreCreateMutex();

    Wire.begin(PIN_I2C0_SDA, PIN_I2C0_SCL, I2C0_FREQ_HZ);
    g_spi2.begin(PIN_SPI_SCK, PIN_SPI_MISO, PIN_SPI_MOSI, -1);

    bool xl_ok = xl9555_init();
    lcd_init_st7789();
    s_qma_ok   = qma6100p_init();
    s_ap_ok    = ap3216c_init();
    s_audio_ok = es8388_init_duplex();

    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    s_sd_ok = SD.begin(PIN_SD_CS, g_spi2, 16000000);
    if (s_sd_ok && !SD.exists("/BLACKBOX")) SD.mkdir("/BLACKBOX");
    xSemaphoreGive(g_spi2_mutex);

    Serial.printf("[HAL] XL9555:%d QMA:%d AP3216:%d ES8388:%d SD:%d\n",
                  xl_ok, s_qma_ok, s_ap_ok, s_audio_ok, s_sd_ok);
    return xl_ok;
}

void hal_led_set(bool on) { s_led_on = on; digitalWrite(PIN_LED, on ? LOW : HIGH); }
void hal_led_toggle(void) { hal_led_set(!s_led_on); }
void hal_beep(uint32_t ms) { xl9555_write_pin(XL_BEEP, 0); delay(ms); xl9555_write_pin(XL_BEEP, 1); }
bool hal_sd_is_ready(void) { return s_sd_ok; }

void hal_sd_refresh_space(hal_sensors_t *out)
{
    if (!out) return;
    out->sd_ok = s_sd_ok;
    if (!s_sd_ok || !g_spi2_mutex) return;
    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    uint64_t tot = SD.totalBytes(), used = SD.usedBytes();
    xSemaphoreGive(g_spi2_mutex);
    out->sd_total_mb = (uint32_t)(tot / (1024ULL * 1024ULL));
    out->sd_free_mb  = (uint32_t)((tot > used ? (tot - used) : 0) / (1024ULL * 1024ULL));
}

typedef struct { bool pressed; bool long_fired; uint32_t start_ms; } kfsm_t;
static kfsm_t s_kf[4] = {};

key_event_t hal_poll_keys(uint32_t now_ms)
{
    static const uint16_t masks[4] = {XL_KEY0, XL_KEY1, XL_KEY2, XL_KEY3};
    static const key_event_t sh[4] = {KEY_EV_0_SHORT, KEY_EV_1_SHORT, KEY_EV_2_SHORT, KEY_EV_3_SHORT};
    static const key_event_t lg[4] = {KEY_EV_0_LONG,  KEY_EV_1_LONG,  KEY_EV_2_LONG,  KEY_EV_3_LONG};
    uint16_t raw = xl9555_read_inputs();
    key_event_t ev = KEY_EV_NONE;
    for (int i = 0; i < 4; i++) {
        bool down = ((raw & masks[i]) == 0);
        if (down && !s_kf[i].pressed) {
            s_kf[i].pressed = true; s_kf[i].long_fired = false; s_kf[i].start_ms = now_ms;
        } else if (down && s_kf[i].pressed) {
            if (!s_kf[i].long_fired && (now_ms - s_kf[i].start_ms >= 650)) {
                s_kf[i].long_fired = true; ev = lg[i];
            }
        } else if (!down && s_kf[i].pressed) {
            s_kf[i].pressed = false;
            if (!s_kf[i].long_fired && (now_ms - s_kf[i].start_ms >= 35)) ev = sh[i];
        }
    }
    return ev;
}

void hal_update_slow_sensors(hal_sensors_t *out, uint32_t now_ms)
{
    if (!out) return;
    out->qma_ok   = s_qma_ok;
    out->ap_ok    = s_ap_ok;
    out->audio_ok = s_audio_ok;
    out->sd_ok    = s_sd_ok;

    if (s_ap_ok && (now_ms - s_last_ap_ms >= 140)) {
        s_last_ap_ms = now_ms;
        uint8_t b[6] = {};
        bool ok = true;
        for (int i = 0; i < 6; i++) {
            if (!i2c_read_bytes(ADDR_AP3216C, (uint8_t)(0x0A + i), &b[i], 1)) { ok = false; break; }
        }
        if (ok) {
            out->als_raw = ((uint16_t)b[3] << 8) | b[2];
            out->ps_raw  = (b[4] & 0x40) ? 0 : (((uint16_t)(b[5] & 0x3F) << 4) | (b[4] & 0x0F));
            if (!s_hand_near && out->ps_raw > 260) s_hand_near = true;
            else if (s_hand_near && out->ps_raw < 140) s_hand_near = false;
            out->hand_near = s_hand_near;
        }
    }

    int sum = 0;
    for (int i = 0; i < 4; i++) sum += analogRead(PIN_POT_ADC);
    float norm = (sum / 4.0f) / 4095.0f;
    s_pot_ema = 0.80f * s_pot_ema + 0.20f * norm;
    out->pot_norm = s_pot_ema;
}
