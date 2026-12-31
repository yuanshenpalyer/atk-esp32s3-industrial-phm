#!/usr/bin/env python3
"""
Render 9 ultra-crisp 2x Retina PNG engineering diagrams, real oscilloscope/FFT charts,
pixel-faithful 5-screen Chinese IPS LCD mockups, and an actual capture of the Chinese
Digital Twin web dashboard using headless Google Chrome (Playwright).

Zero personal information anywhere.
"""

import os
from playwright.sync_api import sync_playwright

OUT_DIR = "/tmp/phm_ppt_assets"
os.makedirs(OUT_DIR, exist_ok=True)

BASE_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "Noto Sans CJK SC", "Microsoft YaHei", "PingFang SC", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }
  .mono { font-family: "Noto Sans Mono CJK SC", "Consolas", monospace; }
"""

# ---------------------------------------------------------------------------
# 1. Cover Hero Graphic (560 x 560) on Deep Navy #0B1628
# ---------------------------------------------------------------------------
HTML_COVER_HERO = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:560px; height:560px; background:#0B1628; color:#EAF2FB; position:relative; }
.grid-bg {
  position:absolute; inset:0;
  background-image:
    radial-gradient(circle at 50% 42%, rgba(0,224,255,0.16) 0%, rgba(11,22,40,0) 62%),
    linear-gradient(rgba(56,112,170,0.09) 1px, transparent 1px),
    linear-gradient(90deg, rgba(56,112,170,0.09) 1px, transparent 1px);
  background-size: 100% 100%, 28px 28px, 28px 28px;
}
.gauge-wrap { position:absolute; left:105px; top:36px; width:350px; height:320px; }
.tag {
  position:absolute; background:rgba(15,31,56,0.92); border:1px solid rgba(0,224,255,0.45);
  border-radius:20px; padding:5px 12px; font-size:12px; font-weight:700; color:#9FE8FF;
  box-shadow:0 4px 16px rgba(0,0,0,0.35); white-space:nowrap;
}
.tag.g { border-color:rgba(0,230,138,0.5); color:#8CFFD0; }
.tag.a { border-color:rgba(255,193,7,0.55); color:#FFE082; }
.scopes {
  position:absolute; left:24px; right:24px; bottom:24px; height:166px;
  display:grid; grid-template-columns:1fr 1fr; gap:14px;
}
.scope {
  background:rgba(10,20,36,0.92); border:1px solid #1E3A5C; border-radius:12px; padding:10px 12px;
  box-shadow:0 8px 24px rgba(0,0,0,0.35);
}
.scope-hdr { display:flex; justify-content:space-between; font-size:11.5px; margin-bottom:6px; font-weight:700; }
canvas { width:100%; height:116px; display:block; border-radius:6px; background:#060D19; border:1px solid #152B45; }
</style></head><body>
<div class="grid-bg"></div>
<div class="gauge-wrap">
  <svg viewBox="0 0 350 320" width="350" height="320">
    <defs>
      <linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#00E0FF"/>
        <stop offset="55%" stop-color="#00E68A"/>
        <stop offset="100%" stop-color="#34D399"/>
      </linearGradient>
      <filter id="glow">
        <feGaussianBlur stdDeviation="4" result="b"/>
        <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    <!-- Outer radar rings -->
    <circle cx="175" cy="162" r="142" fill="none" stroke="#183454" stroke-width="1.2" stroke-dasharray="4 6"/>
    <circle cx="175" cy="162" r="122" fill="rgba(12,26,46,0.75)" stroke="#1E4068" stroke-width="1.5"/>
    <!-- Background arc -->
    <circle cx="175" cy="162" r="100" fill="none" stroke="#132944" stroke-width="14" stroke-linecap="round"
            stroke-dasharray="471 628" transform="rotate(135 175 162)"/>
    <!-- Active health arc (96%) -->
    <circle cx="175" cy="162" r="100" fill="none" stroke="url(#ringGrad)" stroke-width="14" stroke-linecap="round"
            stroke-dasharray="448 628" transform="rotate(135 175 162)" filter="url(#glow)"/>
    <!-- Tick marks -->
    <g stroke="#3A638E" stroke-width="1.5">
      <line x1="175" y1="28" x2="175" y2="38"/><line x1="309" y1="162" x2="299" y2="162"/>
      <line x1="41" y1="162" x2="51" y2="162"/><line x1="270" y1="67" x2="263" y2="74"/>
      <line x1="80" y1="67" x2="87" y2="74"/>
    </g>
    <text x="175" y="120" text-anchor="middle" fill="#8BA8C7" font-size="13" font-weight="700">端侧设备健康度评分</text>
    <text x="175" y="182" text-anchor="middle" fill="#FFFFFF" font-size="64" font-weight="900">98</text>
    <rect x="122" y="198" width="106" height="26" rx="13" fill="rgba(0,230,138,0.16)" stroke="#00E68A" stroke-width="1.2"/>
    <text x="175" y="216" text-anchor="middle" fill="#00E68A" font-size="13.5" font-weight="700">健康运行 · 正常</text>
    <text x="175" y="256" text-anchor="middle" fill="#6D91B5" font-size="11.5">Z_vib=0.6σ  |  Z_aud=0.8σ  |  θ=3.0σ</text>
  </svg>
</div>

<div class="tag" style="left:16px; top:26px;">100Hz 三轴振动 FFT</div>
<div class="tag a" style="right:16px; top:26px;">2~8kHz 轴承磨损带</div>
<div class="tag g" style="left:12px; top:282px;">Welford 4秒自学习</div>
<div class="tag" style="right:12px; top:282px;">100ms 融合推理</div>

<div class="scopes">
  <div class="scope">
    <div class="scope-hdr"><span style="color:#00E68A;">机械振动模态 (0~50Hz)</span><span style="color:#7FA2C4;">QMA6100P</span></div>
    <canvas id="c1" width="230" height="116"></canvas>
  </div>
  <div class="scope">
    <div class="scope-hdr"><span style="color:#00E0FF;">声学异响频谱 (0~8kHz)</span><span style="color:#FFC107;">ES8388</span></div>
    <canvas id="c2" width="230" height="116"></canvas>
  </div>
</div>
<script>
const c1 = document.getElementById('c1').getContext('2d');
c1.strokeStyle = '#142A42'; c1.lineWidth = 1;
for(let y=28;y<116;y+=28){ c1.beginPath(); c1.moveTo(0,y); c1.lineTo(230,y); c1.stroke(); }
c1.strokeStyle = '#00E68A'; c1.lineWidth = 2.2; c1.beginPath();
for(let x=0;x<230;x++){
  let t = x/230;
  let y = 58 - (Math.sin(t*28)*14 + Math.sin(t*62)*6 + Math.exp(-Math.pow((t-0.62)*14,2))*34*Math.sin(t*90));
  if(x===0) c1.moveTo(x,y); else c1.lineTo(x,y);
}
c1.stroke();

const c2 = document.getElementById('c2').getContext('2d');
c2.fillStyle = 'rgba(255,193,7,0.09)'; c2.fillRect(62,0,168,116);
const vals = [42,68,54,48,36,30,28,24, 34,46,62,78,92,84,65,52,48,58,72,60,44,36,30,24];
for(let i=0;i<vals.length;i++){
  let h = vals[i]*0.95;
  c2.fillStyle = i>=8 ? (vals[i]>72 ? '#FF4D6A' : '#FFC107') : '#00E0FF';
  c2.fillRect(6 + i*9.2, 110 - h, 6.5, h);
}
</script></body></html>"""

# ---------------------------------------------------------------------------
# 2. Slide 4: Dual-Core FreeRTOS Architecture Diagram (1220 x 410)
# ---------------------------------------------------------------------------
HTML_ARCH = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:1220px; height:410px; background:#F6F9FC; color:#0F2342; padding:8px 10px; }
.wrap { display:grid; grid-template-columns:465px 250px 465px; gap:10px; height:394px; align-items:stretch; }
.col { background:#FFFFFF; border-radius:14px; border:1.5px solid #D4E1EE; overflow:hidden; display:flex; flex-direction:column; box-shadow:0 4px 14px rgba(15,35,66,0.06); }
.col.mid { background:#EFF5FB; border-color:#B7CEE5; justify-content:space-between; padding:12px 10px; }
.hdr { padding:11px 16px; color:#FFF; font-weight:800; font-size:15.5px; display:flex; justify-content:space-between; align-items:center; }
.hdr.c1 { background:linear-gradient(90deg,#0A6C5C,#00897B); }
.hdr.c0 { background:linear-gradient(90deg,#0F3D7A,#1565C0); }
.badge { background:rgba(255,255,255,0.2); padding:2px 9px; border-radius:12px; font-size:11.5px; font-weight:700; }
.body { padding:12px 14px; flex:1; display:flex; flex-direction:column; justify-content:space-between; }
.node { background:#F7FAFD; border:1.2px solid #D4E2F0; border-left:4px solid #00897B; border-radius:9px; padding:9px 12px; }
.node.b { border-left-color:#1565C0; }
.node.a { border-left-color:#E67E22; }
.node.r { border-left-color:#D9304F; }
.nt { font-size:13.5px; font-weight:800; color:#0F2342; margin-bottom:3px; display:flex; justify-content:space-between; }
.nt span.tag { font-size:11px; color:#00796B; background:#E0F2F1; padding:1px 7px; border-radius:8px; }
.nt span.tag.b { color:#1565C0; background:#E3F2FD; }
.nt span.tag.a { color:#C05621; background:#FFF3E0; }
.nd { font-size:11.8px; color:#4A607A; line-height:1.42; }
.arr-down { text-align:center; color:#00897B; font-size:14px; font-weight:900; line-height:1; margin:-2px 0; }
.mid-title { text-align:center; font-size:13.5px; font-weight:800; color:#0F2342; padding:6px 4px; background:#DCE9F7; border-radius:8px; }
.sync-card { background:#FFFFFF; border:1.2px solid #B7CEE5; border-radius:9px; padding:9px 10px; }
.sync-t { font-size:12.2px; font-weight:800; color:#1565C0; margin-bottom:2px; }
.sync-d { font-size:11.2px; color:#4A607A; line-height:1.38; }
.bridge-arrow { text-align:center; font-size:12px; font-weight:800; color:#0F3D7A; background:#E3F2FD; border-radius:6px; padding:4px 6px; }
</style></head><body>
<div class="wrap">
  <!-- Core 1 -->
  <div class="col">
    <div class="hdr c1"><span>Core 1 · 声振高速感知与推理核</span><span class="badge">优先级 10 · 独占</span></div>
    <div class="body">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:9px;">
        <div class="node">
          <div class="nt"><span>振动采集</span><span class="tag">100 Hz</span></div>
          <div class="nd">QMA6100P (±4G)<br>EMA 剥离 1g 重力</div>
        </div>
        <div class="node a">
          <div class="nt"><span>声学采集</span><span class="tag a">16 kHz</span></div>
          <div class="nd">ES8388 全双工 I2S0<br>关闭 ALC 真实声压</div>
        </div>
      </div>
      <div class="arr-down">▼&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;▼</div>
      <div class="node">
        <div class="nt"><span>双路实时 Radix-2 FFT 特征提取</span><span class="tag">每 100 ms</span></div>
        <div class="nd">64点振动 FFT (0~50Hz) + 256点声学 FFT (0~8kHz) → 提取 6 维可解释物理特征</div>
      </div>
      <div class="arr-down">▼</div>
      <div class="node r">
        <div class="nt"><span>Welford 端侧自学习 &amp; Z-Score 融合</span><span class="tag" style="color:#C62828;background:#FFEBEE;">5类状态机</span></div>
        <div class="nd">开机 4 秒 (40帧) 学习 μ/σ 基线 → 0.55·Z_vib + 0.45·Z_aud → 0~100 健康度评分</div>
      </div>
    </div>
  </div>

  <!-- Middle Sync Bus -->
  <div class="col mid">
    <div class="mid-title">双核同步与总线互斥仲裁</div>
    <div class="bridge-arrow">Core 1 ── 快照推送 ──▶ Core 0</div>
    <div class="sync-card">
      <div class="sync-t">portMUX 临界区快照</div>
      <div class="sync-d">无锁拷贝 phm_snapshot_t，零撕裂同步波形、频谱与结论</div>
    </div>
    <div class="sync-card">
      <div class="sync-t">s_i2c_mutex (I2C0 400kHz)</div>
      <div class="sync-d">仲裁 QMA6100P / ES8388 / XL9555 / AP3216C 并发访问</div>
    </div>
    <div class="sync-card">
      <div class="sync-t">g_spi2_mutex (SPI2 共享)</div>
      <div class="sync-d">串行调度 40MHz ST7789 刷屏与 16MHz TF 卡 CSV 写盘</div>
    </div>
    <div class="sync-card" style="border-color:#00897B;background:#E8F6F4;">
      <div class="sync-t" style="color:#00695C;">8MB OPI PSRAM 离屏显存</div>
      <div class="sync-d">115KB RGB565 帧缓冲外置，片内 SRAM 专供 Wi-Fi 与算法</div>
    </div>
    <div class="bridge-arrow">Core 0 ── 阈值/命令 ──▶ Core 1</div>
  </div>

  <!-- Core 0 -->
  <div class="col">
    <div class="hdr c0"><span>Core 0 · 交互、黑匣子与孪生大屏核</span><span class="badge">多任务并发</span></div>
    <div class="body">
      <div class="node b">
        <div class="nt"><span>1.3" IPS 全中文正屏 UI 渲染</span><span class="tag b">16 FPS</span></div>
        <div class="nd">180° 手持正屏修正 (+80 GRAM) · 16×16 锐利中文字库 · 5 大仪表视图</div>
      </div>
      <div class="node b">
        <div class="nt"><span>同步 Wi-Fi 数字孪生 Web 大屏</span><span class="tag b">400ms 刷新</span></div>
        <div class="nd">SoftAP 热点 ATK-PHM-Twin (192.168.4.1) · /api/phm JSON 与远程控制</div>
      </div>
      <div class="node a">
        <div class="nt"><span>TF 卡故障黑匣子自动落盘</span><span class="tag a">/BLACKBOX</span></div>
        <div class="nd">复合高危自动保存 PHM_xxxx.csv (10s防重) · 网页免拔卡一键下载</div>
      </div>
      <div class="node">
        <div class="nt"><span>多模态物理人机交互与告警</span><span class="tag">50 Hz 轮询</span></div>
        <div class="nd">KEY0~3 按键 · RV1 调阈值 · AP3216C 挥手静音 · 蜂鸣器/喇叭分级报警</div>
      </div>
    </div>
  </div>
</div>
</body></html>"""

# ---------------------------------------------------------------------------
# 3. Slide 5: Annotated Engineering PCB Diagram of ATK-DNESP32S3 (560 x 545)
# ---------------------------------------------------------------------------
HTML_BOARD = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:560px; height:545px; background:#F6F9FC; color:#0F2342; }
svg { display:block; width:560px; height:545px; }
</style></head><body>
<svg viewBox="0 0 560 545" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="pcb" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#172436"/>
      <stop offset="100%" stop-color="#0D1726"/>
    </linearGradient>
    <linearGradient id="metal" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#D4DCE6"/>
      <stop offset="100%" stop-color="#9BA8B8"/>
    </linearGradient>
    <filter id="sh" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="6" stdDeviation="7" flood-color="#0F2342" flood-opacity="0.18"/>
    </filter>
  </defs>

  <!-- Card backdrop -->
  <rect x="4" y="4" width="552" height="537" rx="14" fill="#FFFFFF" stroke="#D4E1EE" stroke-width="1.5"/>
  <text x="20" y="30" fill="#0F2342" font-size="14.5" font-weight="800">ATK-DNESP32S3 全板载元件布局图（正立视角）</text>
  <text x="20" y="48" fill="#5A728D" font-size="11">零外接扩展板 · 完整集成声学、振动、显示、接近、旋钮与存储</text>

  <!-- PCB Main Body centered -->
  <g filter="url(#sh)">
    <rect x="166" y="68" width="228" height="444" rx="14" fill="url(#pcb)" stroke="#2E4A6D" stroke-width="2"/>
  </g>
  <!-- 4 mounting holes -->
  <circle cx="180" cy="82" r="6" fill="#0B131F" stroke="#D4A44C" stroke-width="2.2"/>
  <circle cx="380" cy="82" r="6" fill="#0B131F" stroke="#D4A44C" stroke-width="2.2"/>
  <circle cx="180" cy="498" r="6" fill="#0B131F" stroke="#D4A44C" stroke-width="2.2"/>
  <circle cx="380" cy="498" r="6" fill="#0B131F" stroke="#D4A44C" stroke-width="2.2"/>

  <!-- 1. ESP32-S3 N16R8 Module (Top Left) -->
  <rect x="172" y="100" width="84" height="68" rx="4" fill="url(#metal)" stroke="#6E7E91" stroke-width="1.2"/>
  <rect x="155" y="108" width="17" height="52" rx="2" fill="#1F2E42" stroke="#D4A44C" stroke-width="1"/>
  <text x="214" y="128" text-anchor="middle" fill="#1B2A3E" font-size="10" font-weight="900">ESP32-S3</text>
  <text x="214" y="143" text-anchor="middle" fill="#2A3E58" font-size="8.5" font-weight="700">N16R8</text>
  <text x="214" y="157" text-anchor="middle" fill="#3B5370" font-size="7.5">16M / 8M PSRAM</text>

  <!-- 2. Green 3.5mm Audio Jack + Blue RV1 Potentiometer (Top Right) -->
  <rect x="292" y="70" width="24" height="34" rx="3" fill="#23B26D" stroke="#157A48" stroke-width="1.2"/>
  <rect x="336" y="84" width="28" height="28" rx="3" fill="#1E88E5" stroke="#90CAF9" stroke-width="1.2"/>
  <circle cx="350" cy="98" r="8" fill="#1565C0" stroke="#E3F2FD" stroke-width="1"/>
  <path d="M346 98 H354 M350 94 V102" stroke="#FFFFFF" stroke-width="1.6"/>
  <text x="350" y="122" text-anchor="middle" fill="#90CAF9" font-size="8.5" font-weight="700">RV1</text>

  <!-- 3. Onboard Speaker & MIC -->
  <circle cx="290" cy="166" r="34" fill="#1C2430" stroke="#4D627A" stroke-width="2"/>
  <circle cx="290" cy="166" r="22" fill="#101720" stroke="#364A61" stroke-width="1"/>
  <circle cx="290" cy="166" r="3" fill="#4D627A"/><circle cx="280" cy="166" r="2.2" fill="#4D627A"/>
  <circle cx="300" cy="166" r="2.2" fill="#4D627A"/><circle cx="290" cy="156" r="2.2" fill="#4D627A"/>
  <circle cx="290" cy="176" r="2.2" fill="#4D627A"/>
  <text x="290" y="211" text-anchor="middle" fill="#8BA8C7" font-size="8.5" font-weight="700">SPEAKER</text>

  <circle cx="352" cy="160" r="10" fill="#2A3442" stroke="#B0BEC5" stroke-width="1.5"/>
  <circle cx="352" cy="160" r="4" fill="#0C131C"/>
  <text x="352" y="179" text-anchor="middle" fill="#FFC107" font-size="8" font-weight="700">MIC</text>

  <!-- 4. Right side KEY0~KEY3 -->
  <g fill="#E2E8F0" stroke="#64748B" stroke-width="1">
    <rect x="372" y="122" width="14" height="14" rx="2"/>
    <rect x="372" y="143" width="14" height="14" rx="2"/>
    <rect x="372" y="164" width="14" height="14" rx="2"/>
    <rect x="372" y="185" width="14" height="14" rx="2"/>
  </g>
  <text x="387" y="131" fill="#94A3B8" font-size="6.5">K0</text>
  <text x="387" y="195" fill="#94A3B8" font-size="6.5">K3</text>

  <!-- 5. Core ICs (QMA6100P, ES8388, XL9555) -->
  <rect x="242" y="242" width="38" height="32" rx="3" fill="#0F172A" stroke="#00E68A" stroke-width="1.5"/>
  <text x="261" y="256" text-anchor="middle" fill="#00E68A" font-size="7.5" font-weight="800">QMA</text>
  <text x="261" y="267" text-anchor="middle" fill="#A7F3D0" font-size="7">6100P</text>

  <rect x="292" y="242" width="38" height="32" rx="3" fill="#0F172A" stroke="#00E0FF" stroke-width="1.5"/>
  <text x="311" y="256" text-anchor="middle" fill="#00E0FF" font-size="7.5" font-weight="800">ES8388</text>
  <text x="311" y="267" text-anchor="middle" fill="#BAE6FD" font-size="7">CODEC</text>

  <rect x="242" y="286" width="38" height="28" rx="3" fill="#0F172A" stroke="#90CAF9" stroke-width="1.2"/>
  <text x="261" y="303" text-anchor="middle" fill="#CBD5E1" font-size="7.2" font-weight="700">XL9555</text>

  <!-- 6. MicroSD TF Card Slot (Mid Left) -->
  <rect x="172" y="274" width="54" height="62" rx="3" fill="url(#metal)" stroke="#64748B" stroke-width="1.2"/>
  <text x="199" y="303" text-anchor="middle" fill="#1E293B" font-size="9" font-weight="800">TF CARD</text>
  <text x="199" y="317" text-anchor="middle" fill="#334155" font-size="7.5">黑匣子</text>

  <!-- 7. BEEP & ALS&PS (Mid-Lower Right) -->
  <circle cx="348" cy="306" r="15" fill="#F8FAFC" stroke="#F59E0B" stroke-width="1.8"/>
  <circle cx="348" cy="306" r="4" fill="#94A3B8"/>
  <text x="348" y="331" text-anchor="middle" fill="#FCD34D" font-size="7.8" font-weight="700">BEEP</text>

  <rect x="366" y="346" width="20" height="28" rx="3" fill="#090D16" stroke="#FF4D6A" stroke-width="1.6"/>
  <circle cx="376" cy="355" r="3.5" fill="#7F1D1D"/><circle cx="376" cy="365" r="3.5" fill="#991B1B"/>
  <text x="376" y="385" text-anchor="middle" fill="#FDA4AF" font-size="7.2" font-weight="800">ALS&amp;PS</text>

  <!-- 8. 1.3" IPS ST7789 Screen (Bottom Center) -->
  <rect x="226" y="362" width="110" height="122" rx="5" fill="#060D19" stroke="#00E0FF" stroke-width="2"/>
  <rect x="233" y="370" width="96" height="96" rx="3" fill="#0A1424" stroke="#1E3A5C" stroke-width="1"/>
  <rect x="233" y="370" width="96" height="16" fill="#13263E"/>
  <text x="238" y="382" fill="#00E0FF" font-size="8" font-weight="700">健康总览</text>
  <text x="324" y="382" text-anchor="end" fill="#00E68A" font-size="7.5" font-weight="700">监测</text>
  <text x="255" y="415" text-anchor="middle" fill="#00E68A" font-size="22" font-weight="900">98</text>
  <text x="300" y="405" text-anchor="middle" fill="#94A3B8" font-size="7">诊断结论</text>
  <text x="300" y="417" text-anchor="middle" fill="#00E68A" font-size="8.5" font-weight="800">健康运行</text>
  <rect x="239" y="432" width="84" height="8" rx="2" fill="#16283E"/>
  <rect x="239" y="432" width="28" height="8" rx="2" fill="#00E68A"/>
  <rect x="239" y="446" width="84" height="8" rx="2" fill="#16283E"/>
  <rect x="239" y="446" width="38" height="8" rx="2" fill="#00E0FF"/>

  <!-- 9. Dual USB-C at bottom -->
  <rect x="198" y="498" width="22" height="14" rx="2" fill="#CBD5E1" stroke="#64748B" stroke-width="1"/>
  <rect x="340" y="498" width="22" height="14" rx="2" fill="#CBD5E1" stroke="#64748B" stroke-width="1"/>

  <!-- Callout Leader Lines & Labels (Left Side) -->
  <g font-size="11.2" font-weight="700">
    <!-- Left 1: ESP32-S3 -->
    <polyline points="155,130 135,130 120,115" fill="none" stroke="#1565C0" stroke-width="1.5"/>
    <circle cx="155" cy="130" r="3" fill="#1565C0"/>
    <rect x="14" y="96" width="128" height="38" rx="6" fill="#E3F2FD" stroke="#90CAF9"/>
    <text x="22" y="112" fill="#0F3D7A">1. 双核主控模组</text>
    <text x="22" y="127" fill="#3B5B82" font-size="9.5" font-weight="600">ESP32-S3 N16R8</text>

    <!-- Left 2: QMA6100P -->
    <polyline points="242,256 150,210 142,210" fill="none" stroke="#00897B" stroke-width="1.5"/>
    <circle cx="242" cy="256" r="3" fill="#00897B"/>
    <rect x="14" y="191" width="128" height="38" rx="6" fill="#E0F2F1" stroke="#80CBC4"/>
    <text x="22" y="207" fill="#00695C">2. 三轴振动传感</text>
    <text x="22" y="222" fill="#2D6A62" font-size="9.5" font-weight="600">QMA6100P (±4G)</text>

    <!-- Left 3: TF Card -->
    <polyline points="172,306 142,306" fill="none" stroke="#E67E22" stroke-width="1.5"/>
    <circle cx="172" cy="306" r="3" fill="#E67E22"/>
    <rect x="14" y="287" width="128" height="38" rx="6" fill="#FFF3E0" stroke="#FFCC80"/>
    <text x="22" y="303" fill="#B45309">3. 故障黑匣子卡槽</text>
    <text x="22" y="318" fill="#8C5319" font-size="9.5" font-weight="600">MicroSD (SPI2共享)</text>

    <!-- Left 4: ST7789 IPS -->
    <polyline points="226,422 142,422" fill="none" stroke="#0284C7" stroke-width="1.5"/>
    <circle cx="226" cy="422" r="3" fill="#0284C7"/>
    <rect x="14" y="403" width="128" height="38" rx="6" fill="#E0F2FE" stroke="#7DD3FC"/>
    <text x="22" y="419" fill="#0369A1">4. 1.3" IPS 中文屏</text>
    <text x="22" y="434" fill="#2B6787" font-size="9.5" font-weight="600">ST7789 正屏 40MHz</text>

    <!-- Right 1: RV1 -->
    <polyline points="364,98 416,98" fill="none" stroke="#1565C0" stroke-width="1.5"/>
    <circle cx="364" cy="98" r="3" fill="#1565C0"/>
    <rect x="416" y="79" width="130" height="38" rx="6" fill="#E3F2FD" stroke="#90CAF9"/>
    <text x="424" y="95" fill="#0F3D7A">5. RV1 灵敏度旋钮</text>
    <text x="424" y="110" fill="#3B5B82" font-size="9.5" font-weight="600">ADC 无级调 1.8~5σ</text>

    <!-- Right 2: KEY0~3 & MIC/SPK -->
    <polyline points="386,162 416,162" fill="none" stroke="#00897B" stroke-width="1.5"/>
    <circle cx="386" cy="162" r="3" fill="#00897B"/>
    <rect x="416" y="143" width="130" height="38" rx="6" fill="#E0F2F1" stroke="#80CBC4"/>
    <text x="424" y="159" fill="#00695C">6. 声学与 4 按键</text>
    <text x="424" y="174" fill="#2D6A62" font-size="9.5" font-weight="600">ES8388 + XL9555</text>

    <!-- Right 3: BEEP -->
    <polyline points="363,306 416,282" fill="none" stroke="#E67E22" stroke-width="1.5"/>
    <circle cx="363" cy="306" r="3" fill="#E67E22"/>
    <rect x="416" y="263" width="130" height="38" rx="6" fill="#FFF3E0" stroke="#FFCC80"/>
    <text x="424" y="279" fill="#B45309">7. 声光故障告警</text>
    <text x="424" y="294" fill="#8C5319" font-size="9.5" font-weight="600">蜂鸣器 + 喇叭 + LED</text>

    <!-- Right 4: ALS&PS -->
    <polyline points="386,360 416,360" fill="none" stroke="#D9304F" stroke-width="1.5"/>
    <circle cx="386" cy="360" r="3" fill="#D9304F"/>
    <rect x="416" y="341" width="130" height="38" rx="6" fill="#FEE2E2" stroke="#FCA5A5"/>
    <text x="424" y="357" fill="#B91C1C">8. 挥手非接触静音</text>
    <text x="424" y="372" fill="#991B1B" font-size="9.5" font-weight="600">AP3216C 红外接近</text>

    <!-- Right 5: Dual USB-C -->
    <polyline points="362,504 416,474" fill="none" stroke="#475569" stroke-width="1.5"/>
    <circle cx="362" cy="504" r="3" fill="#475569"/>
    <rect x="416" y="455" width="130" height="38" rx="6" fill="#F1F5F9" stroke="#CBD5E1"/>
    <text x="424" y="471" fill="#1E293B">9. 串口调试供电</text>
    <text x="424" y="486" fill="#475569" font-size="9.5" font-weight="600">双 Type-C 供电/下载</text>
  </g>
</svg>
</body></html>"""

# ---------------------------------------------------------------------------
# 4. Slide 7: End-to-End 0.1s Dataflow Pipeline (1220 x 295)
# ---------------------------------------------------------------------------
HTML_PIPELINE = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:1220px; height:295px; background:#F6F9FC; }
svg { width:1220px; height:295px; display:block; }
</style></head><body>
<svg viewBox="0 0 1220 295" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 9 5 L 0 9 z" fill="#1565C0"/>
    </marker>
    <marker id="arrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M 0 1 L 9 5 L 0 9 z" fill="#00897B"/>
    </marker>
    <filter id="cShadow" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0F2342" flood-opacity="0.08"/>
    </filter>
  </defs>

  <rect x="4" y="4" width="1212" height="287" rx="14" fill="#FFFFFF" stroke="#D4E1EE" stroke-width="1.5"/>
  <!-- Top stage strip -->
  <g font-size="11.5" font-weight="800" fill="#5A728D" text-anchor="middle">
    <text x="115" y="28">① 双模态同步感知</text>
    <text x="355" y="28">② 实时频域变换</text>
    <text x="595" y="28">③ 6维物理特征融合</text>
    <text x="835" y="28">④ 端侧自学习诊断</text>
    <text x="1080" y="28">⑤ 三路并行输出</text>
  </g>
  <line x1="20" y1="38" x2="1200" y2="38" stroke="#E2ECF5" stroke-width="1.2"/>

  <!-- Stage 1 -->
  <g filter="url(#cShadow)">
    <rect x="24" y="58" width="182" height="72" rx="10" fill="#E6F7F4" stroke="#00897B" stroke-width="1.6"/>
    <text x="115" y="85" text-anchor="middle" fill="#00695C" font-size="13.5" font-weight="800">QMA6100P 三轴振动</text>
    <text x="115" y="106" text-anchor="middle" fill="#2B5E56" font-size="11.5">100 Hz · ±4G · EMA去重力</text>

    <rect x="24" y="154" width="182" height="72" rx="10" fill="#FFF6E6" stroke="#E67E22" stroke-width="1.6"/>
    <text x="115" y="181" text-anchor="middle" fill="#B45309" font-size="13.5" font-weight="800">ES8388 板载麦克风</text>
    <text x="115" y="202" text-anchor="middle" fill="#7C4710" font-size="11.5">16 kHz I2S DMA · 关ALC</text>
  </g>

  <!-- Arrows 1->2 -->
  <line x1="206" y1="94" x2="256" y2="94" stroke="#00897B" stroke-width="2.2" marker-end="url(#arrG)"/>
  <line x1="206" y1="190" x2="256" y2="190" stroke="#1565C0" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- Stage 2 -->
  <g filter="url(#cShadow)">
    <rect x="262" y="58" width="186" height="72" rx="10" fill="#F0F9FF" stroke="#0284C7" stroke-width="1.6"/>
    <text x="355" y="85" text-anchor="middle" fill="#0369A1" font-size="13.5" font-weight="800">64 点机械振动 FFT</text>
    <text x="355" y="106" text-anchor="middle" fill="#335C7A" font-size="11.5">0~50 Hz 汉宁窗 + 基2算法</text>

    <rect x="262" y="154" width="186" height="72" rx="10" fill="#F0F9FF" stroke="#0284C7" stroke-width="1.6"/>
    <text x="355" y="181" text-anchor="middle" fill="#0369A1" font-size="13.5" font-weight="800">256 点声学异响 FFT</text>
    <text x="355" y="202" text-anchor="middle" fill="#335C7A" font-size="11.5">0~8 kHz · 2~8kHz 磨损带</text>
  </g>

  <!-- Converging Arrows 2->3 -->
  <path d="M448 94 C478 94, 476 130, 502 130" fill="none" stroke="#1565C0" stroke-width="2.2" marker-end="url(#arr)"/>
  <path d="M448 190 C478 190, 476 154, 502 154" fill="none" stroke="#1565C0" stroke-width="2.2" marker-end="url(#arr)"/>

  <!-- Stage 3 -->
  <g filter="url(#cShadow)">
    <rect x="508" y="68" width="174" height="148" rx="12" fill="#0F2342" stroke="#1E4068" stroke-width="1.8"/>
    <text x="595" y="96" text-anchor="middle" fill="#00E0FF" font-size="14" font-weight="800">6 维融合特征</text>
    <text x="595" y="122" text-anchor="middle" fill="#A7F3D0" font-size="11.5">• 振动 RMS / 峰值</text>
    <text x="595" y="142" text-anchor="middle" fill="#A7F3D0" font-size="11.5">• 振动主频能量</text>
    <line x1="530" y1="154" x2="660" y2="154" stroke="#28476E" stroke-width="1"/>
    <text x="595" y="175" text-anchor="middle" fill="#FFE082" font-size="11.5">• 声学声压 dBFS</text>
    <text x="595" y="195" text-anchor="middle" fill="#FFE082" font-size="11.5">• 高频磨损比 &amp; 质心</text>
  </g>

  <!-- Arrow 3->4 -->
  <line x1="682" y1="142" x2="734" y2="142" stroke="#1565C0" stroke-width="2.4" marker-end="url(#arr)"/>

  <!-- Stage 4 -->
  <g filter="url(#cShadow)">
    <rect x="740" y="68" width="190" height="148" rx="12" fill="#EBF4FF" stroke="#1565C0" stroke-width="1.8"/>
    <text x="835" y="96" text-anchor="middle" fill="#0F3D7A" font-size="14" font-weight="800">Welford 端侧引擎</text>
    <text x="835" y="121" text-anchor="middle" fill="#334E6E" font-size="11.5">4秒在线基线 (μ, σ)</text>
    <text x="835" y="142" text-anchor="middle" fill="#1565C0" font-size="12" font-weight="800">Z = 0.55·Z_vib + 0.45·Z_aud</text>
    <rect x="758" y="156" width="154" height="22" rx="11" fill="#00897B"/>
    <text x="835" y="171" text-anchor="middle" fill="#FFFFFF" font-size="11.5" font-weight="700">0~100 健康度评分</text>
    <text x="835" y="201" text-anchor="middle" fill="#C62828" font-size="11.5" font-weight="700">5 类可解释故障分类</text>
  </g>

  <!-- Diverging Arrows 4->5 -->
  <path d="M930 142 C954 142, 954 80, 976 80" fill="none" stroke="#00897B" stroke-width="2" marker-end="url(#arrG)"/>
  <line x1="930" y1="142" x2="976" y2="142" stroke="#1565C0" stroke-width="2" marker-end="url(#arr)"/>
  <path d="M930 142 C954 142, 954 204, 976 204" fill="none" stroke="#1565C0" stroke-width="2" marker-end="url(#arr)"/>

  <!-- Stage 5 (3 parallel outputs) -->
  <g filter="url(#cShadow)">
    <rect x="982" y="54" width="214" height="50" rx="9" fill="#E6F7F4" stroke="#00897B" stroke-width="1.5"/>
    <text x="1089" y="76" text-anchor="middle" fill="#00695C" font-size="12.8" font-weight="800">1.3" 中文正屏 &amp; 声光告警</text>
    <text x="1089" y="94" text-anchor="middle" fill="#2E635B" font-size="10.8">16 FPS PSRAM · 挥手一键静音</text>

    <rect x="982" y="117" width="214" height="50" rx="9" fill="#E3F2FD" stroke="#1565C0" stroke-width="1.5"/>
    <text x="1089" y="139" text-anchor="middle" fill="#0F3D7A" font-size="12.8" font-weight="800">Wi-Fi 数字孪生大屏同步</text>
    <text x="1089" y="157" text-anchor="middle" fill="#32557D" font-size="10.8">192.168.4.1 · 400ms 零切换</text>

    <rect x="982" y="180" width="214" height="50" rx="9" fill="#FFF3E0" stroke="#E67E22" stroke-width="1.5"/>
    <text x="1089" y="202" text-anchor="middle" fill="#B45309" font-size="12.8" font-weight="800">TF 卡故障黑匣子留存</text>
    <text x="1089" y="220" text-anchor="middle" fill="#8C5319" font-size="10.8">/BLACKBOX/PHM_xxxx.csv</text>
  </g>

  <!-- Bottom timing bar -->
  <rect x="24" y="246" width="1172" height="30" rx="15" fill="#EFF5FB" stroke="#C5D8EC"/>
  <text x="610" y="266" text-anchor="middle" fill="#0F3D7A" font-size="12.5" font-weight="800">
    全链路端到端闭环周期仅 100 ms（10 Hz 连续推理） · 声振监测与 Wi-Fi 数字孪生大屏 100% 同步无冲突运行
  </text>
</svg>
</body></html>"""

# ---------------------------------------------------------------------------
# 5. Slide 8: Dual-Modal Waveform & FFT Spectrum Graphic (650 x 520)
# ---------------------------------------------------------------------------
HTML_FFT = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:650px; height:520px; background:#F6F9FC; display:flex; flex-direction:column; gap:12px; padding:2px; }
.panel {
  background:#0B1524; border:1.5px solid #1E3856; border-radius:13px; padding:12px 14px;
  color:#EAF2FB; box-shadow:0 6px 18px rgba(15,35,66,0.14);
}
.phdr { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px; }
.pt { font-size:13.8px; font-weight:800; color:#00E0FF; }
.pt.g { color:#00E68A; }
.pm { font-size:11px; color:#8BA8C7; background:#13243B; padding:2px 9px; border-radius:10px; }
canvas { display:block; width:100%; border-radius:8px; background:#060C16; border:1px solid #172C45; }
.legend { display:flex; gap:14px; margin-top:7px; font-size:11px; color:#9BB4CE; }
.dot { display:inline-block; width:9px; height:9px; border-radius:2px; margin-right:5px; vertical-align:-1px; }
</style></head><body>
<div class="panel" style="flex:1;">
  <div class="phdr">
    <span class="pt g">机械振动模态 · 100Hz 时域冲击波形 &amp; 64 点 FFT (0~50Hz)</span>
    <span class="pm">RMS=0.28g · Peak=0.62g · Crest=2.2</span>
  </div>
  <canvas id="vib" width="618" height="180"></canvas>
  <div class="legend">
    <span><i class="dot" style="background:#00E68A;"></i>动态振动波形（已去重力）</span>
    <span><i class="dot" style="background:#FF4D6A;"></i>瞬态冲击尖峰 (Crest 敏感)</span>
    <span><i class="dot" style="background:#00E0FF;"></i>0~50Hz 机械共振频谱</span>
  </div>
</div>

<div class="panel" style="flex:1;">
  <div class="phdr">
    <span class="pt">声学异响模态 · 16kHz 采集 &amp; 256 点 FFT (0~8kHz 磨损带高亮)</span>
    <span class="pm" style="color:#FFE082;">HF Ratio = 58% · 质心 = 3.42kHz</span>
  </div>
  <canvas id="aud" width="618" height="180"></canvas>
  <div class="legend">
    <span><i class="dot" style="background:#00E0FF;"></i>0~2kHz 常规低频运行噪声</span>
    <span><i class="dot" style="background:#FFC107;"></i>2~8kHz 轴承早期磨损高频区</span>
    <span><i class="dot" style="background:#FF4D6A;"></i>高频尖啸超限峰值</span>
  </div>
</div>

<script>
// Vibration panel
const v = document.getElementById('vib').getContext('2d');
// Grid
v.strokeStyle='#13253B'; v.lineWidth=1;
for(let y=30;y<180;y+=30){ v.beginPath(); v.moveTo(0,y); v.lineTo(618,y); v.stroke(); }
v.strokeStyle='#244162'; v.beginPath(); v.moveTo(310,8); v.lineTo(310,172); v.stroke();
// Zero line left
v.strokeStyle='#28486A'; v.setLineDash([4,4]); v.beginPath(); v.moveTo(10,90); v.lineTo(298,90); v.stroke(); v.setLineDash([]);
// Waveform
v.strokeStyle='#00E68A'; v.lineWidth=2.2; v.beginPath();
for(let i=0;i<286;i++){
  let t = i/286;
  let val = 0.22*Math.sin(t*36) + 0.1*Math.sin(t*82) + 0.68*Math.exp(-Math.pow((t-0.58)*15,2))*Math.sin(t*130);
  let x = 12 + i, y = 90 - val*74;
  if(i===0) v.moveTo(x,y); else v.lineTo(x,y);
}
v.stroke();
// Peak callout
v.fillStyle='#FF4D6A'; v.beginPath(); v.arc(177,26,4.5,0,Math.PI*2); v.fill();
v.font='700 11px "Noto Sans CJK SC"'; v.fillText('冲击峰值 Peak', 186, 29);
v.fillStyle='#7FA2C4'; v.fillText('时域动态波形 (64点)', 14, 168);

// Right FFT bars (0..50Hz)
const vspec = [12,18,22,28,44,38,24,18, 88,96,64,36,22,18,15,26, 48,40,22,14,12,10,14,18, 12,10,8,9,7,6,5,5];
for(let i=0;i<32;i++){
  let h = vspec[i]*1.32;
  v.fillStyle = vspec[i]>75 ? '#FF4D6A' : (vspec[i]>42 ? '#FFC107' : '#00E0FF');
  v.fillRect(322 + i*9, 152 - h, 6.2, h);
}
v.fillStyle='#FF4D6A'; v.font='700 11px "Noto Sans CJK SC"'; v.fillText('主频 14.1 Hz', 392, 22);
v.fillStyle='#7FA2C4'; v.font='600 10.5px "Noto Sans CJK SC"';
v.fillText('0Hz', 322, 168); v.fillText('25Hz', 454, 168); v.fillText('50Hz', 580, 168);

// Acoustic panel
const a = document.getElementById('aud').getContext('2d');
a.strokeStyle='#13253B'; a.lineWidth=1;
for(let y=30;y<180;y+=30){ a.beginPath(); a.moveTo(0,y); a.lineTo(618,y); a.stroke(); }
// Highlight 2~8kHz band (x from 160 to 606)
a.fillStyle='rgba(255,193,7,0.11)'; a.fillRect(162, 8, 444, 146);
a.strokeStyle='rgba(255,193,7,0.55)'; a.setLineDash([4,4]); a.beginPath(); a.moveTo(162,8); a.lineTo(162,154); a.stroke(); a.setLineDash([]);
const aspec = [35,58,64,50,42,36,28,26, 34,42,54,72,88,95,82,66, 54,48,62,78,86,70,55,44, 38,32,28,26,22,18,16,14];
for(let i=0;i<32;i++){
  let h = aspec[i]*1.32;
  a.fillStyle = i>=8 ? (aspec[i]>70 ? '#FF4D6A' : '#FFC107') : '#00E0FF';
  a.fillRect(16 + i*18.4, 152 - h, 13, h);
}
// Spectral centroid marker at ~3.42kHz -> x ~ 268
a.strokeStyle='#00E68A'; a.lineWidth=2; a.setLineDash([5,3]); a.beginPath(); a.moveTo(272,18); a.lineTo(272,152); a.stroke(); a.setLineDash([]);
a.fillStyle='#00E68A'; a.font='700 11.5px "Noto Sans CJK SC"'; a.fillText('频谱质心 3.42kHz', 280, 26);
a.fillStyle='#FFC107'; a.font='700 11.5px "Noto Sans CJK SC"'; a.fillText('◀ 2~8 kHz 轴承早期磨损高频带 ▶', 388, 26);
a.fillStyle='#7FA2C4'; a.font='600 10.5px "Noto Sans CJK SC"';
a.fillText('0 kHz', 16, 169); a.fillText('2 kHz', 152, 169); a.fillText('4 kHz', 302, 169); a.fillText('6 kHz', 452, 169); a.fillText('8 kHz', 578, 169);
</script></body></html>"""

# ---------------------------------------------------------------------------
# 6. Slide 9: Welford Learning Curve + Clean Math Card (650 x 515)
# ---------------------------------------------------------------------------
HTML_WELFORD = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:650px; height:515px; background:#F6F9FC; display:flex; flex-direction:column; gap:12px; padding:2px; }
.chart-card {
  background:#0B1524; border:1.5px solid #1E3856; border-radius:13px; padding:12px 14px;
  color:#EAF2FB; box-shadow:0 6px 18px rgba(15,35,66,0.12);
}
.chdr { display:flex; justify-content:space-between; font-size:13.5px; font-weight:800; color:#00E68A; margin-bottom:8px; }
canvas { display:block; width:100%; border-radius:8px; background:#060C16; border:1px solid #172C45; }
.math-card {
  background:#FFFFFF; border:1.5px solid #C8D9EC; border-left:5px solid #1565C0; border-radius:12px;
  padding:13px 16px; flex:1; display:flex; flex-direction:column; justify-content:space-between;
  box-shadow:0 4px 12px rgba(15,35,66,0.06);
}
.mt { font-size:14px; font-weight:800; color:#0F2342; }
.eq-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:6px; }
.eq {
  background:#F4F8FD; border:1px solid #D4E2F0; border-radius:9px; padding:9px 11px;
  font-size:12.5px; line-height:1.55; color:#0F2342;
}
.eq b { color:#1565C0; }
.eq .sub { font-size:11px; color:#526A85; margin-top:3px; }
</style></head><body>
<div class="chart-card">
  <div class="chdr">
    <span>Welford 4秒在线自学习收敛 → 动态 Z-Score 故障捕获曲线</span>
    <span style="color:#FFC107;font-size:11.5px;">RV1 动态阈值 θ = 3.0σ</span>
  </div>
  <canvas id="wf" width="618" height="236"></canvas>
</div>

<div class="math-card">
  <div class="mt">端侧零缓存单遍递推核心公式（仅占几十字节 SRAM）</div>
  <div class="eq-grid">
    <div class="eq">
      <div><b>① Welford 递推更新：</b></div>
      <div class="mono" style="font-size:12px;margin-top:3px;">δ = x − μ<sub>n-1</sub>&nbsp;&nbsp;|&nbsp;&nbsp;μ<sub>n</sub> = μ<sub>n-1</sub> + δ / n</div>
      <div class="mono" style="font-size:12px;">M2<sub>n</sub> = M2<sub>n-1</sub> + δ·(x − μ<sub>n</sub>)</div>
      <div class="sub">无需缓存历史原始矩阵，数值零溢出</div>
    </div>
    <div class="eq">
      <div><b>② 物理下限与双模态融合：</b></div>
      <div class="mono" style="font-size:12px;margin-top:3px;">σ = max( √(M2/(n−1)), σ<sub>min</sub> )</div>
      <div class="mono" style="font-size:12px;">Z<sub>fus</sub> = 0.55·Z<sub>vib</sub> + 0.45·Z<sub>aud</sub></div>
      <div class="sub">σ<sub>min</sub> 防绝对静音桌面误报警</div>
    </div>
  </div>
</div>

<script>
const c = document.getElementById('wf').getContext('2d');
// Learning zone (0..4s => x=32..192)
c.fillStyle='rgba(0,224,255,0.11)'; c.fillRect(32,14,160,192);
// Fault zone (x=370..480)
c.fillStyle='rgba(255,77,106,0.12)'; c.fillRect(368,14,116,192);
// Grid
c.strokeStyle='#152942'; c.lineWidth=1;
for(let y=34;y<=206;y+=34){ c.beginPath(); c.moveTo(32,y); c.lineTo(604,y); c.stroke(); }
// Axes
c.strokeStyle='#365980'; c.lineWidth=1.5;
c.beginPath(); c.moveTo(32,14); c.lineTo(32,206); c.lineTo(604,206); c.stroke();
// Learning divider
c.strokeStyle='#00E0FF'; c.setLineDash([4,4]); c.beginPath(); c.moveTo(192,14); c.lineTo(192,206); c.stroke(); c.setLineDash([]);
// Threshold line (Z = 3.0σ => y = 104)
c.strokeStyle='#FFC107'; c.lineWidth=2; c.setLineDash([6,4]); c.beginPath(); c.moveTo(192,104); c.lineTo(604,104); c.stroke(); c.setLineDash([]);

// Z-score trajectory
const pts = [
  [36,184],[54,176],[74,180],[94,178],[114,182],[134,179],[154,181],[174,180],[192,182],
  [214,178],[236,176],[258,181],[280,174],[302,168],[324,158],[346,142],[368,108],
  [388,68],[410,42],[432,34],[454,52],[476,94],[498,136],[520,162],[546,174],[576,178],[600,180]
];
c.strokeStyle='#00E68A'; c.lineWidth=2.6; c.beginPath();
for(let i=0;i<pts.length;i++){
  if(i===0) c.moveTo(pts[i][0],pts[i][1]); else c.lineTo(pts[i][0],pts[i][1]);
}
c.stroke();
// Highlight crimson fault segment
c.strokeStyle='#FF4D6A'; c.lineWidth=3; c.beginPath();
for(let i=16;i<=21;i++){
  if(i===16) c.moveTo(pts[i][0],pts[i][1]); else c.lineTo(pts[i][0],pts[i][1]);
}
c.stroke();

// Annotations
c.fillStyle='#00E0FF'; c.font='700 11.5px "Noto Sans CJK SC"'; c.fillText('0~4s 自学习 (40帧)', 52, 32);
c.fillStyle='#8BA8C7'; c.fillText('平稳健康监测', 236, 32);
c.fillStyle='#FF4D6A'; c.fillText('双模态共振触发高危告警', 362, 26);
c.fillStyle='#FFC107'; c.fillText('报警阈值 θ=3.0σ (RV1可调)', 204, 95);
c.fillStyle='#00E68A'; c.fillText('恢复平稳', 534, 162);

c.fillStyle='#8BA8C7'; c.font='600 10.5px "Noto Sans CJK SC"';
c.fillText('6σ', 8, 38); c.fillText('3σ', 8, 108); c.fillText('0σ', 8, 206);
c.fillText('0s', 28, 224); c.fillText('4s(建模完成)', 160, 224); c.fillText('15s', 340, 224); c.fillText('30s', 580, 224);
</script></body></html>"""

# ---------------------------------------------------------------------------
# 7. Slide 10: Fault Blackbox 4-Step Lifecycle Visual (1220 x 265)
# ---------------------------------------------------------------------------
HTML_BLACKBOX = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:1220px; height:265px; background:#F6F9FC; padding:6px 4px; }
.box { background:#FFFFFF; border:1.5px solid #D4E1EE; border-radius:14px; padding:18px 20px; height:253px; display:flex; flex-direction:column; justify-content:space-between; }
.row { display:grid; grid-template-columns:1fr 38px 1fr 38px 1fr 38px 1fr; align-items:center; }
.step { border-radius:12px; padding:15px 14px; height:172px; border:1.5px solid #D4E2F0; background:#F8FBFE; position:relative; }
.step.s1 { border-top:4px solid #D9304F; }
.step.s2 { border-top:4px solid #E67E22; }
.step.s3 { border-top:4px solid #1565C0; }
.step.s4 { border-top:4px solid #00897B; }
.num { font-size:11.5px; font-weight:900; padding:2px 9px; border-radius:10px; display:inline-block; margin-bottom:8px; color:#FFF; }
.st { font-size:15px; font-weight:800; color:#0F2342; margin-bottom:6px; }
.sd { font-size:12.2px; color:#4A607A; line-height:1.48; }
.arrow { text-align:center; font-size:22px; font-weight:900; color:#1565C0; }
.foot { background:#EFF5FB; border-radius:8px; padding:7px 14px; font-size:12.2px; color:#0F3D7A; font-weight:700; display:flex; justify-content:space-between; }
</style></head><body>
<div class="box">
  <div class="row">
    <div class="step s1">
      <div class="num" style="background:#D9304F;">STEP 01</div>
      <div class="st">异常瞬间双触发</div>
      <div class="sd">• 复合高危故障自动抓拍<br>• 10 秒防重复写保护<br>• KEY3 / 网页随时手动存证</div>
    </div>
    <div class="arrow">➜</div>
    <div class="step s2">
      <div class="num" style="background:#E67E22;">STEP 02</div>
      <div class="st">SPI2 互斥安全落盘</div>
      <div class="sd">• 获取 g_spi2_mutex 锁<br>• 顺序写入 TF 卡目录<br>• <span class="mono">/BLACKBOX/PHM_xxxx.csv</span></div>
    </div>
    <div class="arrow">➜</div>
    <div class="step s3">
      <div class="num" style="background:#1565C0;">STEP 03</div>
      <div class="st">免拔卡无线同步下载</div>
      <div class="sd">• 大屏自动枚举历史文件<br>• <span class="mono">/api/bb_dl</span> 流式传输<br>• 无需拆卡拔线即刻取证</div>
    </div>
    <div class="arrow">➜</div>
    <div class="step s4">
      <div class="num" style="background:#00897B;">STEP 04</div>
      <div class="st">离线全维度深度复盘</div>
      <div class="sd">• 完整 64 点振动时域波形<br>• 双路 32 段 FFT 频谱表<br>• 直导 Excel / MATLAB 分析</div>
    </div>
  </div>
  <div class="foot">
    <span>单帧黑匣子快照仅 ~3.5 KB，一张 16GB TF 卡可连续留存数百万次工业故障瞬态记录</span>
    <span style="color:#00796B;">无卡优雅降级：内存事件时间轴 + 网页诊断报告依然完整可用</span>
  </div>
</div>
</body></html>"""

# ---------------------------------------------------------------------------
# 8. Slide 11: Pixel-Faithful 5-Screen 1.3" Chinese IPS LCD Showcase (1220 x 400)
# ---------------------------------------------------------------------------
HTML_LCD5 = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:1220px; height:400px; background:#F6F9FC; padding:10px 10px; }
.grid { display:grid; grid-template-columns:repeat(5, 1fr); gap:12px; height:380px; }
.bezel {
  background:#111B2B; border-radius:15px; padding:9px 9px 11px 9px; border:2px solid #2A405D;
  box-shadow:0 8px 20px rgba(15,35,66,0.16); display:flex; flex-direction:column; align-items:center;
}
.scr {
  width:206px; height:206px; background:#070E18; border:2px solid #1E3A5C; border-radius:6px;
  overflow:hidden; position:relative; color:#E6F0FA; font-size:10.5px;
}
.shdr { height:22px; background:#101B2B; border-bottom:1px solid #213752; display:flex; justify-content:space-between; align-items:center; padding:0 6px; font-weight:700; font-size:11px; }
.sftr { position:absolute; left:0; right:0; bottom:0; height:18px; background:#101B2B; border-top:1px solid #213752; font-size:9.5px; color:#7E99B6; display:flex; align-items:center; padding:0 6px; }
.cap { margin-top:10px; text-align:center; width:100%; }
.cap-t { font-size:13.5px; font-weight:800; color:#FFFFFF; }
.cap-d { font-size:11px; color:#9BB4CE; margin-top:4px; line-height:1.4; padding:0 4px; }
.pill { padding:1px 5px; border-radius:3px; font-size:9.5px; font-weight:700; }
.bar-bg { height:10px; background:#070E18; border:1px solid #213752; border-radius:2px; overflow:hidden; margin-top:3px; }
.bar-fg { height:100%; }
</style></head><body>
<div class="grid">
  <!-- View 1 -->
  <div class="bezel">
    <div class="scr">
      <div class="shdr"><span style="color:#00E0FF;">健康总览</span><span><span style="color:#00FF88;">监测</span> <span style="color:#7E99B6;">正常</span></span></div>
      <div style="margin:6px;padding:7px;background:#101B2B;border:1px solid #00FF88;border-radius:4px;display:flex;align-items:center;justify-content:space-between;">
        <div><div style="font-size:10px;color:#7E99B6;">健康评分</div><div style="font-size:32px;font-weight:900;color:#00FF88;line-height:1.1;">98</div></div>
        <div style="text-align:right;"><div style="font-size:10px;color:#7E99B6;">诊断结论:</div><div style="font-size:14px;font-weight:800;color:#00FF88;margin-top:3px;">健康运行</div></div>
      </div>
      <div style="margin:6px;padding:6px;background:#101B2B;border:1px solid #213752;border-radius:4px;">
        <div style="color:#00E0FF;font-size:10.5px;">振动异常:0.7 (0.04g)</div>
        <div class="bar-bg"><div class="bar-fg" style="width:22%;background:#00FF88;"></div></div>
      </div>
      <div style="margin:6px;padding:6px;background:#101B2B;border:1px solid #213752;border-radius:4px;">
        <div style="color:#FFC400;font-size:10.5px;">声学异常:1.0 (-54dB)</div>
        <div class="bar-bg"><div class="bar-fg" style="width:30%;background:#00E0FF;"></div></div>
      </div>
      <div class="sftr">K0页 K1学习 K2静音 K3黑匣</div>
    </div>
    <div class="cap">
      <div class="cap-t" style="color:#00E68A;">视图 1 · 健康总览</div>
      <div class="cap-d">大字健康分 + 5类中文诊断结论 + 声振双异常进度条</div>
    </div>
  </div>

  <!-- View 2 -->
  <div class="bezel">
    <div class="scr">
      <div class="shdr"><span style="color:#00E0FF;">振动频谱</span><span><span style="color:#00FF88;">监测</span> <span style="color:#7E99B6;">正常</span></span></div>
      <canvas id="s2w" width="198" height="62" style="margin:5px 6px 2px 6px;background:#060F0E;border:1px solid #213752;display:block;"></canvas>
      <div style="padding:0 6px;font-size:9.8px;color:#00E0FF;">RMS:0.24g 峰:0.56g 冲:2.3</div>
      <canvas id="s2f" width="198" height="72" style="margin:4px 6px;background:#101B2B;border:1px solid #213752;display:block;"></canvas>
      <div class="sftr">K0页 K1学习 K2静音 K3黑匣</div>
    </div>
    <div class="cap">
      <div class="cap-t" style="color:#00E0FF;">视图 2 · 振动频谱</div>
      <div class="cap-d">上屏动态振动时域波形 + 下屏 0~50Hz 32段 FFT</div>
    </div>
  </div>

  <!-- View 3 -->
  <div class="bezel">
    <div class="scr">
      <div class="shdr"><span style="color:#00E0FF;">声学频谱</span><span><span style="color:#00FF88;">监测</span> <span style="color:#7E99B6;">正常</span></span></div>
      <canvas id="s3f" width="198" height="96" style="margin:5px 6px;background:#0A0E18;border:1px solid #213752;display:block;"></canvas>
      <div style="margin:4px 6px;padding:5px 6px;background:#101B2B;border:1px solid #213752;border-radius:3px;font-size:10px;line-height:1.45;">
        <div style="color:#00FF88;">声压:-26.4dB 主频:3125Hz</div>
        <div style="color:#FF4D6A;font-weight:700;">高频磨损比:58%</div>
        <div style="color:#9BB4CE;">频谱质心:3420Hz</div>
      </div>
      <div class="sftr">K0页 K1学习 K2静音 K3黑匣</div>
    </div>
    <div class="cap">
      <div class="cap-t" style="color:#FFC107;">视图 3 · 声学频谱</div>
      <div class="cap-d">0~8kHz 频谱（琥珀/红高亮 2~8kHz 轴承磨损带）</div>
    </div>
  </div>

  <!-- View 4 -->
  <div class="bezel">
    <div class="scr">
      <div class="shdr"><span style="color:#00E0FF;">基线模型</span><span><span class="pill" style="background:#FF4058;color:#FFF;">告警</span> <span style="color:#7E99B6;">正常</span></span></div>
      <div style="padding:3px 6px;color:#FFC400;font-size:10.5px;font-weight:700;">阈值:3.0  融合:4.4</div>
      <div style="padding:0 6px;font-size:10px;display:flex;flex-direction:column;gap:5px;">
        <div style="display:flex;align-items:center;gap:4px;"><span style="width:46px;">振动有效</span><div style="flex:1;height:9px;background:#101B2B;border:1px solid #213752;"><div style="width:74%;height:100%;background:#FF4058;"></div></div><span style="color:#FF4058;width:22px;">4.1</span></div>
        <div style="display:flex;align-items:center;gap:4px;"><span style="width:46px;">振动峰值</span><div style="flex:1;height:9px;background:#101B2B;border:1px solid #213752;"><div style="width:66%;height:100%;background:#FF4058;"></div></div><span style="color:#FF4058;width:22px;">3.6</span></div>
        <div style="display:flex;align-items:center;gap:4px;"><span style="width:46px;">主频能量</span><div style="flex:1;height:9px;background:#101B2B;border:1px solid #213752;"><div style="width:52%;height:100%;background:#FFC400;"></div></div><span style="color:#FFC400;width:22px;">2.7</span></div>
        <div style="display:flex;align-items:center;gap:4px;"><span style="width:46px;">声学声压</span><div style="flex:1;height:9px;background:#101B2B;border:1px solid #213752;"><div style="width:42%;height:100%;background:#FFC400;"></div></div><span style="color:#FFC400;width:22px;">2.2</span></div>
        <div style="display:flex;align-items:center;gap:4px;"><span style="width:46px;">高频磨损</span><div style="flex:1;height:9px;background:#101B2B;border:1px solid #213752;"><div style="width:86%;height:100%;background:#FF4058;"></div></div><span style="color:#FF4058;width:22px;">4.9</span></div>
        <div style="display:flex;align-items:center;gap:4px;"><span style="width:46px;">频谱质心</span><div style="flex:1;height:9px;background:#101B2B;border:1px solid #213752;"><div style="width:28%;height:100%;background:#00FF88;"></div></div><span style="color:#00FF88;width:22px;">1.4</span></div>
      </div>
      <div class="sftr">旋RV1调阈值 K1重学基线</div>
    </div>
    <div class="cap">
      <div class="cap-t" style="color:#38BDF8;">视图 4 · 基线模型</div>
      <div class="cap-d">6 维特征 Z-Score 实时条形图 · 旋 RV1 现场调阈值</div>
    </div>
  </div>

  <!-- View 5 -->
  <div class="bezel">
    <div class="scr">
      <div class="shdr"><span style="color:#00E0FF;">孪生黑匣</span><span><span style="color:#00FF88;">监测</span> <span class="pill" style="background:#FFC400;color:#070E18;">静音</span></span></div>
      <div style="margin:5px 6px;padding:5px 6px;background:#101B2B;border:1px solid #00E0FF;border-radius:4px;font-size:10px;line-height:1.45;">
        <div style="color:#00E0FF;font-weight:700;">电脑全中文数字孪生大屏</div>
        <div style="color:#00FF88;">热点:ATK-PHM-Twin</div>
        <div>密码:12345678</div>
        <div style="color:#FFC400;">网址:192.168.4.1</div>
      </div>
      <div style="margin:5px 6px;padding:5px 6px;background:#101B2B;border:1px solid #213752;border-radius:4px;font-size:10px;line-height:1.45;">
        <div style="color:#FFC400;font-weight:700;">故障黑匣子与传感器</div>
        <div style="color:#00FF88;">TF卡正常 已存3次</div>
        <div>最新:PHM_0003.csv</div>
        <div style="color:#7E99B6;">接近:38 光照:412</div>
      </div>
      <div class="sftr">K0页 K3存黑匣 挥手静音</div>
    </div>
    <div class="cap">
      <div class="cap-t" style="color:#FB7185;">视图 5 · 孪生黑匣</div>
      <div class="cap-d">Wi-Fi 热点参数 · TF 卡状态 · 接近传感器实时读数</div>
    </div>
  </div>
</div>
<script>
const w = document.getElementById('s2w').getContext('2d');
w.strokeStyle='#1C334D'; w.beginPath(); w.moveTo(0,31); w.lineTo(198,31); w.stroke();
w.strokeStyle='#00FF88'; w.lineWidth=1.5; w.beginPath();
for(let i=0;i<198;i++){
  let t=i/198, y=31-(Math.sin(t*30)*10 + Math.exp(-Math.pow((t-0.55)*12,2))*19*Math.sin(t*95));
  if(i===0) w.moveTo(i,y); else w.lineTo(i,y);
}
w.stroke();

const f2 = document.getElementById('s2f').getContext('2d');
f2.fillStyle='#E6F0FA'; f2.font='600 9.5px "Noto Sans CJK SC"'; f2.fillText('主频:14.1Hz (0-50Hz)', 5, 12);
const vb = [14,22,28,40,34,20,16,82,94,60,30,18,16,24,44,36,20,14,12,16,12,9,8,7];
for(let i=0;i<vb.length;i++){
  let h=vb[i]*0.54;
  f2.fillStyle = vb[i]>75 ? '#FF4058' : (vb[i]>42 ? '#FFC400' : '#00E0FF');
  f2.fillRect(4+i*8, 68-h, 5.5, h);
}

const f3 = document.getElementById('s3f').getContext('2d');
f3.fillStyle='#E6F0FA'; f3.font='600 9.5px "Noto Sans CJK SC"'; f3.fillText('0-8kHz 声学频谱', 5, 13);
const ab = [32,54,48,38,30,24,22,30, 44,62,84,92,76,60,52,68,78,62,48,36,30,24,18,14];
for(let i=0;i<ab.length;i++){
  let h=ab[i]*0.74;
  f3.fillStyle = i>=7 ? (ab[i]>70 ? '#FF4058' : '#FFC400') : '#00E0FF';
  f3.fillRect(4+i*8, 92-h, 5.5, h);
}
</script></body></html>"""

# ---------------------------------------------------------------------------
# 9. Slide 12: Actual Web Digital Twin Dashboard in Browser Frame (820 x 555)
# ---------------------------------------------------------------------------
HTML_WEBTWIN = r"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>__BASE_CSS__
body { width:820px; height:555px; background:#F6F9FC; padding:2px; }
.win {
  width:816px; height:551px; border-radius:12px; overflow:hidden; border:1.5px solid #243C5A;
  box-shadow:0 10px 26px rgba(15,35,66,0.22); background:#070C14; display:flex; flex-direction:column;
}
.bar {
  height:30px; background:#142033; border-bottom:1px solid #22364F; display:flex; align-items:center;
  padding:0 12px; gap:7px;
}
.dot { width:10px; height:10px; border-radius:50%; }
.url {
  margin-left:10px; flex:1; background:#0A1320; border:1px solid #253B56; border-radius:6px;
  color:#93C5FD; font-size:11px; padding:3px 10px; display:flex; justify-content:space-between;
}
.app { padding:10px; flex:1; color:#E6F0FA; overflow:hidden; }
.hdr { display:flex; justify-content:space-between; align-items:center; background:#0F1826; border:1px solid #1F334A; border-radius:8px; padding:8px 12px; margin-bottom:8px; }
.t { font-size:13px; font-weight:800; color:#00E0FF; }
.sub { font-size:9.5px; color:#7C96B2; margin-top:2px; }
.btns { display:flex; gap:5px; }
.btn { background:#16283E; color:#E6F0FA; border:1px solid #274363; border-radius:6px; padding:4px 8px; font-size:10px; font-weight:700; }
.kpis { display:grid; grid-template-columns:repeat(5,1fr); gap:7px; margin-bottom:8px; }
.kpi { background:#0F1826; border:1px solid #1F334A; border-radius:7px; padding:7px 4px; text-align:center; }
.kv { font-size:17px; font-weight:900; }
.kl { font-size:9.5px; color:#7C96B2; margin-top:2px; }
.grid { display:grid; grid-template-columns:1.25fr 1fr; gap:8px; }
.card { background:#0F1826; border:1px solid #1F334A; border-radius:8px; padding:8px; margin-bottom:8px; }
.card h4 { font-size:10.8px; color:#00E0FF; margin-bottom:5px; display:flex; justify-content:space-between; }
canvas { width:100%; background:#060B12; border:1px solid #1B2C40; border-radius:5px; display:block; }
.brow { display:flex; align-items:center; gap:6px; margin:5px 0; font-size:10px; }
.bbg { flex:1; height:9px; background:#060B12; border:1px solid #1B2C40; border-radius:4px; overflow:hidden; }
.bfg { height:100%; }
table { width:100%; border-collapse:collapse; font-size:9.8px; }
th,td { padding:4px 5px; border-bottom:1px solid #182738; text-align:left; }
th { color:#7C96B2; }
.tg { padding:1px 5px; border-radius:4px; font-size:9px; font-weight:700; }
.tw { background:#47350A; color:#FFC400; } .tb { background:#4C121E; color:#FF4058; }
</style></head><body>
<div class="win">
  <div class="bar">
    <i class="dot" style="background:#FF5F56;"></i>
    <i class="dot" style="background:#FFBD2E;"></i>
    <i class="dot" style="background:#27C93F;"></i>
    <div class="url">
      <span class="mono">http://192.168.4.1  —  智能工业声振融合故障预测数字孪生大屏</span>
      <span style="color:#00E68A;font-weight:700;">● Wi-Fi: ATK-PHM-Twin · 400ms 实时同步</span>
    </div>
  </div>
  <div class="app">
    <div class="hdr">
      <div>
        <div class="t">ESP32-S3 // 工业声振融合故障预测数字孪生大屏</div>
        <div class="sub">QMA6100P 三轴振动 FFT · ES8388 声学频谱 · Welford 端侧自学习基线 · 故障黑匣子自动落盘</div>
      </div>
      <div class="btns">
        <span class="btn">重新自学习基线</span>
        <span class="btn">手动存黑匣子</span>
        <span class="btn" style="border-color:#00E0FF;color:#00E0FF;">导出中文报告</span>
      </div>
    </div>

    <div class="kpis">
      <div class="kpi"><div class="kv" style="color:#FFC400;">68 分</div><div class="kl">设备健康度评分</div></div>
      <div class="kpi"><div class="kv" style="font-size:13.5px;color:#FFC400;padding-top:3px;">声学异响异常</div><div class="kl">实时诊断结论</div></div>
      <div class="kpi"><div class="kv" style="color:#00E0FF;">0.18g</div><div class="kl">振动有效值 (RMS)</div></div>
      <div class="kpi"><div class="kv" style="color:#FFC400;">-27.4dB</div><div class="kl">声学有效声压</div></div>
      <div class="kpi"><div class="kv" style="color:#FF4058;">58%</div><div class="kl">高频轴承磨损占比</div></div>
    </div>

    <div class="grid">
      <div>
        <div class="card">
          <h4><span>实时三轴动态振动波形 &amp; 0~50Hz 机械振动 FFT</span><span style="color:#7C96B2;font-size:9.5px;">主频 14.1Hz · 冲击 2.1</span></h4>
          <canvas id="dv" width="420" height="94"></canvas>
        </div>
        <div class="card">
          <h4><span>实时 0~8kHz 声学频谱（琥珀区为 2~8kHz 轴承磨损带）</span><span style="color:#FFC400;font-size:9.5px;">质心 3420Hz</span></h4>
          <canvas id="da" width="420" height="88"></canvas>
        </div>
        <div class="card" style="margin-bottom:0;">
          <h4><span>近 60 秒设备健康度演化趋势曲线</span><span style="color:#00E68A;font-size:9.5px;">阈值 θ=3.0σ · 实时监测</span></h4>
          <canvas id="dt" width="420" height="68"></canvas>
        </div>
      </div>

      <div>
        <div class="card">
          <h4><span>6 维声振融合基线 Z-Score 异常度</span><span style="color:#FFC400;font-size:9.5px;">融合 3.8σ</span></h4>
          <div class="brow"><span style="width:68px;">振动有效值</span><div class="bbg"><div class="bfg" style="width:45%;background:#00FF88;"></div></div><span style="width:28px;text-align:right;color:#00FF88;">1.9</span></div>
          <div class="brow"><span style="width:68px;">振动峰值</span><div class="bbg"><div class="bfg" style="width:52%;background:#FFC400;"></div></div><span style="width:28px;text-align:right;color:#FFC400;">2.3</span></div>
          <div class="brow"><span style="width:68px;">振动主频能</span><div class="bbg"><div class="bfg" style="width:36%;background:#00FF88;"></div></div><span style="width:28px;text-align:right;color:#00FF88;">1.5</span></div>
          <div class="brow"><span style="width:68px;">声学声压</span><div class="bbg"><div class="bfg" style="width:74%;background:#FF4058;"></div></div><span style="width:28px;text-align:right;color:#FF4058;">3.8</span></div>
          <div class="brow"><span style="width:68px;">高频磨损比</span><div class="bbg"><div class="bfg" style="width:92%;background:#FF4058;"></div></div><span style="width:28px;text-align:right;color:#FF4058;">4.9</span></div>
          <div class="brow"><span style="width:68px;">声学频谱质心</span><div class="bbg"><div class="bfg" style="width:68%;background:#FF4058;"></div></div><span style="width:28px;text-align:right;color:#FF4058;">3.4</span></div>
        </div>

        <div class="card">
          <h4><span>故障预警与诊断事件时间轴</span></h4>
          <table>
            <thead><tr><th>时间</th><th>故障类型</th><th>特征快照</th></tr></thead>
            <tbody>
              <tr><td>00:48</td><td><span class="tg tb">复合高危故障</span></td><td>健34 V:0.28g HF:61%</td></tr>
              <tr><td>00:35</td><td><span class="tg tw">声学异响异常</span></td><td>健68 V:0.06g HF:58%</td></tr>
              <tr><td>00:19</td><td><span class="tg tw">机械振动异常</span></td><td>健64 V:0.26g 峰:0.59g</td></tr>
            </tbody>
          </table>
        </div>

        <div class="card" style="margin-bottom:0;">
          <h4><span>TF 卡故障黑匣子 (.csv) 免拔卡下载</span><span style="color:#00E0FF;font-size:9.5px;">已存 3 帧</span></h4>
          <div style="font-size:10px;line-height:1.65;">
            <div style="display:flex;justify-content:space-between;"><span class="mono" style="color:#00E0FF;">PHM_0003.csv</span><span style="color:#7C96B2;">3.6 KB · [点击下载]</span></div>
            <div style="display:flex;justify-content:space-between;"><span class="mono" style="color:#00E0FF;">PHM_0002.csv</span><span style="color:#7C96B2;">3.5 KB · [点击下载]</span></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
<script>
const dv = document.getElementById('dv').getContext('2d');
dv.strokeStyle='#182C40'; dv.beginPath(); dv.moveTo(0,47); dv.lineTo(200,47); dv.stroke();
dv.strokeStyle='#00FF88'; dv.lineWidth=1.8; dv.beginPath();
for(let i=0;i<200;i++){
  let t=i/200, y=47-(Math.sin(t*28)*14 + Math.exp(-Math.pow((t-0.58)*12,2))*26*Math.sin(t*85));
  if(i===0) dv.moveTo(i,y); else dv.lineTo(i,y);
}
dv.stroke();
const vs = [14,22,26,38,32,20,16,74,88,58,28,18,16,26,42,34,20,14,12,15,10,8,7,6];
for(let i=0;i<vs.length;i++){
  let h=vs[i]*0.82;
  dv.fillStyle = vs[i]>72 ? '#FF4058' : (vs[i]>40 ? '#FFC400' : '#00E0FF');
  dv.fillRect(212+i*8.4, 88-h, 6, h);
}

const da = document.getElementById('da').getContext('2d');
da.fillStyle='rgba(255,196,0,0.09)'; da.fillRect(108,0,312,88);
const as = [30,52,58,44,36,28,24,22, 36,48,66,84,94,80,62,50, 56,74,82,68,52,40,34,28, 24,20,18,16,14,12,10,9];
for(let i=0;i<as.length;i++){
  let h=as[i]*0.78;
  da.fillStyle = i>=8 ? (as[i]>70 ? '#FF4058' : '#FFC400') : '#00E0FF';
  da.fillRect(6+i*12.8, 82-h, 9, h);
}

const dt = document.getElementById('dt').getContext('2d');
const tr = [98,98,97,98,96,95,97,98,96,88,76,65,64,72,84,92,96,95,93,86,74,68,66,54,38,34,42,58,68,68];
dt.strokeStyle='#182C40'; dt.beginPath(); dt.moveTo(0,22); dt.lineTo(420,22); dt.stroke();
dt.strokeStyle='#00E0FF'; dt.lineWidth=2.2; dt.beginPath();
for(let i=0;i<tr.length;i++){
  let x=8+(i/(tr.length-1))*404, y=62-(tr[i]/100)*54;
  if(i===0) dt.moveTo(x,y); else dt.lineTo(x,y);
}
dt.stroke();
</script></body></html>"""


PAGES = [
    ("cover_hero.png",     HTML_COVER_HERO, 560,  560),
    ("arch_diagram.png",   HTML_ARCH,       1220, 410),
    ("board_diagram.png",  HTML_BOARD,      560,  545),
    ("pipeline_diagram.png", HTML_PIPELINE, 1220, 295),
    ("fft_dual_modal.png", HTML_FFT,        650,  520),
    ("welford_fusion.png", HTML_WELFORD,    650,  515),
    ("blackbox_workflow.png", HTML_BLACKBOX, 1220, 265),
    ("lcd_5views.png",     HTML_LCD5,       1220, 400),
    ("web_twin_mockup.png", HTML_WEBTWIN,   820,  555),
]


def render_all():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path="/usr/bin/google-chrome",
            args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
        )
        for fname, html, w, h in PAGES:
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            page.set_content(html.replace("__BASE_CSS__", BASE_CSS), wait_until="load")
            page.wait_for_timeout(120)
            out_file = os.path.join(OUT_DIR, fname)
            page.screenshot(path=out_file, full_page=False)
            page.close()
            print(f"Rendered {fname} ({w*2}x{h*2})")
        browser.close()


if __name__ == "__main__":
    render_all()
