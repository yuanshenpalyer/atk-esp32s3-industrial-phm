#pragma once
#include <Arduino.h>
#include <SPI.h>

typedef enum {
    KEY_EV_NONE = 0,
    KEY_EV_0_SHORT,
    KEY_EV_1_SHORT,
    KEY_EV_2_SHORT,
    KEY_EV_3_SHORT,
    KEY_EV_0_LONG,
    KEY_EV_1_LONG,
    KEY_EV_2_LONG,
    KEY_EV_3_LONG,
} key_event_t;

typedef enum {
    TONE_BOOT = 0,
    TONE_CLICK,
    TONE_LEARN_DONE,
    TONE_FAULT_WARN,
    TONE_FAULT_CRIT,
} phm_tone_t;

typedef struct {
    bool     qma_ok;
    bool     ap_ok;
    bool     audio_ok;
    bool     sd_ok;
    uint32_t sd_total_mb;
    uint32_t sd_free_mb;

    float    acc_x_g;
    float    acc_y_g;
    float    acc_z_g;
    float    acc_dyn_g;     /* 去除 1g 重力后的动态振动加速度 */
    uint16_t als_raw;
    uint16_t ps_raw;
    bool     hand_near;
    float    pot_norm;      /* 0.0 .. 1.0 */
} hal_sensors_t;

extern SPIClass          g_spi2;
extern SemaphoreHandle_t g_spi2_mutex;

bool        hal_init_all(void);
void        hal_led_set(bool on);
void        hal_led_toggle(void);
void        hal_beep(uint32_t ms);
void        hal_play_tone(phm_tone_t tone, bool muted);
void        hal_lcd_flush(const uint16_t *fb_be_rgb565);
key_event_t hal_poll_keys(uint32_t now_ms);
bool        hal_read_vib_xyz(float *ax, float *ay, float *az);
void        hal_update_slow_sensors(hal_sensors_t *out, uint32_t now_ms);
size_t      hal_audio_read_mono(int16_t *dst_mono, size_t samples, uint32_t timeout_ms);
bool        hal_sd_is_ready(void);
void        hal_sd_refresh_space(hal_sensors_t *out);
