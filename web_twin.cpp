#include "web_twin.h"
#include "board_hal.h"
#include "phm_engine.h"
#include "blackbox_logger.h"

#include <WiFi.h>
#include <WebServer.h>
#include <SD.h>

static WebServer s_srv(80);
static twin_action_cb_t s_cb = nullptr;

static const char k_twin_html[] PROGMEM = R"HTML(
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>智能工业声振融合故障预测数字孪生大屏</title>
<style>
  :root{--bg:#070c14;--card:#0f1826;--bd:#1f334a;--txt:#e6f0fa;--mut:#7c96b2;--cy:#00e0ff;--gr:#00ff88;--am:#ffc400;--rd:#ff4058;}
  *{box-sizing:border-box;margin:0;padding:0;font-family:"Microsoft YaHei","PingFang SC",sans-serif;}
  body{background:var(--bg);color:var(--txt);padding:16px;}
  header{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px 20px;margin-bottom:14px;}
  .title{font-size:20px;font-weight:700;color:var(--cy);}
  .sub{font-size:12px;color:var(--mut);margin-top:3px;}
  .btn{background:#16283e;color:var(--txt);border:1px solid var(--bd);border-radius:8px;padding:8px 14px;cursor:pointer;font-size:13px;}
  .btn:hover{border-color:var(--cy);color:var(--cy);}
  .kpi-row{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:14px;}
  @media(max-width:900px){.kpi-row{grid-template-columns:repeat(2,1fr);}}
  .kpi{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:14px;text-align:center;}
  .kpi .val{font-size:26px;font-weight:800;color:var(--gr);}
  .kpi .lbl{font-size:12px;color:var(--mut);margin-top:4px;}
  .grid{display:grid;grid-template-columns:1.25fr 1fr;gap:14px;}
  @media(max-width:960px){.grid{grid-template-columns:1fr;}}
  .card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px;margin-bottom:14px;}
  .card h3{font-size:14px;color:var(--cy);margin-bottom:10px;display:flex;justify-content:space-between;}
  canvas{width:100%;background:#060b12;border:1px solid #1b2c40;border-radius:8px;display:block;}
  table{width:100%;border-collapse:collapse;font-size:12px;}
  th,td{padding:7px 8px;border-bottom:1px solid #182738;text-align:left;}
  th{color:var(--mut);}
  .tag{padding:2px 7px;border-radius:5px;font-size:11px;font-weight:700;}
  .t-warn{background:#47350a;color:var(--am);} .t-bad{background:#4c121e;color:var(--rd);}
  .bar-row{display:flex;align-items:center;gap:10px;margin:7px 0;font-size:12px;}
  .bar-bg{flex:1;height:12px;background:#060b12;border:1px solid #1b2c40;border-radius:6px;overflow:hidden;}
  .bar-fg{height:100%;background:var(--gr);transition:width .2s;}
  a.dl{color:var(--cy);text-decoration:none;font-weight:600;}
</style>
</head>
<body>
<header>
  <div>
    <div class="title">正点原子 ESP32-S3 // 工业声振融合故障预测数字孪生大屏</div>
    <div class="sub">QMA6100P 三轴振动 FFT · ES8388 声学频谱 · Welford 端侧自学习基线 · 故障黑匣子自动落盘</div>
  </div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;">
    <button class="btn" onclick="doAct('learn')">重新自学习健康基线</button>
    <button class="btn" onclick="doAct('blackbox')">手动存一帧黑匣子</button>
    <button class="btn" onclick="exportReport()">导出中文诊断报告</button>
  </div>
</header>

<div class="kpi-row">
  <div class="kpi"><div id="kHealth" class="val">--</div><div class="lbl">设备健康度评分</div></div>
  <div class="kpi"><div id="kState" class="val" style="font-size:20px;color:var(--cy)">--</div><div class="lbl">实时诊断结论</div></div>
  <div class="kpi"><div id="kVib" class="val" style="color:var(--cy)">0.00g</div><div class="lbl">振动有效值 (RMS)</div></div>
  <div class="kpi"><div id="kAud" class="val" style="color:var(--am)">-60dB</div><div class="lbl">声学有效声压</div></div>
  <div class="kpi"><div id="kHf" class="val" style="color:var(--gr)">0%</div><div class="lbl">高频轴承磨损占比</div></div>
</div>

<div class="grid">
  <div>
    <div class="card">
      <h3><span>实时三轴动态振动波形 &amp; 0~50Hz 机械振动 FFT</span><span id="vMeta" style="font-size:12px;color:var(--mut)"></span></h3>
      <canvas id="cvVib" width="640" height="175"></canvas>
    </div>
    <div class="card">
      <h3><span>实时 0~8kHz 声学频谱（琥珀区为 2~8kHz 轴承高频磨损带）</span><span id="aMeta" style="font-size:12px;color:var(--mut)"></span></h3>
      <canvas id="cvAud" width="640" height="165"></canvas>
    </div>
    <div class="card">
      <h3><span>近 60 秒设备健康度演化趋势曲线</span><span id="tMeta" style="font-size:12px;color:var(--mut)"></span></h3>
      <canvas id="cvTrend" width="640" height="125"></canvas>
    </div>
  </div>
  <div>
    <div class="card">
      <h3><span>6 维声振融合基线 Z-Score 异常度</span><span id="zMeta" style="font-size:12px;color:var(--am)"></span></h3>
      <div id="zBars"></div>
    </div>
    <div class="card">
      <h3><span>故障预警与诊断事件时间轴</span></h3>
      <div style="max-height:190px;overflow:auto;">
        <table>
          <thead><tr><th>时间</th><th>故障类型</th><th>特征快照</th></tr></thead>
          <tbody id="tbFault"></tbody>
        </table>
      </div>
    </div>
    <div class="card">
      <h3><span>TF 卡故障黑匣子 (.csv) 下载</span><button class="btn" style="padding:3px 9px;font-size:12px;" onclick="loadFiles()">刷新</button></h3>
      <div id="bbList" style="font-size:12.5px;color:var(--mut)">加载中...</div>
    </div>
  </div>
</div>

<script>
const FEAT_NAMES = ['振动有效值','振动峰值','振动主频能','声学声压','高频磨损比','声学频谱质心'];
let lastD = null;

function drawVib(wave, spec){
  const cv = document.getElementById('cvVib'), ctx = cv.getContext('2d');
  ctx.fillStyle='#060b12'; ctx.fillRect(0,0,cv.width,cv.height);
  /* Left half: waveform, Right half: FFT */
  const hw = cv.width/2 - 8;
  ctx.strokeStyle='#182c40'; ctx.beginPath(); ctx.moveTo(0,cv.height/2); ctx.lineTo(hw,cv.height/2); ctx.stroke();
  ctx.strokeStyle='#00ff88'; ctx.lineWidth=2; ctx.beginPath();
  for(let i=0;i<wave.length;i++){
    const x = (i/(wave.length-1))*hw;
    const y = cv.height/2 - Math.max(-1,Math.min(1,wave[i]/0.8))*(cv.height*0.42);
    if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
  }
  ctx.stroke();

  const sx = hw + 16, sw = cv.width - sx - 6, bw = sw / spec.length;
  for(let i=0;i<spec.length;i++){
    const h = (spec[i]/100)*(cv.height-20);
    ctx.fillStyle = spec[i]>75 ? '#ff4058' : (spec[i]>45 ? '#ffc400' : '#00e0ff');
    ctx.fillRect(sx + i*bw, cv.height-10-h, Math.max(2,bw-2), h);
  }
}

function drawAud(spec){
  const cv = document.getElementById('cvAud'), ctx = cv.getContext('2d');
  ctx.fillStyle='#060b12'; ctx.fillRect(0,0,cv.width,cv.height);
  const bw = (cv.width-16)/spec.length;
  for(let i=0;i<spec.length;i++){
    const h = (spec[i]/100)*(cv.height-20);
    ctx.fillStyle = i>=8 ? (spec[i]>65 ? '#ff4058' : '#ffc400') : '#00e0ff';
    ctx.fillRect(8+i*bw, cv.height-10-h, Math.max(3,bw-3), h);
  }
}

function drawTrend(tr){
  const cv = document.getElementById('cvTrend'), ctx = cv.getContext('2d');
  ctx.fillStyle='#060b12'; ctx.fillRect(0,0,cv.width,cv.height);
  if(!tr || tr.length<2) return;
  ctx.strokeStyle='#00e0ff'; ctx.lineWidth=2.5; ctx.beginPath();
  for(let i=0;i<tr.length;i++){
    const x = 10 + (i/(tr.length-1))*(cv.width-20);
    const y = cv.height - 10 - (tr[i]/100)*(cv.height-20);
    if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
  }
  ctx.stroke();
}

async function poll(){
  try{
    const r = await fetch('/api/phm'); const d = await r.json(); lastD = d;
    kHealth.textContent = d.health + ' 分';
    kHealth.style.color = d.health>=80 ? 'var(--gr)' : (d.health>=60 ? 'var(--am)' : 'var(--rd)');
    kState.textContent  = d.state_name;
    kState.style.color  = d.state===5 ? 'var(--rd)' : (d.state>=2 ? 'var(--am)' : 'var(--gr)');
    kVib.textContent    = d.vib_rms.toFixed(3) + 'g';
    kAud.textContent    = d.aud_db.toFixed(1) + 'dB';
    kHf.textContent     = (d.aud_hf*100).toFixed(0) + '%';

    vMeta.textContent = `峰值 ${d.vib_peak.toFixed(2)}g · 冲击因子 ${d.vib_crest.toFixed(1)} · 主频 ${d.vib_hz.toFixed(1)}Hz`;
    aMeta.textContent = `主频 ${d.aud_hz.toFixed(0)}Hz · 质心 ${d.aud_cent.toFixed(0)}Hz`;
    zMeta.textContent = `告警阈值 ${d.thresh.toFixed(1)}σ · 融合异常度 ${d.fus_z.toFixed(2)}σ`;
    tMeta.textContent = `已采集 ${d.trend.length} 秒`;

    drawVib(d.vib_wave, d.vib_spec);
    drawAud(d.aud_spec);
    drawTrend(d.trend);

    zBars.innerHTML = d.feat_z.map((v,i) => {
      const pct = Math.min(100, (v/(d.thresh*1.6))*100);
      const col = v>=d.thresh ? '#ff4058' : (v>=d.thresh*0.65 ? '#ffc400' : '#00ff88');
      return `<div class="bar-row"><span style="width:92px">${FEAT_NAMES[i]}</span><div class="bar-bg"><div class="bar-fg" style="width:${pct}%;background:${col}"></div></div><span style="width:44px;text-align:right;color:${col}">${v.toFixed(1)}σ</span></div>`;
    }).join('');

    tbFault.innerHTML = d.faults.map(f =>
      `<tr><td>${f.ts}s</td><td><span class="tag ${f.sev===2?'t-bad':'t-warn'}">${f.label}</span></td><td>${f.detail}</td></tr>`
    ).join('') || '<tr><td colspan="3" style="color:var(--gr)">设备运行平稳，暂无故障告警</td></tr>';
  }catch(e){}
}

async function doAct(a){ await fetch('/api/cmd?act=' + a); setTimeout(loadFiles, 400); }
async function loadFiles(){
  try{
    const r = await fetch('/api/bb_list'); const d = await r.json();
    if(!d.mounted){ bbList.textContent = '未检测到 TF 卡（插入 FAT32 TF 卡即可自动落盘故障黑匣子 CSV）'; return; }
    if(!d.files.length){ bbList.textContent = 'TF 卡已挂载，暂无黑匣子记录（点击上方按钮或按板子 KEY3 保存）'; return; }
    bbList.innerHTML = d.files.map(f =>
      `<div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #182738;"><span>${f.name} (${(f.size/1024).toFixed(1)} KB)</span><a class="dl" href="/api/bb_dl?name=${encodeURIComponent(f.name)}" download>下载 CSV</a></div>`
    ).join('');
  }catch(e){}
}
function exportReport(){
  if(!lastD) return;
  const txt = [
    '=== 正点原子 ESP32-S3 工业声振融合健康诊断报告 ===',
    `设备健康度评分: ${lastD.health} / 100`,
    `实时诊断结论: ${lastD.state_name}`,
    `振动有效值(RMS): ${lastD.vib_rms.toFixed(3)} g | 峰值: ${lastD.vib_peak.toFixed(3)} g | 冲击因子: ${lastD.vib_crest.toFixed(2)}`,
    `声学有效声压: ${lastD.aud_db.toFixed(1)} dBFS | 2~8kHz 高频磨损比: ${(lastD.aud_hf*100).toFixed(1)}% | 频谱质心: ${lastD.aud_cent.toFixed(0)} Hz`,
    `声振融合异常指数: ${lastD.fus_z.toFixed(2)} σ (当前阈值 ${lastD.thresh.toFixed(1)} σ)`,
    '',
    '--- 历史故障事件 ---',
    ...lastD.faults.map(f => `[${f.ts}s] ${f.label} | ${f.detail}`)
  ].join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([txt], {type:'text/plain;charset=utf-8'}));
  a.download = '工业设备声振健康诊断报告.txt';
  a.click();
}
poll(); loadFiles();
setInterval(poll, 400);
</script>
</body>
</html>
)HTML";

static String esc_json(const char *s)
{
    String o;
    while (s && *s) {
        if (*s == '"' || *s == '\\') o += '\\';
        if ((uint8_t)*s >= 32) o += *s;
        s++;
    }
    return o;
}

static void handle_api_phm(void)
{
    phm_snapshot_t s;
    phm_get_snapshot(&s);

    String j;
    j.reserve(3072);
    j += "{\"health\":" + String(s.health_score);
    j += ",\"state\":" + String((int)s.state);
    j += ",\"state_name\":\"" + esc_json(phm_state_name_zh(s.state)) + "\"";
    j += ",\"thresh\":" + String(s.sigma_thresh, 2);
    j += ",\"vib_rms\":" + String(s.vib_rms_g, 4);
    j += ",\"vib_peak\":" + String(s.vib_peak_g, 4);
    j += ",\"vib_crest\":" + String(s.vib_crest, 2);
    j += ",\"vib_hz\":" + String(s.vib_dom_hz, 1);
    j += ",\"aud_db\":" + String(s.aud_rms_dbfs, 1);
    j += ",\"aud_hf\":" + String(s.aud_hf_ratio, 3);
    j += ",\"aud_cent\":" + String(s.aud_centroid_hz, 1);
    j += ",\"aud_hz\":" + String(s.aud_dom_hz, 1);
    j += ",\"fus_z\":" + String(s.fusion_z, 2);

    j += ",\"feat_z\":[";
    for (int i = 0; i < PHM_FEATURE_DIM; i++) {
        if (i) j += ",";
        j += String(s.feat_z[i], 2);
    }
    j += "],\"vib_wave\":[";
    for (int i = 0; i < 64; i++) {
        if (i) j += ",";
        j += String(s.vib_wave[i], 3);
    }
    j += "],\"vib_spec\":[";
    for (int i = 0; i < 32; i++) {
        if (i) j += ",";
        j += String(s.vib_spec[i]);
    }
    j += "],\"aud_spec\":[";
    for (int i = 0; i < 32; i++) {
        if (i) j += ",";
        j += String(s.aud_spec[i]);
    }
    j += "],\"trend\":[";
    for (int i = 0; i < s.trend_count; i++) {
        if (i) j += ",";
        j += String(s.health_trend[i]);
    }
    j += "],\"faults\":[";
    for (int i = 0; i < s.fault_count; i++) {
        if (i) j += ",";
        j += "{\"ts\":" + String(s.faults[i].ts_sec) +
             ",\"sev\":" + String(s.faults[i].severity) +
             ",\"label\":\"" + esc_json(s.faults[i].label) +
             "\",\"detail\":\"" + esc_json(s.faults[i].detail) + "\"}";
    }
    j += "]}";

    s_srv.sendHeader("Access-Control-Allow-Origin", "*");
    s_srv.send(200, "application/json; charset=utf-8", j);
}

static void handle_bb_dl(void)
{
    if (!s_srv.hasArg("name") || !hal_sd_is_ready()) {
        s_srv.send(400, "text/plain", "Bad Request");
        return;
    }
    String nm = s_srv.arg("name");
    if (nm.indexOf("..") >= 0 || nm.indexOf('/') >= 0 || nm.indexOf('\\') >= 0) {
        s_srv.send(400, "text/plain", "Invalid name");
        return;
    }
    xSemaphoreTake(g_spi2_mutex, portMAX_DELAY);
    File f = SD.open("/BLACKBOX/" + nm, FILE_READ);
    if (!f) {
        xSemaphoreGive(g_spi2_mutex);
        s_srv.send(404, "text/plain", "Not Found");
        return;
    }
    s_srv.sendHeader("Content-Disposition", "attachment; filename=\"" + nm + "\"");
    s_srv.streamFile(f, "text/csv");
    f.close();
    xSemaphoreGive(g_spi2_mutex);
}

void web_twin_init(twin_action_cb_t cb)
{
    s_cb = cb;
    WiFi.mode(WIFI_AP);
    WiFi.softAP(TWIN_AP_SSID, TWIN_AP_PASS);
    delay(80);

    s_srv.on("/", HTTP_GET, []() {
        s_srv.send_P(200, "text/html; charset=utf-8", k_twin_html);
    });
    s_srv.on("/api/phm", HTTP_GET, handle_api_phm);
    s_srv.on("/api/bb_list", HTTP_GET, []() {
        s_srv.send(200, "application/json", blackbox_list_json());
    });
    s_srv.on("/api/bb_dl", HTTP_GET, handle_bb_dl);
    s_srv.on("/api/cmd", HTTP_GET, []() {
        if (s_srv.hasArg("act") && s_cb) s_cb(s_srv.arg("act").c_str());
        s_srv.send(200, "text/plain", "OK");
    });
    s_srv.begin();
    Serial.printf("[TWIN] 工业数字孪生大屏已启动 -> WiFi:%s IP:%s\n",
                  TWIN_AP_SSID, WiFi.softAPIP().toString().c_str());
}

void web_twin_handle(void)
{
    s_srv.handleClient();
}
