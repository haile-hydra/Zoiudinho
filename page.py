PAGE = r"""<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b1020">
<title>Verbena</title>
<style>
  * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
  html, body { margin: 0; height: 100%; background: #0b1020; color: #e8f6ff;
    font-family: system-ui, sans-serif; overflow: hidden; user-select: none; }
  #app { height: 100%; display: flex; flex-direction: column; align-items: center;
    justify-content: space-between; padding: 3vmin; }
  #top { width: 100%; display: flex; justify-content: space-between; align-items: baseline; }
  #clock { font-size: 11vmin; font-weight: 800; letter-spacing: .04em; color: #7df9ff;
    text-shadow: 0 0 18px rgba(125,249,255,.55); font-variant-numeric: tabular-nums; }
  #date { font-size: 3.4vmin; color: #9db8d2; text-transform: capitalize; }
  #battery { font-size: 3.4vmin; color: #ffd479; text-align: right; }
  #pc { font-size: 3.2vmin; color: #8dffb0; text-align: right; }
  #face { position: relative; width: min(86vw, 120vmin); height: 44vmin; cursor: pointer; }
  :root { --eye: #7df9ff; }
  .eye { position: absolute; top: 50%; width: 17vmin; height: 24vmin; border-radius: 45%;
    background: var(--eye); box-shadow: 0 0 34px var(--eye);
    transform: translate(-50%, -50%); transition: height .12s, width .2s, border-radius .2s, background .3s; }
  /* Estilo Toon: olho branco grande com íris */
  body[data-style="toon"] .eye { width: 27vmin; height: 32vmin; border-radius: 50%;
    background: radial-gradient(circle at 50% 55%, #111 0 16%, var(--eye) 17% 34%, #fff 36% 100%);
    box-shadow: 0 0 26px rgba(255,255,255,.35), inset 0 -3vmin 5vmin rgba(0,0,0,.18); }
  body[data-style="toon"].blink .eye, body[data-style="toon"] .blink .eye { height: 3vmin; }
  /* Estilo Button: botão de costura com 4 furos */
  body[data-style="button"] .eye { width: 24vmin; height: 24vmin; border-radius: 50%;
    background:
      radial-gradient(circle at 38% 38%, #0b1020 0 7%, transparent 8%),
      radial-gradient(circle at 62% 38%, #0b1020 0 7%, transparent 8%),
      radial-gradient(circle at 38% 62%, #0b1020 0 7%, transparent 8%),
      radial-gradient(circle at 62% 62%, #0b1020 0 7%, transparent 8%),
      radial-gradient(circle at 35% 30%, #ffffff88, transparent 45%),
      var(--eye);
    box-shadow: 0 0 26px var(--eye), inset 0 0 0 1.2vmin rgba(0,0,0,.25); }
  /* Estilo Robô: retângulo arredondado */
  body[data-style="robo"] .eye { width: 22vmin; height: 13vmin; border-radius: 4vmin; }
  /* Estilo Gato: olho amendoado com pupila vertical */
  body[data-style="gato"] .eye { width: 26vmin; height: 17vmin; border-radius: 90% 10% 90% 10%;
    background: radial-gradient(ellipse 12% 42% at 50% 50%, #0b1020 0 90%, transparent 100%), var(--eye); }
  /* Brilho nos olhos para dar vida */
  .eye::before { content: ""; position: absolute; left: 22%; top: 14%; width: 26%; height: 20%;
    border-radius: 50%; background: rgba(255,255,255,.85); filter: blur(1px); }
  body[data-style="button"] .eye::before, body[data-style="robo"] .eye::before { display: none; }
  body[data-style="toon"] .eye::before { left: 38%; top: 30%; width: 16%; height: 13%; }
  /* Estilo Bad Boy: olhos inclinados e bravos */
  body[data-style="badboy"] .eye { width: 24vmin; height: 15vmin; border-radius: 2vmin;
    background: linear-gradient(180deg, #fff 0 18%, var(--eye) 20% 100%);
    clip-path: polygon(0 38%, 100% 0, 100% 72%, 0 100%); }
  body[data-style="badboy"] #eyeR { clip-path: polygon(0 0, 100% 38%, 100% 100%, 0 72%); }
  /* Estilo Estrela: olhos de estrela */
  body[data-style="estrela"] .eye { width: 26vmin; height: 26vmin; border-radius: 0;
    clip-path: polygon(50% 0, 63% 35%, 100% 35%, 70% 57%, 82% 100%, 50% 74%, 18% 100%, 30% 57%, 0 35%, 37% 35%); }
  /* Estilo Coração: olhos de coração */
  body[data-style="coracao"] .eye { width: 25vmin; height: 24vmin; border-radius: 0;
    clip-path: polygon(50% 100%, 8% 58%, 0 32%, 12% 10%, 32% 4%, 50% 20%, 68% 4%, 88% 10%, 100% 32%, 92% 58%); }
  /* Estilo Alien: olhos grandes inclinados */
  body[data-style="alien"] .eye { width: 20vmin; height: 30vmin; border-radius: 100% 8% 100% 8%;
    background: radial-gradient(circle at 38% 32%, #ffffffcc 0 8%, transparent 22%),
      radial-gradient(circle at 50% 55%, #0b1020 0 26%, var(--eye) 55%, #123 100%); }
  body[data-style="alien"] #eyeR { border-radius: 8% 100% 8% 100%; }
  /* Estilo Diabo: olhos vermelhos bravos com chama */
  body[data-style="diabo"] .eye { width: 24vmin; height: 18vmin; border-radius: 2vmin;
    background: radial-gradient(ellipse 14% 46% at 50% 55%, #0b1020 0 90%, transparent 100%),
      linear-gradient(180deg, #ffd479 0 22%, #ff5a3c 45%, #c40f2e 100%);
    box-shadow: 0 0 38px rgba(255,60,40,.9);
    clip-path: polygon(0 30%, 100% 0, 100% 78%, 0 100%); }
  body[data-style="diabo"] #eyeR { clip-path: polygon(0 0, 100% 30%, 100% 100%, 0 78%); }
  body[data-style="diabo"] .eye::before { display: none; }
  /* Estilo Anjinho: olhos suaves com auréola dourada */
  body[data-style="anjinho"] .eye { width: 22vmin; height: 26vmin; border-radius: 50%;
    background: radial-gradient(circle at 50% 58%, #2b3a55 0 20%, #bfe3ff 24% 48%, #fff 55% 100%);
    box-shadow: 0 0 30px rgba(255,226,150,.85); }
  body[data-style="anjinho"] .eye::after { content: ""; position: absolute; left: 50%; top: -34%;
    width: 86%; height: 26%; border: 1vmin solid #ffd479; border-radius: 50%;
    transform: translateX(-50%) rotate(-6deg); box-shadow: 0 0 18px #ffd479; }
  #eyeL { left: 30%; } #eyeR { left: 70%; }
  .blink .eye { height: 2.2vmin; }
  .happy .eye { height: 13vmin; border-radius: 50% 50% 45% 45% / 90% 90% 20% 20%; background: #8dffb0;
    box-shadow: 0 0 34px rgba(141,255,176,.85); }
  .sleepy .eye { height: 6vmin; background: #5f7fa6; box-shadow: none; }
  .listening .eye { background: #ffb3ec; box-shadow: 0 0 40px rgba(255,179,236,.9); }
  #mouth { position: absolute; left: 50%; top: 82%; width: 12vmin; height: 6vmin;
    border-bottom: 1.6vmin solid var(--eye); border-radius: 50%;
    transform: translate(-50%, -50%); transition: all .2s; }
  .happy #mouth { width: 16vmin; height: 9vmin; border-color: #8dffb0; }
  .sleepy #mouth { width: 6vmin; height: 2vmin; border-color: #5f7fa6; }
  #bubble { min-height: 8vmin; max-width: 92vw; text-align: center; font-size: 4.2vmin;
    color: #e8f6ff; background: rgba(125,249,255,.08); border: 1px solid rgba(125,249,255,.25);
    border-radius: 3vmin; padding: 2vmin 3.5vmin; }
  #buttons { display: flex; gap: 2vmin; flex-wrap: wrap; justify-content: center; }
  button { font-size: 3.6vmin; padding: 2vmin 3.4vmin; border-radius: 999px; border: 1px solid rgba(125,249,255,.4);
    background: rgba(125,249,255,.1); color: #e8f6ff; }
  button:active { background: rgba(125,249,255,.3); }
  #mic { background: rgba(255,179,236,.16); border-color: rgba(255,179,236,.55); }
  #tabs { display:flex; gap:2vmin; }
  #tabs button.on { background:rgba(141,255,176,.28); border-color:#8dffb0; color:#dfffe8; }
  #dash { display:none; width:100%; flex:1; flex-direction:column; justify-content:center; gap:2.2vmin; }
  body.dash #dash { display:flex; }
  body.dash #face, body.dash #bubble { display:none; }
  .gauges { display:grid; grid-template-columns:repeat(4,1fr); gap:2vmin; width:100%; }
  .gauge { background:rgba(125,249,255,.06); border:1px solid rgba(125,249,255,.22); border-radius:3vmin; padding:1.2vmin; text-align:center; }
  .gauge svg { width:100%; height:19vmin; }
  .gauge .name { font-size:3.2vmin; font-weight:800; letter-spacing:.12em; color:#9db8d2; }
  .gauge .val { font-size:4.6vmin; font-weight:800; color:#e8f6ff; font-variant-numeric:tabular-nums; }
  .gauge .sub { font-size:2.7vmin; color:#9db8d2; min-height:3.4vmin; }
  .arc { fill:none; stroke:#22344d; stroke-width:11; stroke-linecap:round; }
  .fill { fill:none; stroke:#7df9ff; stroke-width:11; stroke-linecap:round; transition:stroke-dasharray .6s, stroke .6s; }
  .needle { stroke:#ffd479; stroke-width:4; stroke-linecap:round; transition:transform .6s; transform-origin:60px 62px; }
  .hub { fill:#ffd479; }
  #dashinfo { display:grid; grid-template-columns:repeat(4,1fr); gap:2vmin; text-align:center; }
  .info { background:rgba(141,255,176,.06); border:1px solid rgba(141,255,176,.2); border-radius:3vmin; padding:1.6vmin; }
  .info b { display:block; font-size:3.8vmin; color:#8dffb0; font-variant-numeric:tabular-nums; }
  .info span { font-size:2.7vmin; color:#9db8d2; }
  #dashmsg { text-align:center; color:#9db8d2; font-size:3.2vmin; }
  .tick { stroke:#3d5a7a; stroke-width:2; }
  #panelBtn { align-self:center; }
  /* Painel Neon: velocímetro de carro com brilho */
  body[data-panel="neon"] .gauge { background:radial-gradient(circle at 50% 65%, rgba(125,249,255,.16), rgba(10,16,32,.9) 70%);
    border-color:rgba(125,249,255,.55); box-shadow:0 0 24px rgba(125,249,255,.35), inset 0 0 30px rgba(125,249,255,.12); }
  body[data-panel="neon"] .fill { filter:drop-shadow(0 0 6px currentColor); }
  body[data-panel="neon"] .val { text-shadow:0 0 14px rgba(125,249,255,.8); }
  /* Painel Corrida: vermelho e laranja, clima de pista */
  body[data-panel="corrida"] .gauge { background:linear-gradient(160deg, rgba(255,90,60,.16), rgba(20,8,8,.92) 65%);
    border-color:rgba(255,140,60,.6); box-shadow:0 0 24px rgba(255,90,60,.35); }
  body[data-panel="corrida"] .needle { stroke:#ff5a3c; stroke-width:5; }
  body[data-panel="corrida"] .hub { fill:#ff5a3c; }
  body[data-panel="corrida"] .val { color:#ffd9c9; text-shadow:0 0 14px rgba(255,90,60,.85); font-style:italic; }
  body[data-panel="corrida"] .info { border-color:rgba(255,140,60,.45); }
  body[data-panel="corrida"] .info b { color:#ffb37d; }
  /* Painel Terminal: verde hacker, fonte mono */
  body[data-panel="terminal"] #dash { font-family:ui-monospace, monospace; }
  body[data-panel="terminal"] .gauge, body[data-panel="terminal"] .info {
    background:rgba(0,20,8,.92); border-color:rgba(80,255,140,.5); border-radius:1vmin;
    box-shadow:inset 0 0 24px rgba(80,255,140,.12); }
  body[data-panel="terminal"] .val, body[data-panel="terminal"] .info b { color:#5cff8c; text-shadow:0 0 10px rgba(80,255,140,.8); }
  body[data-panel="terminal"] .needle { stroke:#5cff8c; }
  body[data-panel="terminal"] .hub { fill:#5cff8c; }
  /* Painel Holograma: roxo e ciano translúcido */
  body[data-panel="holograma"] .gauge { background:linear-gradient(150deg, rgba(195,155,255,.2), rgba(125,249,255,.08));
    border-color:rgba(195,155,255,.65); border-radius:50% 50% 3vmin 3vmin;
    box-shadow:0 0 28px rgba(195,155,255,.45), inset 0 0 34px rgba(125,249,255,.18); }
  body[data-panel="holograma"] .val { color:#e9dcff; text-shadow:0 0 16px rgba(195,155,255,.95); }
  body[data-panel="holograma"] .needle { stroke:#c39bff; }
  body[data-panel="holograma"] .hub { fill:#c39bff; }
  body[data-panel="holograma"] .info { border-color:rgba(195,155,255,.5); }
  body[data-panel="holograma"] .info b { color:#d9c2ff; }
  @media (orientation:portrait) { .gauges,#dashinfo{grid-template-columns:repeat(2,1fr);} .gauge svg{height:24vmin;} }
</style>
</head>
<body>
<div id="app">
  <div id="top">
    <div><div id="clock">--:--</div><div id="date"></div></div>
    <div><div id="battery"></div><div id="pc"></div></div>
  </div>
  <div id="tabs"><button id="tabFace" class="on">👀 Olhinhos</button><button id="tabDash">🏎 Painel</button></div>
  <div id="dash">
    <div class="gauges">
      <div class="gauge" id="gCpu"></div><div class="gauge" id="gGpu"></div>
      <div class="gauge" id="gRam"></div><div class="gauge" id="gDisk"></div>
    </div>
    <div id="dashinfo">
      <div class="info"><b id="netDown">--</b><span>⬇ rede</span></div>
      <div class="info"><b id="netUp">--</b><span>⬆ rede</span></div>
      <div class="info"><b id="pcBatt">--</b><span>bateria do PC</span></div>
      <div class="info"><b id="uptime">--</b><span>PC ligado</span></div>
    </div>
    <div id="dashmsg">Desliza o dedo para voltar aos olhinhos.</div>
    <button id="panelBtn">🏎 Trocar painel</button>
  </div>
  <div id="face" title="Toca em mim">
    <div class="eye" id="eyeL"></div><div class="eye" id="eyeR"></div><div id="mouth"></div>
  </div>
  <div id="bubble">Oi, Halisson. Toca em mim ou aperta o microfone e fala comigo.</div>
  <div id="buttons">
    <button id="mic">🎙 Falar</button>
    <button data-say="horas">Que horas são?</button>
    <button data-say="bateria">Bateria</button>
    <button data-say="lanterna">Lanterna</button>
    <button data-say="piada">Conta uma piada</button>
    <button id="styleBtn">👀 Trocar olhinhos</button>
    <button id="colorBtn">🎨 Cor</button>
  </div>
</div>
<script>
/* Token de sessão injetado pelo server.py: os POST /api/* exigem-no.
   Uma página de outro site não consegue lê-lo (CORS) nem pôr o cabeçalho. */
const SESSION = '__VERBENA_SESSION__';
const _fetch = window.fetch.bind(window);
window.fetch = (url, opts = {}) => {
  if (typeof url === 'string' && url.startsWith('/api/')) {
    opts = { ...opts, headers: { ...(opts.headers || {}), 'X-Verbena-Session': SESSION } };
  }
  return _fetch(url, opts);
};
const face = document.getElementById('face'), bubble = document.getElementById('bubble');
const eyes = [document.getElementById('eyeL'), document.getElementById('eyeR')];
let moodTimer = null, torchOn = false;
function setMood(mood, ms = 2600) {
  face.className = mood; clearTimeout(moodTimer);
  if (ms) moodTimer = setTimeout(() => face.className = '', ms);
}
function blink() {
  if (!face.className) { face.classList.add('blink'); setTimeout(() => face.classList.remove('blink'), 140); }
  setTimeout(blink, 1800 + Math.random() * 3200);
}
blink();
/* Troca de olhinhos: estilo e cor, lembrados no aparelho */
const EYE_STYLES = [
  ['classico', 'olhinhos clássicos, humor tranquilo'], ['toon', 'olhinhos Toon, humor animado'],
  ['button', 'olhinhos Button, humor enfadado'], ['robo', 'olhinhos de robô, humor lógico'],
  ['gato', 'olhinhos de gato, humor preguiçoso'], ['badboy', 'olhinhos Bad Boy, humor malandro'],
  ['estrela', 'olhinhos de estrela, humor sonhador'], ['coracao', 'olhinhos de coração, humor apaixonado'],
  ['alien', 'olhinhos de alien, humor curioso'], ['diabo', 'olhinhos do diabo, humor pesado'],
  ['anjinho', 'olhinhos de anjinho, humor doce']
];
/* Voz por estilo: tom e ritmo mudam com a personalidade (v9) */
const VOICE_PROFILES = {
  classico: { rate: 1.05, pitch: 1.0 },  toon:    { rate: 1.28, pitch: 1.35 },
  button:   { rate: 0.88, pitch: 0.72 }, robo:    { rate: 0.98, pitch: 0.58 },
  gato:     { rate: 0.82, pitch: 0.78 }, badboy:  { rate: 1.08, pitch: 0.85 },
  estrela:  { rate: 0.94, pitch: 1.3 },  coracao: { rate: 1.02, pitch: 1.25 },
  alien:    { rate: 1.16, pitch: 1.62 }, diabo:   { rate: 0.78, pitch: 0.5 },
  anjinho:  { rate: 0.92, pitch: 1.52 }
};
function voiceProfile() { return VOICE_PROFILES[EYE_STYLES[styleIdx][0]] || VOICE_PROFILES.classico; }
const EYE_COLORS = [
  ['#7df9ff', 'azul neon'], ['#8dffb0', 'verde'], ['#ffb3ec', 'rosa'],
  ['#c39bff', 'roxo'], ['#ffd479', 'amarelo'], ['#ff9d6c', 'laranja'], ['#ff7d7d', 'vermelho']
];
let styleIdx = Math.max(0, EYE_STYLES.findIndex(s => s[0] === localStorage.getItem('eyeStyle')));
let colorIdx = Math.max(0, EYE_COLORS.findIndex(c => c[0] === localStorage.getItem('eyeColor')));
function applyEyes(announce) {
  document.body.dataset.style = EYE_STYLES[styleIdx][0];
  document.documentElement.style.setProperty('--eye', EYE_COLORS[colorIdx][0]);
  localStorage.setItem('eyeStyle', EYE_STYLES[styleIdx][0]);
  localStorage.setItem('eyeColor', EYE_COLORS[colorIdx][0]);
  if (announce) say(`Pronto: ${EYE_STYLES[styleIdx][1]}, cor ${EYE_COLORS[colorIdx][1]}. Gostou?`);
}
applyEyes(false);
function cycleStyle() { styleIdx = (styleIdx + 1) % EYE_STYLES.length; setMood('happy'); applyEyes(true); }
function cycleColor() { colorIdx = (colorIdx + 1) % EYE_COLORS.length; setMood('happy'); applyEyes(true); }
document.getElementById('styleBtn').addEventListener('click', cycleStyle);
document.getElementById('colorBtn').addEventListener('click', cycleColor);
/* Painéis do ThinkPad: 4 temas, escolha lembrada no aparelho */
const PANELS = [
  ['neon', 'painel neon, velocímetro de carro'], ['corrida', 'painel corrida, vermelho de pista'],
  ['terminal', 'painel terminal, verde hacker'], ['holograma', 'painel holograma, roxo tecnológico']
];
let panelIdx = Math.max(0, PANELS.findIndex(p => p[0] === localStorage.getItem('panelStyle')));
function applyPanel(announce) {
  document.body.dataset.panel = PANELS[panelIdx][0];
  localStorage.setItem('panelStyle', PANELS[panelIdx][0]);
  if (announce) say(`Pronto: ${PANELS[panelIdx][1]}.`);
}
applyPanel(false);
function cyclePanel() { panelIdx = (panelIdx + 1) % PANELS.length; applyPanel(true); pc(); }
document.getElementById('panelBtn').addEventListener('click', cyclePanel);
addEventListener('pointermove', e => {
  const r = face.getBoundingClientRect();
  const dx = Math.max(-1, Math.min(1, (e.clientX - (r.left + r.width / 2)) / r.width));
  const dy = Math.max(-1, Math.min(1, (e.clientY - (r.top + r.height / 2)) / r.height));
  eyes.forEach(eye => eye.style.transform = `translate(calc(-50% + ${dx * 3.2}vmin), calc(-50% + ${dy * 2.4}vmin))`);
});
face.addEventListener('pointerdown', () => {
  setMood('happy');
  fetch('/api/vibrate', { method: 'POST' }).catch(() => {});
  say(pick(['Hehe, cócegas!', 'Oi! Tô aqui.', 'Adoro quando você toca em mim.', 'Pronta pra ajudar, Halisson.']));
});
function clock() {
  const now = new Date();
  document.getElementById('clock').textContent =
    now.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
  document.getElementById('date').textContent =
    now.toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' });
  const h = now.getHours();
  if ((h >= 23 || h < 7) && !face.className) setMood('sleepy', 0);
}
clock(); setInterval(clock, 10000);
async function battery() {
  try {
    const s = await (await fetch('/api/status')).json();
    if (s.battery && s.battery.level != null) {
      document.getElementById('battery').textContent =
        `🔋 ${s.battery.level}%${s.battery.charging ? ' ⚡' : ''} · ${Math.round(s.battery.temp ?? 0)}°C`;
      return s.battery;
    }
  } catch (e) {}
  return null;
}
battery(); setInterval(battery, 60000);
function gauge(el, name, pct, val, sub) {
  const p = pct == null ? 0 : Math.max(0, Math.min(100, pct));
  const len = 151, dash = (len * p / 100).toFixed(1);
  const ang = -90 + p * 1.8;
  const theme = document.body.dataset.panel || 'neon';
  const base = {neon:'#7df9ff', corrida:'#ff8c3c', terminal:'#5cff8c', holograma:'#c39bff'}[theme] || '#7df9ff';
  const color = p > 85 ? '#ff7d7d' : p > 65 ? '#ffd479' : base;
  let ticks = '';
  for (let i = 0; i <= 10; i++) {
    const a = Math.PI * (1 - i / 10), big = i % 5 === 0;
    const r1 = big ? 38 : 42, r2 = 47;
    ticks += `<line class="tick" x1="${(60 + r1 * Math.cos(a)).toFixed(1)}" y1="${(66 - r1 * Math.sin(a)).toFixed(1)}" x2="${(60 + r2 * Math.cos(a)).toFixed(1)}" y2="${(66 - r2 * Math.sin(a)).toFixed(1)}"/>`;
  }
  el.innerHTML = `<svg viewBox="0 0 120 78">${ticks}<path class="arc" d="M14 66 A48 48 0 0 1 106 66"/><path class="fill" style="stroke:${color};color:${color}" stroke-dasharray="${dash} ${len}" d="M14 66 A48 48 0 0 1 106 66"/><line class="needle" style="transform:rotate(${ang}deg)" x1="60" y1="62" x2="60" y2="26"/><circle class="hub" cx="60" cy="62" r="5"/></svg><div class="name">${name}</div><div class="val">${val}</div><div class="sub">${sub || ''}</div>`;
}
function fmtRate(bps) {
  if (bps == null) return '--';
  if (bps > 1048576) return (bps/1048576).toFixed(1) + ' MB/s';
  if (bps > 1024) return Math.round(bps/1024) + ' KB/s';
  return Math.round(bps) + ' B/s';
}
function showDash(on) {
  document.body.classList.toggle('dash', on);
  document.getElementById('tabFace').classList.toggle('on', !on);
  document.getElementById('tabDash').classList.toggle('on', on);
  if (on) pc();
}
document.getElementById('tabFace').addEventListener('click', () => showDash(false));
document.getElementById('tabDash').addEventListener('click', () => showDash(true));
let touchX = null;
addEventListener('touchstart', e => { touchX = e.touches[0].clientX; }, {passive:true});
addEventListener('touchend', e => {
  if (touchX == null) return;
  const dx = e.changedTouches[0].clientX - touchX; touchX = null;
  if (Math.abs(dx) > 70) showDash(dx < 0);
}, {passive:true});
let pcBusy = false;
async function pc() {
  if (pcBusy) return null;
  pcBusy = true;
  try {
    const s = await (await fetch('/api/pc')).json();
    if (s.pc) {
      const d = s.pc;
      document.getElementById('pc').textContent =
        `🖥 CPU ${d.cpu_percent ?? '--'}% · RAM ${d.ram_used_gb}/${d.ram_total_gb} GB · C: ${d.disk_free_gb} GB livres`;
      const ramPct = d.ram_percent ?? (d.ram_total_gb ? d.ram_used_gb / d.ram_total_gb * 100 : null);
      const diskPct = d.disk_percent ?? null;
      gauge(document.getElementById('gCpu'), 'CPU', d.cpu_percent, (d.cpu_percent ?? '--') + '%', 'processador');
      gauge(document.getElementById('gGpu'), 'GPU', d.gpu_percent, d.gpu_percent == null ? '--' : d.gpu_percent + '%', d.gpu_name || 'placa gráfica');
      gauge(document.getElementById('gRam'), 'RAM', ramPct, Math.round(ramPct ?? 0) + '%', `${d.ram_used_gb} / ${d.ram_total_gb} GB`);
      gauge(document.getElementById('gDisk'), 'DISCO C:', diskPct, diskPct == null ? d.disk_free_gb + ' GB' : Math.round(diskPct) + '%', `${d.disk_free_gb} GB livres`);
      document.getElementById('netDown').textContent = fmtRate(d.net_down_bps);
      document.getElementById('netUp').textContent = fmtRate(d.net_up_bps);
      document.getElementById('pcBatt').textContent = d.battery_percent == null ? '--' : d.battery_percent + '%' + (d.battery_charging ? ' ⚡' : '');
      document.getElementById('uptime').textContent = d.uptime_hours == null ? '--' : d.uptime_hours + ' h';
      document.getElementById('dashmsg').textContent = 'ThinkPad ao vivo · desliza para voltar aos olhinhos.';
      return s.pc;
    }
  } catch (e) {}
  finally { pcBusy = false; }
  document.getElementById('pc').textContent = '';
  return null;
}
pc(); setInterval(() => { if (!document.hidden && document.body.classList.contains('dash')) pc(); }, 2000);
function pick(list) { return list[Math.floor(Math.random() * list.length)]; }
const history = [];
function browserVoice() {
  const voices = speechSynthesis.getVoices();
  return voices.find(v => v.lang && v.lang.toLowerCase().startsWith('pt-br'))
      || voices.find(v => v.lang && v.lang.toLowerCase().startsWith('pt')) || null;
}
if ('speechSynthesis' in window) speechSynthesis.onvoiceschanged = () => {};
async function say(text) {
  bubble.textContent = text;
  // Voz do Chrome primeiro: enfileira frase a frase, sem atropelar nem sumir.
  if ('speechSynthesis' in window) {
    speechSynthesis.cancel();
    const chunks = (text.match(/[^.!?…]+[.!?…]*/g) || [text]).map(c => c.trim()).filter(Boolean);
    if (!chunks.length) return;
    let spoke = false;
    for (const chunk of chunks) {
      const u = new SpeechSynthesisUtterance(chunk);
      u.lang = 'pt-BR'; const vp = voiceProfile(); u.rate = vp.rate; u.pitch = vp.pitch;
      const voice = browserVoice();
      if (voice) u.voice = voice;
      u.onstart = () => { spoke = true; };
      speechSynthesis.speak(u);
    }
    // Se o Chrome ficar mudo, cai para o TTS do Termux.
    setTimeout(() => {
      if (!spoke && !speechSynthesis.speaking) {
        fetch('/api/say?text=' + encodeURIComponent(text), { method: 'POST' }).catch(() => {});
      }
    }, 900);
    return;
  }
  fetch('/api/say?text=' + encodeURIComponent(text), { method: 'POST' }).catch(() => {});
}
async function chat(raw) {
  history.push({ role: 'user', content: raw });
  if (history.length > 24) history.splice(0, history.length - 24);
  bubble.textContent = 'Pensando…';
  setMood('listening', 0);
  try {
    const r = await (await fetch('/api/chat', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ history, style: EYE_STYLES[styleIdx][0] })
    })).json();
    setMood('');
    if (r.ok && r.reply) {
      history.push({ role: 'assistant', content: r.reply });
      return say(r.reply);
    }
    if (r.configured === false) {
      return say(`Ouvi: “${raw}”. Meu cérebro de conversa ainda não foi ligado; por enquanto entendo “que horas são”, “bateria”, “lanterna” e “abre o Termux”.`);
    }
    return say('Meu cérebro tropeçou agora. Tenta de novo daqui a pouquinho.');
  } catch (e) {
    setMood('');
    return say('Não consegui pensar agora. O servidor ainda está vivo no Termux?');
  }
}
async function command(raw) {
  const text = raw.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  const now = new Date();
  if (/hora|que horas/.test(text)) return say(`São ${now.getHours()} horas e ${now.getMinutes()} minutos.`);
  if (/bateria|carga/.test(text)) {
    const b = await battery();
    return say(b ? `Estou com ${b.level} por cento de bateria${b.charging ? ', carregando' : ''}.`
                 : 'Não consigo ler a bateria. O Termux:API está instalado?');
  }
  if (/computador|thinkpad|\bpc\b|cpu|processador/.test(text)) {
    const s = await pc();
    return say(s ? `O ThinkPad está com CPU a ${s.cpu_percent} por cento, RAM ${s.ram_used_gb} de ${s.ram_total_gb} gigas e ${s.disk_free_gb} gigas livres no disco.`
                 : 'Não consigo falar com o ThinkPad agora. O agente do PC está ligado?');
  }
  if (/(troca|muda|outros?).*(olh|olhos|cara)/.test(text)) { showDash(false); return cycleStyle(); }
  if (/(troca|muda).*(cor)/.test(text)) { showDash(false); return cycleColor(); }
  if (/(troca|muda|outro).*(painel|velocimetro|tema)/.test(text)) { showDash(true); return cyclePanel(); }
  if (/painel|velocimetro|dashboard|dados do computador/.test(text)) { showDash(true); return say('Painel do ThinkPad na tela.'); }
  if (/olhinhos|olhos|volta|cara/.test(text)) { showDash(false); return say('Voltei.'); }
  if (/lanterna|flash|torch/.test(text)) {
    torchOn = !torchOn;
    await fetch('/api/torch?on=' + (torchOn ? '1' : '0'), { method: 'POST' }).catch(() => {});
    return say(torchOn ? 'Lanterna acesa.' : 'Lanterna apagada.');
  }
  if (/piada/.test(text)) {
    setMood('happy');
    return say(pick([
      'Por que o computador foi ao médico? Porque estava com vírus.',
      'O que o zero disse pro oito? Que cinto bonito!',
      'Por que o programador confunde Halloween com Natal? Porque OCT 31 é igual a DEC 25.'
    ]));
  }
  if (/dormir|sono|boa noite/.test(text)) { setMood('sleepy', 0); return say('Boa noite, Halisson. Dorme bem.'); }
  if (/acorda|bom dia|oi|ola/.test(text)) { setMood('happy'); return say('Oi, Halisson! Acordei. O que vamos fazer?'); }
  const apps = { navegador: 'navegador', chrome: 'navegador', termux: 'termux', terminal: 'termux',
    arquivo: 'arquivos', configurac: 'configuracoes', ajustes: 'configuracoes', camera: 'camera', foto: 'camera' };
  for (const [word, app] of Object.entries(apps)) {
    if (text.includes(word)) {
      await fetch('/api/launch?app=' + app, { method: 'POST' }).catch(() => {});
      return say('Abrindo pra você.');
    }
  }
  if (/quem e voce|seu nome/.test(text)) return say('Eu sou a Verbena, sua companheirinha aqui no Redmi.');
  return chat(raw);
}
document.querySelectorAll('[data-say]').forEach(btn =>
  btn.addEventListener('click', () => command(btn.dataset.say)));
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
let listening = false;
function listen(retries = 1) {
  if (!SR) return say('Este Chrome não reconhece voz aqui. Usa os botões por enquanto.');
  if (listening) return;
  listening = true;
  const rec = new SR();
  rec.lang = 'pt-BR'; rec.interimResults = true; rec.maxAlternatives = 3; rec.continuous = false;
  setMood('listening', 0);
  bubble.textContent = 'Estou ouvindo… fala aí.';
  let finalText = '';
  rec.onresult = e => {
    let interim = '';
    for (const result of e.results) {
      if (result.isFinal) finalText += result[0].transcript;
      else interim += result[0].transcript;
    }
    if (interim) bubble.textContent = '“' + interim + '…”';
  };
  rec.onerror = e => {
    listening = false;
    if ((e.error === 'no-speech' || e.error === 'aborted') && retries > 0) return listen(retries - 1);
    setMood('');
    say(e.error === 'not-allowed'
      ? 'O Chrome bloqueou o microfone. Permite o microfone para este endereço e tenta de novo.'
      : 'Não consegui ouvir. Tenta de novo, pertinho do microfone.');
  };
  rec.onend = () => {
    listening = false;
    if (finalText.trim()) { setMood(''); command(finalText.trim()); }
    else if (face.className === 'listening') setMood('');
  };
  try { rec.start(); } catch (e) { listening = false; setMood(''); }
}
document.getElementById('mic').addEventListener('click', () => listen());
if ('wakeLock' in navigator) {
  const lock = () => navigator.wakeLock.request('screen').catch(() => {});
  lock(); document.addEventListener('visibilitychange', () => { if (!document.hidden) lock(); });
}
</script>
</body>
</html>
"""
