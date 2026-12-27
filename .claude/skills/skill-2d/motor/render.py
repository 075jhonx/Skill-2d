#!/usr/bin/env python3
"""python render.py CENA.py SAIDA.mp4 [--longo] [--audio mix.wav] [--voz voz.wav] [--de 0] [--ate 5] [--foto 2.5] [--rapido]
--voz: só a fala, para mexer a boca (padrão: o --audio). --foto: um PNG daquele segundo. --rapido: metade do tamanho, para conferir."""
import argparse, importlib.util, os, subprocess, sys, tempfile
import numpy as np

def volumes(arq, fps):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", "24000", "-f", "s16le", "-"], check=True, capture_output=True).stdout
    a = np.frombuffer(b, np.int16).astype(float); n = 24000 // fps
    v = np.sqrt((np.pad(a, (0, -len(a) % n)).reshape(-1, n) ** 2).mean(1)); return np.clip(v / max(v.max(), 1) * 1.4, 0, 1).tolist()

def carrega(a):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kit
    kit.VERTICAL = not a.longo; kit.FPS = a.fps
    voz = a.voz or a.audio
    if voz: kit.VOZ = volumes(voz, a.fps)
    sp = importlib.util.spec_from_file_location("cena", a.cena); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    kit.FALAS = getattr(m, "FALAS", []); m.monta(); return kit, m

def desenha(a, quadros, nome):
    """Desenha a lista de quadros [(número, t)] neste processo."""
    import bpy
    kit, m = carrega(a); r = bpy.context.scene.render
    r.threads_mode = "FIXED"; r.threads = a.fios
    r.image_settings.file_format = "PNG"; r.image_settings.compression = 15
    if a.gpu:  # placa NVIDIA; cada processo já enxerga só a dele
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "CUDA"; p.get_devices()
        for d in p.devices: d.use = d.type == "CUDA"
        assert any(d.use for d in p.devices), "nenhuma GPU CUDA encontrada"; bpy.context.scene.cycles.device = "GPU"
    if a.rapido: r.resolution_percentage = 50; bpy.context.scene.cycles.samples = 4
    for i, t in quadros:
        m.quadro(t); u = f"{os.path.dirname(nome(i))}/u_{kit.fecha_quadro()}.png"
        if not os.path.exists(u): r.filepath = u; bpy.ops.render.render(write_still=True)
        os.link(u, nome(i))  # quadro igual a outro não é renderizado de novo

def legenda(m, a, arq, w, h):
    """ASS com 3 palavras por vez e a atual em amarelo.
    shortcut: sem 'palavras' o tempo é dividido pelo tamanho da palavra; com voz real passe palavras=[(texto, inicio)]."""
    T = lambda s: f"{int(s // 3600)}:{int(s // 60 % 60):02d}:{s % 60:05.2f}"
    tam, my = (92, int(h * .20)) if h > w else (64, int(h * .07)); L = []
    for f in getattr(m, "FALAS", []):
        ps = f.get("palavras")
        if not ps:
            s = f["texto"].split(); tot = sum(len(p) + 1 for p in s); ps, q = [], f["ini"]
            for p in s: ps.append((p, q)); q += (f["fim"] - f["ini"]) * (len(p) + 1) / tot
        for i, (p, ini) in enumerate(ps):
            fim = ps[i + 1][1] if i + 1 < len(ps) else f["fim"]; g = i - i % 3
            if fim <= a.de: continue
            tx = " ".join(("{\\c&H1AD9FF&}" if j == i else "{\\c&HFFFFFF&}") + ps[j][0].upper().replace("{", "(").replace("}", ")") for j in range(g, min(g + 3, len(ps))))
            L.append(f"Dialogue: 0,{T(max(0, ini - a.de))},{T(fim - a.de)},L,,0,0,0,,{tx}")
    open(arq, "w", encoding="utf-8").write(f"[Script Info]\nPlayResX: {w}\nPlayResY: {h}\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV\n"
        f"Style: L,Arial Black,{tam},&H00FFFFFF,&H00301228,-1,1,{tam // 11},0,2,60,60,{my}\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(L) + "\n")

def acabamento(m, de):
    """Brilho suave nas partes claras, vinheta e os momentos em preto e branco (DRAMA e IMPACTO)."""
    f = "format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/1',gblur=22[c];[a][c]blend=all_mode=screen:all_opacity=0.38"
    for i, q in getattr(m, "DRAMA", []):  # azul e preto; só o vermelho vivo continua
        en = f"enable='between(t,{i - de},{q - de})'"
        f += f",colorhold=color=0xff1a10:similarity=.22:blend=.08:{en},colorchannelmixer=rr=.86:gg=.95:bb=1:rb=0:{en},curves=all='0/0 .3/.16 .7/.74 1/1':{en},colorbalance=bs=.16:bm=.10:rs=-.05:{en}"
    for i, q in getattr(m, "IMPACTO", []):
        en = f"enable='between(t,{i - de},{q - de})'"; f += f",hue=s=0:{en},format=gbrp,curves=all='0/0 .45/.05 .8/.55 1/1':{en}"
    return f + ",hue=s=1.12,vignette=PI/11"

def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("cena"); p.add_argument("saida")
    for o in ("longo", "rapido", "gpu"): p.add_argument("--" + o, action="store_true")
    for o in ("audio", "voz", "_parte", "_pasta"): p.add_argument("--" + o)
    p.add_argument("--fps", type=int, default=30); p.add_argument("--de", type=float, default=0); p.add_argument("--ate", type=float); p.add_argument("--foto", type=float)
    p.add_argument("--fios", type=int, default=os.cpu_count()); a = p.parse_args()
    if a._parte:
        i, n, tot = map(int, a._parte.split("/")); return desenha(a, [(q, a.de + q / a.fps) for q in range(tot) if q // min(a.fps, -(-tot // n)) % n == i], lambda q: f"{a._pasta}/{q:06d}.png")
    w, h = (1920, 1080) if a.longo else (1080, 1920)
    if a.rapido: w, h = w // 2, h // 2
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(a.saida))) as d:
        sp = importlib.util.spec_from_file_location("cena", a.cena); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        if a.foto is not None:
            desenha(a, [(0, a.foto)], lambda q: f"{d}/f.png")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/f.png", "-filter_complex", acabamento(m, a.foto), "-frames:v", "1", a.saida], check=True); return
        ate = min(a.ate or m.DURACAO, m.DURACAO); tot = round((ate - a.de) * a.fps)
        if tot <= 0: sys.exit("trecho vazio: confira --de, --ate e DURACAO")
        placas = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True).stdout.count("GPU ") if a.gpu else 0; n = min(placas or os.cpu_count(), tot); base = [sys.executable, os.path.abspath(__file__), a.cena, a.saida, "--fps", str(a.fps), "--de", str(a.de), "--fios", "1", "--_pasta", d]
        base += ["--longo"] * a.longo + ["--rapido"] * a.rapido + ["--gpu"] * a.gpu + (["--audio", a.audio] if a.audio else []) + (["--voz", a.voz] if a.voz else [])
        ps = [subprocess.Popen(base + ["--_parte", f"{i}/{n}/{tot}"], stdout=subprocess.DEVNULL, env={**os.environ, **({"CUDA_VISIBLE_DEVICES": str(i)} if a.gpu else {})}) for i in range(n)]
        if any([q.wait() for q in ps]): sys.exit("erro na cena: veja a mensagem acima")
        legenda(m, a, f"{d}/l.ass", w, h)
        esc = f"{d}/l.ass".replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", f"{d}/%06d.png"] + (["-ss", str(a.de), "-i", a.audio] if a.audio else []) +
            ["-filter_complex", acabamento(m, a.de) + f",ass='{esc}',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]", "-map", "[v]"] + (["-map", "1:a", "-af", "apad", "-c:a", "aac", "-b:a", "192k"] if a.audio else []) +
            ["-t", str(tot / a.fps), "-c:v", "libx264", "-crf", "17", "-colorspace", "bt709", "-movflags", "+faststart", a.saida], check=True)
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames", "-of", "csv=p=0", a.saida], check=True, capture_output=True, text=True).stdout.strip()
    if info != f"{w},{h},{tot}": sys.exit(f"arquivo saiu {info}, esperado {w},{h},{tot}")
    print(f"ok: {a.saida} {w}x{h}, {tot} quadros, {tot / a.fps:.2f}s")
if __name__ == "__main__": main()
