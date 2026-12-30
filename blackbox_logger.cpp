#include "blackbox_logger.h"
#include "board_hal.h"

#include <SD.h>

static uint32_t s_saved_cnt = 0;
static char     s_last_file[32] = "无记录";

void blackbox_init(void)
{
    s_saved_cnt = 0;
    snprintf(s_last_file, sizeof(s_last_file), "无记录");
}

bool blackbox_dump_snapshot(const phm_snapshot_t *snap, const char *reason_zh)
{
    if (!snap || !hal_sd_is_ready() || !g_spi2_mutex) return false;

    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    if (!SD.exists("/BLACKBOX")) SD.mkdir("/BLACKBOX");

    char fname[32], fpath[64];
    for (int i = 1; i <= 9999; i++) {
        snprintf(fname, sizeof(fname), "PHM_%04d.csv", i);
        snprintf(fpath, sizeof(fpath), "/BLACKBOX/%s", fname);
        if (!SD.exists(fpath)) break;
    }

    File f = SD.open(fpath, FILE_WRITE);
    if (!f) {
        xSemaphoreGive(g_spi2_mutex);
        return false;
    }

    f.printf("# 正点原子 ESP32-S3 工业声振故障黑匣子快照\n");
    f.printf("# 触发原因,%s,健康度,%u,状态,%s,融合异常度,%.2f\n",
             reason_zh ? reason_zh : "手动触发",
             (unsigned)snap->health_score,
             phm_state_name_zh(snap->state),
             snap->fusion_z);
    f.printf("# 振动RMS(g),%.4f,振动峰值(g),%.4f,冲击因子,%.2f,振动主频(Hz),%.1f\n",
             snap->vib_rms_g, snap->vib_peak_g, snap->vib_crest, snap->vib_dom_hz);
    f.printf("# 声学RMS(dBFS),%.2f,高频占比,%.3f,频谱质心(Hz),%.1f,声学主频(Hz),%.1f\n",
             snap->aud_rms_dbfs, snap->aud_hf_ratio, snap->aud_centroid_hz, snap->aud_dom_hz);
    f.printf("idx,vib_wave_g,vib_spec_pct,aud_spec_pct\n");
    for (int i = 0; i < 64; i++) {
        f.printf("%d,%.4f,%u,%u\n", i, snap->vib_wave[i],
                 (unsigned)(i < 32 ? snap->vib_spec[i] : 0),
                 (unsigned)(i < 32 ? snap->aud_spec[i] : 0));
    }
    f.flush();
    f.close();
    xSemaphoreGive(g_spi2_mutex);

    s_saved_cnt++;
    snprintf(s_last_file, sizeof(s_last_file), "%s", fname);
    Serial.printf("[BLACKBOX] 故障黑匣子已落盘: %s\n", fpath);
    return true;
}

uint32_t blackbox_get_saved_count(void) { return s_saved_cnt; }

void blackbox_get_last_file(char *out, size_t max_len)
{
    if (out && max_len > 0) snprintf(out, max_len, "%s", s_last_file);
}

String blackbox_list_json(void)
{
    if (!hal_sd_is_ready()) return "{\"mounted\":false,\"files\":[]}";
    String out = "{\"mounted\":true,\"files\":[";
    bool first = true;
    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    File dir = SD.open("/BLACKBOX");
    if (dir && dir.isDirectory()) {
        File ent = dir.openNextFile();
        while (ent) {
            String nm = String(ent.name());
            int slash = nm.lastIndexOf('/');
            if (slash >= 0) nm = nm.substring(slash + 1);
            if (nm.endsWith(".csv") || nm.endsWith(".CSV")) {
                if (!first) out += ",";
                out += "{\"name\":\"" + nm + "\",\"size\":" + String((uint32_t)ent.size()) + "}";
                first = false;
            }
            ent.close();
            ent = dir.openNextFile();
        }
        dir.close();
    }
    xSemaphoreGive(g_spi2_mutex);
    out += "]}";
    return out;
}
