#include "phm_engine.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static portMUX_TYPE s_phm_mux = portMUX_INITIALIZER_UNLOCKED;
static phm_snapshot_t s_snap = {};

/* 振动 100Hz 滑窗缓冲 */
static float    s_vib_ring[PHM_VIB_FFT_N] = {};
static uint8_t  s_vib_wr = 0;
static float    s_grav_ema = 1.0f;

/* Welford 在线基线统计器 (均值 + 方差) */
typedef struct {
    uint32_t n;
    float    mean[PHM_FEATURE_DIM];
    float    m2[PHM_FEATURE_DIM];
    float    std_dev[PHM_FEATURE_DIM];
} welford_t;

static welford_t s_base = {};
static bool      s_learning = true;
static uint32_t  s_last_trend_ms = 0;
static uint32_t  s_last_fault_log_ms = 0;
static float     s_health_ema = 98.0f;

/* 通用原地 Radix-2 FFT (支持 N=64 与 N=256) */
static void radix2_fft(float *re, float *im, int n)
{
    int j = 0;
    for (int i = 1; i < n; i++) {
        int bit = n >> 1;
        for (; j & bit; bit >>= 1) j ^= bit;
        j ^= bit;
        if (i < j) {
            float tr = re[i]; re[i] = re[j]; re[j] = tr;
            float ti = im[i]; im[i] = im[j]; im[j] = ti;
        }
    }
    for (int len = 2; len <= n; len <<= 1) {
        int half = len >> 1;
        float ang = -2.0f * (float)M_PI / (float)len;
        float wlen_r = cosf(ang), wlen_i = sinf(ang);
        for (int i = 0; i < n; i += len) {
            float wr = 1.0f, wi = 0.0f;
            for (int k = 0; k < half; k++) {
                int p = i + k, q = p + half;
                float tr = wr * re[q] - wi * im[q];
                float ti = wr * im[q] + wi * re[q];
                re[q] = re[p] - tr; im[q] = im[p] - ti;
                re[p] = re[p] + tr; im[p] = im[p] + ti;
                float nwr = wr * wlen_r - wi * wlen_i;
                wi = wr * wlen_i + wi * wlen_r;
                wr = nwr;
            }
        }
    }
}

static inline float clampf_v(float x, float lo, float hi)
{
    return (x < lo) ? lo : ((x > hi) ? hi : x);
}

const char *phm_state_name_zh(phm_diag_state_t st)
{
    switch (st) {
    case PHM_STATE_LEARNING:      return "基线自学习";
    case PHM_STATE_HEALTHY:       return "健康运行";
    case PHM_STATE_EARLY_WEAR:    return "轻微劣化";
    case PHM_STATE_VIB_FAULT:     return "机械振动异常";
    case PHM_STATE_AUD_FAULT:     return "声学异响异常";
    case PHM_STATE_CRIT_COMPOUND: return "复合高危故障";
    default:                      return "未知状态";
    }
}

void phm_init(void)
{
    memset(&s_snap, 0, sizeof(s_snap));
    memset(&s_base, 0, sizeof(s_base));
    s_snap.health_score = 100;
    s_snap.sigma_thresh = 3.0f;
    s_snap.state = PHM_STATE_LEARNING;
    s_learning = true;
    s_health_ema = 98.0f;
}

void phm_start_learning(void)
{
    portENTER_CRITICAL(&s_phm_mux);
    memset(&s_base, 0, sizeof(s_base));
    s_learning = true;
    s_snap.baseline_ready = false;
    s_snap.learn_progress_pct = 0;
    s_snap.state = PHM_STATE_LEARNING;
    s_health_ema = 98.0f;
    portEXIT_CRITICAL(&s_phm_mux);
    Serial.println("[PHM] 启动端侧基线自学习 (请保持设备处于正常平稳工况约 4 秒)...");
}

void phm_push_vib_sample(float ax_g, float ay_g, float az_g)
{
    float mag = sqrtf(ax_g * ax_g + ay_g * ay_g + az_g * az_g);
    s_grav_ema = 0.96f * s_grav_ema + 0.04f * mag;
    float dyn = mag - s_grav_ema;

    portENTER_CRITICAL(&s_phm_mux);
    s_vib_ring[s_vib_wr] = dyn;
    s_vib_wr = (uint8_t)((s_vib_wr + 1) & (PHM_VIB_FFT_N - 1));
    portEXIT_CRITICAL(&s_phm_mux);
}

void phm_process_audio_block(const int16_t *mono_pcm, size_t samples)
{
    if (!mono_pcm || samples < PHM_AUD_FFT_N) return;

    static float re[PHM_AUD_FFT_N];
    static float im[PHM_AUD_FFT_N];

    float sum_sq = 0.0f;
    for (int i = 0; i < PHM_AUD_FFT_N; i++) {
        float x = (float)mono_pcm[i] * (1.0f / 32768.0f);
        sum_sq += x * x;
        float win = 0.5f * (1.0f - cosf(2.0f * (float)M_PI * (float)i / (float)(PHM_AUD_FFT_N - 1)));
        re[i] = x * win;
        im[i] = 0.0f;
    }

    float rms = sqrtf(sum_sq / (float)PHM_AUD_FFT_N + 1e-12f);
    float dbfs = clampf_v(20.0f * log10f(rms + 1e-6f), -90.0f, 0.0f);

    radix2_fft(re, im, PHM_AUD_FFT_N);

    const float bin_hz = 16000.0f / (float)PHM_AUD_FFT_N; /* 62.5 Hz/bin */
    float tot_e = 1e-9f, hf_e = 0.0f, weighted_f = 0.0f;
    float peak_m = 0.0f;
    int   peak_k = 1;
    uint8_t bars[32];

    for (int k = 1; k < PHM_AUD_FFT_N / 2; k++) {
        float m = sqrtf(re[k] * re[k] + im[k] * im[k]) * (2.0f / (float)PHM_AUD_FFT_N);
        float e = m * m;
        float f = (float)k * bin_hz;
        tot_e += e;
        weighted_f += f * e;
        if (f >= 2000.0f) hf_e += e;
        if (m > peak_m) { peak_m = m; peak_k = k; }
    }

    /* 压缩 128 频点为 32 段声学显示柱 */
    for (int b = 0; b < 32; b++) {
        float max_db = -80.0f;
        for (int j = 0; j < 4; j++) {
            int k = b * 4 + j;
            if (k == 0) k = 1;
            float m = sqrtf(re[k] * re[k] + im[k] * im[k]) * (2.0f / (float)PHM_AUD_FFT_N);
            float db = 20.0f * log10f(m + 1e-6f);
            if (db > max_db) max_db = db;
        }
        float lvl = clampf_v((max_db + 74.0f) / 70.0f, 0.0f, 1.0f) * 100.0f;
        bars[b] = (uint8_t)lvl;
    }

    float hf_ratio = clampf_v(hf_e / tot_e, 0.0f, 1.0f);
    float centroid = clampf_v(weighted_f / tot_e, 0.0f, 8000.0f);
    float dom_hz   = (peak_m > 0.004f) ? ((float)peak_k * bin_hz) : 0.0f;

    portENTER_CRITICAL(&s_phm_mux);
    s_snap.aud_rms_dbfs    = 0.65f * s_snap.aud_rms_dbfs + 0.35f * dbfs;
    s_snap.aud_hf_ratio    = 0.70f * s_snap.aud_hf_ratio + 0.30f * hf_ratio;
    s_snap.aud_centroid_hz = 0.70f * s_snap.aud_centroid_hz + 0.30f * centroid;
    s_snap.aud_dom_hz      = dom_hz;
    for (int b = 0; b < 32; b++) {
        s_snap.aud_spec[b] = (uint8_t)((s_snap.aud_spec[b] * 2 + bars[b] * 3) / 5);
    }
    portEXIT_CRITICAL(&s_phm_mux);
}

static void push_fault_locked(uint8_t sev, uint8_t score, const char *label, const char *detail)
{
    s_snap.total_fault_cnt++;
    if (s_snap.fault_count < PHM_MAX_FAULTS) s_snap.fault_count++;
    for (int i = s_snap.fault_count - 1; i > 0; i--) {
        s_snap.faults[i] = s_snap.faults[i - 1];
    }
    s_snap.faults[0].ts_sec       = millis() / 1000UL;
    s_snap.faults[0].severity     = sev;
    s_snap.faults[0].health_score = score;
    snprintf(s_snap.faults[0].label, sizeof(s_snap.faults[0].label), "%s", label);
    snprintf(s_snap.faults[0].detail, sizeof(s_snap.faults[0].detail), "%s", detail);
}

void phm_evaluate(uint32_t now_ms, float pot_norm)
{
    /* 1. 提取最新 64 点振动窗口并运行 64 点振动 FFT */
    float wave[PHM_VIB_FFT_N];
    portENTER_CRITICAL(&s_phm_mux);
    uint8_t start = s_vib_wr;
    for (int i = 0; i < PHM_VIB_FFT_N; i++) {
        wave[i] = s_vib_ring[(start + i) & (PHM_VIB_FFT_N - 1)];
    }
    portEXIT_CRITICAL(&s_phm_mux);

    float sum_sq = 0.0f, pk = 0.0f;
    float re[PHM_VIB_FFT_N], im[PHM_VIB_FFT_N];
    for (int i = 0; i < PHM_VIB_FFT_N; i++) {
        float x = wave[i];
        sum_sq += x * x;
        float ax = fabsf(x);
        if (ax > pk) pk = ax;
        float win = 0.5f * (1.0f - cosf(2.0f * (float)M_PI * (float)i / (float)(PHM_VIB_FFT_N - 1)));
        re[i] = x * win;
        im[i] = 0.0f;
    }
    float vib_rms = sqrtf(sum_sq / (float)PHM_VIB_FFT_N + 1e-10f);
    float crest   = pk / (vib_rms + 0.008f);

    radix2_fft(re, im, PHM_VIB_FFT_N);
    float vib_peak_m = 0.0f;
    int   vib_peak_k = 1;
    uint8_t vspec[32];
    for (int k = 1; k < 32; k++) {
        float m = sqrtf(re[k] * re[k] + im[k] * im[k]) * (2.0f / (float)PHM_VIB_FFT_N);
        if (m > vib_peak_m) { vib_peak_m = m; vib_peak_k = k; }
        float lvl = clampf_v(m / 0.35f, 0.0f, 1.0f) * 100.0f;
        vspec[k] = (uint8_t)lvl;
    }
    vspec[0] = vspec[1] / 2;
    float vib_dom_hz = (vib_peak_m > 0.015f) ? ((float)vib_peak_k * (100.0f / (float)PHM_VIB_FFT_N)) : 0.0f;

    /* 2. 组装 6 维声振融合特征向量 */
    float feat[PHM_FEATURE_DIM];
    portENTER_CRITICAL(&s_phm_mux);
    feat[0] = vib_rms;
    feat[1] = pk;
    feat[2] = vib_peak_m;
    feat[3] = s_snap.aud_rms_dbfs;
    feat[4] = s_snap.aud_hf_ratio;
    feat[5] = s_snap.aud_centroid_hz;

    float thresh = 1.8f + (1.0f - clampf_v(pot_norm, 0.0f, 1.0f)) * 3.2f; /* 1.8σ .. 5.0σ */
    s_snap.sigma_thresh = thresh;
    s_snap.vib_rms_g    = vib_rms;
    s_snap.vib_peak_g   = pk;
    s_snap.vib_crest    = crest;
    s_snap.vib_dom_hz   = vib_dom_hz;
    memcpy(s_snap.vib_wave, wave, sizeof(wave));
    for (int i = 0; i < 32; i++) {
        s_snap.vib_spec[i] = (uint8_t)((s_snap.vib_spec[i] * 2 + vspec[i] * 3) / 5);
    }

    /* 3. Welford 端侧自学习 (采集 40 帧 ≈ 4 秒平稳基线) */
    const uint32_t LEARN_FRAMES = 40;
    if (s_learning) {
        s_base.n++;
        for (int d = 0; d < PHM_FEATURE_DIM; d++) {
            float delta = feat[d] - s_base.mean[d];
            s_base.mean[d] += delta / (float)s_base.n;
            float delta2 = feat[d] - s_base.mean[d];
            s_base.m2[d] += delta * delta2;
        }
        s_snap.learn_progress_pct = (uint8_t)((s_base.n * 100U) / LEARN_FRAMES);
        s_snap.state = PHM_STATE_LEARNING;
        s_snap.health_score = 100;

        if (s_base.n >= LEARN_FRAMES) {
            /* 设置物理最小标准差下限，防止绝对静止时 σ≈0 引起误报 */
            const float min_std[PHM_FEATURE_DIM] = {0.018f, 0.045f, 0.016f, 4.5f, 0.09f, 380.0f};
            for (int d = 0; d < PHM_FEATURE_DIM; d++) {
                float var = s_base.m2[d] / (float)(s_base.n - 1);
                float sd  = sqrtf(var);
                s_base.std_dev[d] = (sd > min_std[d]) ? sd : min_std[d];
            }
            s_learning = false;
            s_snap.baseline_ready = true;
            s_snap.learn_progress_pct = 100;
            s_snap.state = PHM_STATE_HEALTHY;
        }
        portEXIT_CRITICAL(&s_phm_mux);
        return;
    }

    /* 4. 在线多模态 Z-Score 融合推理与健康度评分 */
    float z[PHM_FEATURE_DIM];
    for (int d = 0; d < PHM_FEATURE_DIM; d++) {
        float diff = feat[d] - s_base.mean[d];
        /* 对正向增长型故障特征取正向偏离，质心取双边偏离 */
        float dz = (d == 5) ? fabsf(diff) : (diff > 0.0f ? diff : 0.0f);
        z[d] = clampf_v(dz / s_base.std_dev[d], 0.0f, 15.0f);
        s_snap.feat_z[d] = z[d];
    }

    float vib_z = sqrtf((z[0] * z[0] + z[1] * z[1] + z[2] * z[2]) / 3.0f);
    float aud_z = sqrtf((z[3] * z[3] + z[4] * z[4] + z[5] * z[5]) / 3.0f);
    float fus_z = sqrtf(0.55f * vib_z * vib_z + 0.45f * aud_z * aud_z);

    s_snap.vib_z_score = vib_z;
    s_snap.aud_z_score = aud_z;
    s_snap.fusion_z    = fus_z;

    float target_health = 100.0f - clampf_v((fus_z - 0.8f) * (58.0f / thresh), 0.0f, 100.0f);
    s_health_ema = 0.72f * s_health_ema + 0.28f * target_health;
    uint8_t h_score = (uint8_t)clampf_v(s_health_ema, 0.0f, 100.0f);
    s_snap.health_score = h_score;

    bool vib_bad = (vib_z >= thresh);
    bool aud_bad = (aud_z >= thresh);

    phm_diag_state_t st = PHM_STATE_HEALTHY;
    if (vib_bad && aud_bad)        st = PHM_STATE_CRIT_COMPOUND;
    else if (vib_bad)              st = PHM_STATE_VIB_FAULT;
    else if (aud_bad)              st = PHM_STATE_AUD_FAULT;
    else if (h_score < 80)         st = PHM_STATE_EARLY_WEAR;
    s_snap.state = st;

    /* 5. 记录故障事件时间轴 (3 秒防抖) */
    if ((st == PHM_STATE_VIB_FAULT || st == PHM_STATE_AUD_FAULT || st == PHM_STATE_CRIT_COMPOUND) &&
        (now_ms - s_last_fault_log_ms >= 3000)) {
        s_last_fault_log_ms = now_ms;
        char det[56];
        snprintf(det, sizeof(det), "振:%.2fg(%.1fσ) 声:%.0fdB(%.1fσ)",
                 vib_rms, vib_z, s_snap.aud_rms_dbfs, aud_z);
        push_fault_locked((st == PHM_STATE_CRIT_COMPOUND) ? 2 : 1, h_score, phm_state_name_zh(st), det);
    }

    /* 6. 每秒追加健康度趋势点 */
    if (now_ms - s_last_trend_ms >= 1000) {
        s_last_trend_ms = now_ms;
        if (s_snap.trend_count < PHM_TREND_LEN) {
            s_snap.health_trend[s_snap.trend_count++] = h_score;
        } else {
            memmove(s_snap.health_trend, s_snap.health_trend + 1, PHM_TREND_LEN - 1);
            s_snap.health_trend[PHM_TREND_LEN - 1] = h_score;
        }
    }

    portEXIT_CRITICAL(&s_phm_mux);
}

void phm_get_snapshot(phm_snapshot_t *out)
{
    if (!out) return;
    portENTER_CRITICAL(&s_phm_mux);
    *out = s_snap;
    portEXIT_CRITICAL(&s_phm_mux);
}
