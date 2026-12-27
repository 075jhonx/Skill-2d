// Mundo e personagens 2D. Tudo é função do tempo t: o mesmo t dá sempre o mesmo quadro.
let W, H, c;
const tela = document.getElementById("tela");

function iniciar(largura, altura) {
  W = tela.width = largura;
  H = tela.height = altura;
  c = tela.getContext("2d");
  iniciar3d();
}

const limita = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const suave = (t, a, b) => { const x = limita((t - a) / (b - a)); return x * x * (3 - 2 * x); };
const estala = (t, a, d = 0.35) => { // entra passando do ponto e volta
  const x = limita((t - a) / d) - 1;
  return 1 + 2.7 * x * x * x + 1.7 * x * x;
};
const sorte = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// Volume da voz (0 a 1) no instante t. O render.js preenche VOLUME; sem áudio, a boca bate sozinha.
let VOLUME = null, FPS = 30;
const volume = t => VOLUME ? (VOLUME[Math.round(t * FPS)] || 0) : 0.5 + 0.5 * Math.sin(t * 26) * Math.sin(t * 9);

const falaEm = t => CENA.falas.find(f => t >= f.ini && t < f.fim);
const boca = (quem, t) => falaEm(t)?.quem === quem ? volume(t) : 0;

// sob: altura da sobrancelha; ang: inclinação (+ = brava); olho: abertura; pupila: tamanho; curva: canto da boca
const EMOCOES = {
  neutro:   { sob: 0,   ang: 0,    olho: 1,    pupila: 1,   curva: 0.1 },
  raiva:    { sob: -14, ang: 0.5,  olho: 0.75, pupila: 0.7, curva: -0.8, cor: "#e5392d", treme: 5, veia: true },
  alegria:  { sob: 12,  ang: -0.1, olho: 1,    pupila: 1.2, curva: 1 },
  tristeza: { sob: 6,   ang: -0.5, olho: 0.7,  pupila: 1.1, curva: -0.7, lagrima: true },
  medo:     { sob: 20,  ang: -0.4, olho: 1.25, pupila: 0.4, curva: -0.5, cor: "#9fc4e8", treme: 3, suor: true },
  choque:   { sob: 34,  ang: 0,    olho: 1.45, pupila: 0.3, curva: 0, abre: 0.9 },
  deboche:  { sob: 4,   ang: 0.15, olho: 0.5,  pupila: 1,   curva: 0.7, torta: true },
};

function contorno(preenche, espessura = 9) {
  c.fillStyle = preenche; c.fill();
  c.lineWidth = espessura; c.strokeStyle = "#17131c"; c.lineJoin = c.lineCap = "round"; c.stroke();
}
function linha(x1, y1, x2, y2, larg, cor) {
  c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2);
  c.lineCap = "round"; c.lineWidth = larg; c.strokeStyle = cor; c.stroke();
}
function membro(x1, y1, x2, y2, larg, cor) {
  linha(x1, y1, x2, y2, larg + 18, "#17131c");
  linha(x1, y1, x2, y2, larg, cor);
}

// Boneco padrão: x,y = chão entre os pés. O traço definitivo vem da ficha de estilo.
function personagem(t, { quem, x, y, escala = 1, vira = 1, emocao = "neutro", desde = 0,
                         pele = "#f2b98c", roupa = "#3f7de0", calca = "#2b2f45", cabelo = "#2a1a14", bracos = 0 }) {
  const e = EMOCOES[emocao], abre = Math.max(boca(quem, t), e.abre || 0);
  const pulo = 1 + 0.1 * (1 - estala(t, desde)) * (t >= desde ? 1 : 0); // estica quando a emoção troca
  const resp = Math.sin(t * 3 + x) * 4;
  c.save();
  c.translate(x + Math.sin(t * 70) * (e.treme || 0), y);
  c.scale(escala * vira / pulo, escala * pulo);

  membro(-38, -130, -44, -8, 40, calca); membro(38, -130, 44, -8, 40, calca);
  linha(-66, -4, -36, -4, 26, "#17131c"); linha(36, -4, 66, -4, 26, "#17131c");
  const mao = bracos * 260 + Math.sin(t * 9) * 14 * (abre > 0.2 ? 1 : 0.2);
  membro(-78, -300 + resp, -138, -170 - mao, 30, pele);
  c.beginPath(); c.roundRect(-88, -340 + resp, 176, 224 - resp, 50); contorno(roupa);
  membro(78, -300 + resp, 138, -170 - mao, 30, pele);

  c.translate(0, -455 + resp - abre * 10);
  c.rotate(Math.sin(t * 5) * 0.03 * (1 + abre * 2));
  c.beginPath(); c.ellipse(0, 0, 138, 142, 0, 0, 7); contorno(pele);
  if (e.cor) { // o rosto cora ou empalidece de cima para baixo
    const g = c.createLinearGradient(0, -140, 0, 140), a = suave(t, desde, desde + 0.5);
    g.addColorStop(0, e.cor); g.addColorStop(1, e.cor + "00");
    c.save(); c.globalAlpha = 0.75 * a; c.fillStyle = g; c.fill(); c.restore();
  }
  c.beginPath(); c.moveTo(-140, -20);
  for (const [px, py] of [[-150, -120], [-90, -110], [-70, -185], [-10, -130], [40, -190], [70, -118], [140, -130], [140, -20]]) c.lineTo(px, py);
  c.quadraticCurveTo(90, -92, 0, -88); c.quadraticCurveTo(-90, -92, -140, -20); contorno(cabelo);

  const pisca = (t * 0.37 + sorte(x)) % 1 < 0.04 ? 0.08 : 1;
  for (const l of [-1, 1]) {
    const ox = l * 50 + 8, oh = 40 * e.olho * pisca;
    c.beginPath(); c.ellipse(ox, -14, 36, oh, 0, 0, 7); contorno("#fff", 7);
    c.save(); c.clip();
    c.beginPath(); c.arc(ox + 8, -12, 15 * e.pupila, 0, 7); c.fillStyle = "#17131c"; c.fill(); c.restore();
    c.save(); c.translate(ox, -66 - e.sob - (e.torta && l > 0 ? 26 : 0)); c.rotate(l * -e.ang);
    linha(-34, 0, 34, 0, 15, cabelo); c.restore();
  }
  const by = 66, lb = 44 + abre * 10;
  c.beginPath();
  if (abre > 0.12) {
    const k = e.curva * 16;
    c.moveTo(-lb, by - k); c.quadraticCurveTo(0, by - 6, lb, by - k);
    c.quadraticCurveTo(lb, by + 70 * abre, 0, by + 74 * abre); c.quadraticCurveTo(-lb, by + 70 * abre, -lb, by - k);
    contorno("#5d1220", 8);
    c.save(); c.clip(); c.fillStyle = "#fff"; c.fillRect(-60, by - 24, 120, 34);
    c.beginPath(); c.ellipse(0, by + 78 * abre, 36, 26 * abre, 0, 0, 7); c.fillStyle = "#e8566a"; c.fill(); c.restore();
  } else {
    c.moveTo(-lb, by - (e.torta ? 0 : e.curva * 14)); c.quadraticCurveTo(0, by + e.curva * 26, lb, by - e.curva * 14);
    c.lineWidth = 9; c.strokeStyle = "#17131c"; c.stroke();
  }
  const pinga = (t * 1.3) % 1;
  if (e.lagrima || e.suor) {
    c.beginPath(); c.ellipse(e.suor ? -112 : -48, (e.suor ? -60 : 34) + pinga * 80, 11, 17, 0, 0, 7);
    c.globalAlpha = 1 - pinga; contorno("#7fd0ff", 5); c.globalAlpha = 1;
  }
  if (e.veia) {
    c.save(); c.translate(92, -78); c.scale(1 + 0.15 * Math.sin(t * 14), 1 + 0.15 * Math.sin(t * 14));
    for (let i = 0; i < 4; i++) { c.rotate(Math.PI / 2); c.beginPath(); c.moveTo(7, 26); c.quadraticCurveTo(7, 7, 26, 7); c.lineWidth = 8; c.strokeStyle = "#a80f16"; c.stroke(); }
    c.restore();
  }
  c.restore();
}

// Câmera: aproxima em (x,y) e treme. Desenhe o mundo dentro de fn.
function camera(t, { x = W / 2, y = H / 2, zoom = 1, tremor = 0 }, fn) {
  c.save();
  c.translate(W / 2 + tremor * Math.sin(t * 91), H / 2 + tremor * Math.cos(t * 77));
  c.scale(zoom, zoom); c.translate(-x, -y);
  fn(); c.restore();
}

// Clarão do efeito 3D pintando o mundo 2D: é o que cola os dois.
function clarao(x, y, raio, cor, forca) {
  if (forca <= 0) return;
  const g = c.createRadialGradient(x, y, 0, x, y, raio);
  g.addColorStop(0, cor); g.addColorStop(1, "#000");
  c.save(); c.globalCompositeOperation = "screen"; c.globalAlpha = limita(forca);
  c.fillStyle = g; c.fillRect(-W, -H, W * 3, H * 3); c.restore();
}

// Legenda: até 3 palavras por vez, a atual em amarelo.
// shortcut: sem f.palavras divide o tempo pelo tamanho da palavra; com voz real passe [{p, ini}] da transcrição.
function legenda(t, y = H * (H > W ? 0.77 : 0.9)) {
  const f = falaEm(t);
  if (!f) return;
  let ps = f.palavras;
  if (!ps) {
    const s = f.texto.split(/\s+/), total = s.reduce((a, p) => a + p.length + 1, 0);
    let ini = f.ini;
    ps = s.map(p => { const r = { p, ini }; ini += (f.fim - f.ini) * (p.length + 1) / total; return r; });
  }
  const i = Math.max(0, ps.findLastIndex(p => p.ini <= t)), g = i - i % 3, grupo = ps.slice(g, g + 3);
  const texto = grupo.map(p => p.p.toUpperCase());
  let tam = 96;
  const fonte = () => { c.font = `900 ${tam}px "Arial Black", "Liberation Sans", sans-serif`; };
  fonte();
  const larg = c.measureText(texto.join(" ")).width;
  if (larg > W * 0.86) { tam *= W * 0.86 / larg; fonte(); }
  let x = W / 2 - c.measureText(texto.join(" ")).width / 2;
  c.save(); c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = tam * 0.24;
  texto.forEach((p, k) => {
    c.strokeStyle = "#000"; c.strokeText(p, x, y);
    c.fillStyle = g + k === i ? "#ffd91a" : "#fff"; c.fillText(p, x, y);
    x += c.measureText(p + " ").width;
  });
  c.restore();
}
