#pragma once
#include <Arduino.h>
#include "board_hal.h"
#include "phm_engine.h"

typedef enum {
    VIEW_HEALTH = 0,    /* 1. 健康总览与故障诊断 */
    VIEW_VIB_FFT,       /* 2. 三轴振动波形与 FFT 频谱 */
    VIEW_AUD_FFT,       /* 3. 声学频谱与轴承高频磨损 */
    VIEW_BASELINE,      /* 4. 端侧自学习 6 维基线异常度 */
    VIEW_TWIN_BOX,      /* 5. 数字孪生大屏与故障黑匣子 */
    VIEW_COUNT
} phm_view_t;

bool ui_phm_init(void);
void ui_phm_render_boot(const char *msg_zh);
void ui_phm_render(phm_view_t view,
                   const phm_snapshot_t *snap,
                   const hal_sensors_t *sens,
                   bool muted);
