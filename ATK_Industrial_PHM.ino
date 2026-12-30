/**
 * ============================================================================
 *  正点原子 ATK-DNESP32S3 (N16R8) 智能工业声振融合故障预测终端 (中文版)
 *  Arduino IDE 零第三方库依赖工程 (ESP32S3 Dev Module + 16MB + OPI PSRAM)
 * ============================================================================
 *  核心功能与技术亮点：
 *   1. 双模态实时感知：Core 1 独占 100Hz 三轴振动采集 (QMA6100P) + 16kHz 声学采集 (ES8388)
 *   2. 双路实时 FFT：64 点机械振动 FFT (0~50Hz) + 256 点声学 FFT (0~8kHz 轴承高频磨损带)
 *   3. 端侧自学习基线：Welford 在线均值/方差学习 6 维特征，零云端依赖实时计算健康度与 Z-Score
 *   4. 5 类工况智能诊断：健康运行 / 轻微劣化 / 机械振动异常 / 声学异响异常 / 复合高危故障
 *   5. 故障黑匣子：自动/手动落盘 CSV 特征快照至 TF 卡 /BLACKBOX/，支持网页免拔卡下载
 *   6. 全中文实时数字孪生大屏：同步开启 Wi-Fi 热点 ATK-PHM-Twin (12345678) -> 192.168.4.1
 *
 *  物理按键说明 (右侧 KEY0 ~ KEY3)：
 *   - KEY0 短按：切换 5 个全中文画面（健康总览 / 振动频谱 / 声学频谱 / 基线模型 / 孪生黑匣）
 *   - KEY1 短按：重新启动 4 秒端侧健康基线自学习
 *   - KEY2 短按：一键静音 / 取消告警音
 *   - KEY3 短按：手动保存一帧故障黑匣子 CSV 快照到 TF 卡
 *   - 挥手靠近右下角 ALS&PS 传感器：非接触式一键消警/静音
 *   - 旋转顶部蓝色 RV1 电位器：实时调节异常灵敏度阈值 (1.8σ ~ 5.0σ)
 * ============================================================================
 */

#include <Arduino.h>
#include <Wire.h>
#include <SPI.h>
#include <FS.h>
#include <SD.h>
#include <WiFi.h>
#include <WebServer.h>

#include "board_pins.h"
#include "board_hal.h"
#include "phm_engine.h"
#include "blackbox_logger.h"
#include "ui_zh.h"
#include "web_twin.h"

static phm_view_t     g_view = VIEW_HEALTH;
static hal_sensors_t  g_sens = {};
static phm_snapshot_t g_snap = {};

static bool     g_muted = false;
static bool     g_prev_hand = false;
static bool     g_was_learning = true;
static uint32_t g_last_ui_ms = 0;
static uint32_t g_last_sens_ms = 0;
static uint32_t g_last_led_ms = 0;
static uint32_t g_last_alarm_ms = 0;
static uint32_t g_last_auto_bb_ms = 0;
static volatile bool g_req_blackbox = false;

/* ==================== Core 1: 声振双模态高速采集与推理任务 ==================== */
static void sensor_dsp_task(void *arg)
{
    (void)arg;
    static int16_t aud_buf[PHM_AUD_FFT_N];
    uint32_t last_vib_ms  = millis();
    uint32_t last_eval_ms = millis();

    while (true) {
        uint32_t now = millis();

        /* 1. 100 Hz 三轴振动高速采样 */
        if (now - last_vib_ms >= 10) {
            last_vib_ms = now;
            float ax = 0, ay = 0, az = 1.0f;
            if (hal_read_vib_xyz(&ax, &ay, &az)) {
                phm_push_vib_sample(ax, ay, az);
            }
        }

        /* 2. 16 kHz 声学采集 + 256 点声学 FFT */
        size_t got = hal_audio_read_mono(aud_buf, PHM_AUD_FFT_N, 25);
        if (got >= PHM_AUD_FFT_N) {
            phm_process_audio_block(aud_buf, PHM_AUD_FFT_N);
        }

        /* 3. 每 100 ms 运行一次振动 FFT + 6维声振融合推理 */
        now = millis();
        if (now - last_eval_ms >= 100) {
            last_eval_ms = now;
            phm_evaluate(now, g_sens.pot_norm);
        }

        vTaskDelay(pdMS_TO_TICKS(2));
    }
}

static void on_twin_action(const char *act)
{
    if (!act) return;
    if (strcmp(act, "learn") == 0) {
        phm_start_learning();
        g_was_learning = true;
    } else if (strcmp(act, "blackbox") == 0) {
        g_req_blackbox = true;
    }
}

void setup()
{
    Serial.begin(115200);
    delay(200);
    Serial.println("\n=== 正点原子 DNESP32S3 智能工业声振融合故障预测终端 ===");

    hal_init_all();
    ui_phm_init();
    ui_phm_render_boot("正在初始化声振引擎...");

    phm_init();
    blackbox_init();
    hal_sd_refresh_space(&g_sens);
    web_twin_init(on_twin_action);

    /* 将双模态高速采样与 FFT 推理绑定到 Core 1 */
    xTaskCreatePinnedToCore(sensor_dsp_task, "phm_dsp", 8192, nullptr, 10, nullptr, 1);

    ui_phm_render_boot("开始自学习健康基线...");
    hal_play_tone(TONE_BOOT, false);
    delay(400);
}

void loop()
{
    uint32_t now = millis();

    /* 1. 实时响应电脑端全中文数字孪生大屏 HTTP 请求 */
    web_twin_handle();

    /* 2. 50 Hz 慢速传感器与按键轮询 */
    if (now - g_last_sens_ms >= 20) {
        g_last_sens_ms = now;
        hal_update_slow_sensors(&g_sens, now);

        /* AP3216C 挥手非接触消警静音 */
        if (g_sens.hand_near && !g_prev_hand) {
            g_muted = !g_muted;
            hal_beep(20);
        }
        g_prev_hand = g_sens.hand_near;

        key_event_t ev = hal_poll_keys(now);
        switch (ev) {
        case KEY_EV_0_SHORT:
            g_view = (phm_view_t)((g_view + 1) % VIEW_COUNT);
            hal_play_tone(TONE_CLICK, g_muted);
            break;
        case KEY_EV_1_SHORT:
            phm_start_learning();
            g_was_learning = true;
            hal_play_tone(TONE_CLICK, g_muted);
            break;
        case KEY_EV_2_SHORT:
            g_muted = !g_muted;
            hal_beep(20);
            break;
        case KEY_EV_3_SHORT:
            g_req_blackbox = true;
            hal_play_tone(TONE_CLICK, g_muted);
            break;
        default:
            break;
        }
    }

    /* 3. 获取最新诊断快照并处理告警/黑匣子落盘 */
    phm_get_snapshot(&g_snap);

    if (g_was_learning && g_snap.baseline_ready) {
        g_was_learning = false;
        hal_play_tone(TONE_LEARN_DONE, g_muted);
    }

    if (g_req_blackbox) {
        g_req_blackbox = false;
        blackbox_dump_snapshot(&g_snap, "手动快照");
    }

    if (g_snap.state == PHM_STATE_CRIT_COMPOUND) {
        if (now - g_last_alarm_ms >= 1400) {
            g_last_alarm_ms = now;
            hal_play_tone(TONE_FAULT_CRIT, g_muted);
        }
        /* 复合高危故障自动触发黑匣子留存 (10秒防重复) */
        if (now - g_last_auto_bb_ms >= 10000) {
            g_last_auto_bb_ms = now;
            blackbox_dump_snapshot(&g_snap, "复合高危自动触发");
        }
    } else if (g_snap.state == PHM_STATE_VIB_FAULT || g_snap.state == PHM_STATE_AUD_FAULT) {
        if (now - g_last_alarm_ms >= 2200) {
            g_last_alarm_ms = now;
            hal_play_tone(TONE_FAULT_WARN, g_muted);
        }
    }

    /* 4. 1.3寸正屏全中文 UI 刷新 (~16 FPS) */
    if (now - g_last_ui_ms >= 62) {
        g_last_ui_ms = now;
        ui_phm_render(g_view, &g_snap, &g_sens, g_muted);
    }

    /* 5. 状态 LED 指示灯 (故障快闪 / 正常慢闪) */
    uint32_t led_ms = (g_snap.state >= PHM_STATE_VIB_FAULT) ? 120 : 500;
    if (now - g_last_led_ms >= led_ms) {
        g_last_led_ms = now;
        hal_led_toggle();
    }

    delay(2);
}
