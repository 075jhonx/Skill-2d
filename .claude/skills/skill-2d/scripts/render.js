#!/usr/bin/env node
// node render.js PASTA saida.mp4 [--longo] [--audio mix.wav] [--voz voz.wav] [--fps 30] [--de 0] [--ate 5] [--foto 2.5]
// --voz: só a fala, para mexer a boca (padrão: o --audio). --foto: salva um PNG daquele segundo em vez do vídeo.
const { chromium } = require("playwright");
const { spawn, execFileSync } = require("child_process");
const path = require("path");
const { parseArgs } = require("util");

const { values: o, positionals: [pasta, saida] } = parseArgs({ allowPositionals: true, options: {
  longo: { type: "boolean" }, audio: { type: "string" }, voz: { type: "string" },
  fps: { type: "string", default: "30" }, de: { type: "string", default: "0" }, ate: { type: "string" }, foto: { type: "string" },
} });
if (!pasta || !saida) { console.error("uso: render.js PASTA saida.mp4 [opções]"); process.exit(1); }
const fps = +o.fps, [w, h] = o.longo ? [1920, 1080] : [1080, 1920];

function volumes(arq) { // RMS por quadro, normalizado no pico
  const b = execFileSync("ffmpeg", ["-v", "error", "-i", arq, "-ac", "1", "-ar", "24000", "-f", "s16le", "-"], { maxBuffer: 2 ** 30 });
  const n = Math.round(24000 / fps), v = [];
  for (let i = 0; i + 1 < b.length; i += n * 2) {
    let s = 0, k = 0;
    for (let j = i; j < Math.min(i + n * 2, b.length - 1); j += 2, k++) s += b.readInt16LE(j) ** 2;
    v.push(Math.sqrt(s / k));
  }
  const pico = Math.max(...v, 1);
  return v.map(x => Math.min(1, x / pico * 1.4));
}

(async () => {
  const nav = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  try {
    const pg = await nav.newPage({ viewport: { width: w, height: h } });
    const erros = [];
    pg.on("pageerror", e => erros.push(e.message));
    pg.on("console", m => m.type() === "error" && erros.push(m.text()));
    await pg.goto("file://" + path.resolve(pasta, "index.html"));
    const confere = () => { if (erros.length) throw new Error("erro na cena: " + erros[0]); };
    confere();
    const vol = o.voz || o.audio ? volumes(o.voz || o.audio) : null;
    const duracao = await pg.evaluate(([w, h, v, f]) => { VOLUME = v; FPS = f; iniciar(w, h); return CENA.duracao; }, [w, h, vol, fps]);
    const pega = async (t, tipo) => {
      const url = await pg.evaluate(([t, tipo]) => { quadro(t); return tela.toDataURL(tipo, 0.95); }, [t, tipo]);
      confere();
      return Buffer.from(url.split(",")[1], "base64");
    };
    if (o.foto !== undefined) return require("fs").writeFileSync(saida, await pega(+o.foto, "image/png"));

    const de = +o.de, ate = Math.min(+(o.ate ?? duracao), duracao), total = Math.round((ate - de) * fps);
    if (!(total > 0)) throw new Error("trecho vazio: confira --de, --ate e CENA.duracao");
    const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", fps, "-i", "-",
      ...(o.audio ? ["-ss", de, "-i", o.audio, "-map", "0:v", "-map", "1:a", "-af", "apad", "-c:a", "aac", "-b:a", "192k"] : []),
      "-t", total / fps, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-movflags", "+faststart", saida].map(String),
      { stdio: ["pipe", "inherit", "inherit"] });
    const fim = new Promise((ok, ruim) => { ff.on("error", ruim); ff.on("close", x => x ? ruim(new Error("ffmpeg saiu com " + x)) : ok()); });
    fim.catch(() => {}); ff.stdin.on("error", () => {}); // o erro sai no await fim
    for (let i = 0; i < total && ff.exitCode === null; i++) {
      if (!ff.stdin.write(await pega(de + i / fps, "image/jpeg"))) await Promise.race([new Promise(r => ff.stdin.once("drain", r)), fim]);
      if (i % (fps * 2) === 0) console.log(`${i}/${total}`);
    }
    ff.stdin.end(); await fim;
    const info = execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames", "-of", "csv=p=0", saida]).toString().trim();
    if (info !== `${w},${h},${total}`) throw new Error(`arquivo saiu ${info}, esperado ${w},${h},${total}`);
    console.log(`ok: ${saida} ${w}x${h}, ${total} quadros, ${total / fps}s`);
  } finally { await nav.close(); }
})().catch(e => { console.error(e.message); process.exit(1); });
