#pragma once
#include <Arduino.h>

#define PHM_VIB_FFT_N       64    /* 100 Hz 采样 -> 32 频点 (0..50 Hz 机械振动谱) */
#define PHM_AUD_FFT_N       256   /* 16 kHz 采样 -> 128 频点压缩为 32 段声学谱 */
#define PHM_FEATURE_DIM     6     /* 6 维声振融合特征向量 */
#define PHM_MAX_FAULTS      16
#define PHM_TREND_LEN       60    /* 近 60 秒健康度趋势曲线 */

typedef enum {
    PHM_STATE_LEARNING = 0,       /* 端侧基线自学习中 */
    PHM_STATE_HEALTHY,            /* 健康运行 (80..100) */
    PHM_STATE_EARLY_WEAR,         /* 轻微劣化 (60..79) */
    PHM_STATE_VIB_FAULT,          /* 机械振动异常 (松动/偏心/冲击) */
    PHM_STATE_AUD_FAULT,          /* 声学异响异常 (摩擦/啸叫/轴承磨损) */
    PHM_STATE_CRIT_COMPOUND,      /* 复合高危故障 (声振双模态共振告警) */
} phm_diag_state_t;

typedef struct {
    uint32_t ts_sec;
    uint8_t  severity;            /* 1=预警, 2=高危 */
    uint8_t  health_score;
    char     label[28];
    char     detail[56];
} phm_fault_event_t;

typedef struct {
    /* 诊断结论 */
    phm_diag_state_t state;
    uint8_t          health_score;       /* 0..100 健康度评分 */
    bool             baseline_ready;
    uint8_t          learn_progress_pct; /* 0..100 自学习进度 */
    float            sigma_thresh;       /* 1.8 .. 5.0 灵敏度阈值 (RV1 调节) */

    /* 振动模态实时指标 */
    float            vib_rms_g;          /* 动态振动有效值 (g) */
    float            vib_peak_g;         /* 峰值加速度 (g) */
    float            vib_crest;          /* 峰值因子 / 冲击指标 */
    float            vib_dom_hz;         /* 振动主频 (Hz) */
    float            vib_z_score;        /* 振动综合异常度 (σ) */
    float            vib_wave[64];       /* 最近 64 点动态振动波形 */
    uint8_t          vib_spec[32];       /* 0..100 振动频谱柱 */

    /* 声学模态实时指标 */
    float            aud_rms_dbfs;       /* 声学有效声压 (dBFS) */
    float            aud_hf_ratio;       /* 高频能量占比 (2~8kHz 轴承磨损指标 0..1) */
    float            aud_centroid_hz;    /* 频谱质心 (Hz) */
    float            aud_dom_hz;         /* 声学主频 (Hz) */
    float            aud_z_score;        /* 声学综合异常度 (σ) */
    uint8_t          aud_spec[32];       /* 0..100 声学频谱柱 */

    /* 6 维特征各自的 Z-Score (用于基线视图与数字孪生大屏) */
    float            feat_z[PHM_FEATURE_DIM];
    float            fusion_z;           /* 声振融合异常指数 */

    /* 历史健康趋势与故障时间轴 */
    uint8_t          health_trend[PHM_TREND_LEN];
    uint8_t          trend_count;
    phm_fault_event_t faults[PHM_MAX_FAULTS];
    uint8_t          fault_count;
    uint32_t         total_fault_cnt;
} phm_snapshot_t;

void phm_init(void);
void phm_start_learning(void);
void phm_push_vib_sample(float ax_g, float ay_g, float az_g);
void phm_process_audio_block(const int16_t *mono_pcm, size_t samples);
void phm_evaluate(uint32_t now_ms, float pot_norm);
void phm_get_snapshot(phm_snapshot_t *out);
const char *phm_state_name_zh(phm_diag_state_t st);
