"""Direção: a cena é uma lista de planos com fala. A duração sai da fala; quando houver voz gravada, sai do arquivo de voz.
Uso na cena:  DURACAO, FALAS, quadro = dirige(PLANOS, lambda: ELENCO, sempre)   e   def monta(): ...
Plano: P(cam, falas=[(quem, texto)], dur=, a={ator: dict(x, y, ang, emo, mao, ...)}, f=funcao(u, d, t), antes=, depois=)
  cam: (pos, alvo, lente) parada, ou (pos0, alvo0, lente0, pos1, alvo1, lente1) que anda. tremor= em f via TREMOR.
  a: emo e mao são um nome ou [(segundo do plano, nome)]; para=(x, y) faz andar. Ator fora do plano some.
  f(u, d, t): u de 0 a 1 no plano, d em segundos desde o começo do plano."""
import os, subprocess
from kit import *
import kit

VOZES = os.environ.get("VOZES", "")  # pasta com CENA_NN.wav (NN = ordem da fala na cena)
def P(cam, falas=(), dur=None, a=None, f=None, antes=.25, depois=.35, som=()): return dict(cam=cam, falas=list(falas), dur=dur, a=a or {}, f=f, antes=antes, depois=depois, som=som)
def tempo(texto): return max(.7, len(texto) / 14.5 + .25)  # ritmo de fala calmo, em português
TREMOR = [0.]

def dirige(planos, elenco, sempre=None, nome=""):
    t, falas, n = 0., [], 0
    for p in planos:
        p["ini"] = t; q = t + p["antes"]
        for quem, texto in p["falas"]:
            arq = os.path.join(VOZES, f"{nome}_{n:02d}.wav"); d = tempo(texto)
            if VOZES and os.path.exists(arq): d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq], capture_output=True, text=True, check=True).stdout)
            falas.append(dict(quem=quem, ini=round(q, 3), fim=round(q + d, 3), texto=texto, n=n)); q += d + .18; n += 1
        t = max(t + (p["dur"] or 0), q + p["depois"] - .18 if p["falas"] else t + (p["dur"] or 1.5)); p["fim"] = t
    linha = lambda v, ini: [(ini - 9 if i == 0 else ini + s, e) for i, (s, e) in enumerate([(0, v)] if isinstance(v, str) else v)]
    def quadro(t):
        p = next((p for p in planos if t < p["fim"]), planos[-1]); d = t - p["ini"]; u = lim(d / (p["fim"] - p["ini"])); TREMOR[0] = 0.; E = elenco(); cam = p["cam"](u, d) if callable(p["cam"]) else p["cam"]
        if p["f"] and getattr(p["f"], "antes", False): p["f"](u, d, t)
        if len(cam) == 6: k = u * u * (3 - 2 * u); mis = lambda a, b: V(*a) + (V(*b) - V(*a)) * k; cam = (mis(cam[0], cam[3]), mis(cam[1], cam[4]), cam[2] + (cam[5] - cam[2]) * k)
        for nm, at in E.items():
            if nm not in p["a"]: at.visivel(False); continue
            k = dict(p["a"][nm]); at.visivel(True); x, y, z = k.pop("x", 0.), k.pop("y", 0.), k.pop("z", 0.); para = k.pop("para", None)
            if callable(z): z = z(d)
            if para:
                dist = math.hypot(para[0] - x, para[1] - y); vel = k.pop("vel", 1.5); s = min(1., d * vel / max(dist, .01)); k.setdefault("ang", math.atan2(para[0] - x, -(para[1] - y))); x += (para[0] - x) * s; y += (para[1] - y) * s
                if s < 1: k.update(anda=1., passo=t * 9 * min(1.4, vel / 1.5))
            for q in ("ang", "incl", "agacha"):
                if callable(k.get(q)): k[q] = k[q](d)
            k["emo"] = linha(k.get("emo", "neutro"), p["ini"]); k["mao"] = linha(k.get("mao", "solto"), p["ini"]); at.pose(t, x, y, z, **k)
        camera(*cam[:3], t=t)  # efeito precisa da câmera pronta
        if p["f"]: p["f"](u, d, t)
        if sempre: sempre(t, p)
        if TREMOR[0]: camera(*cam[:3], tremor=TREMOR[0], t=t)
    return round(t, 3), falas, quadro

class Grupo:
    """Tudo o que a função criar vira um bloco que anda e some junto (casa que se arrasta, telhado que voa, cenário trocado)."""
    def __init__(s, cria): n = len(kit._pecas); s.volta = cria(); s.ps = kit._pecas[n:]; s.id = f"g{n}"
    def move(s, x=0., y=0., z=0.):
        for p in s.ps:
            for o in (p.o, p.casca):
                if o: o.location = (x, y, z)
        kit.ESTADO[s.id] = (round(x, 4), round(y, 4), round(z, 4)); return s
    def mostra(s, sim):
        for p in s.ps: p.mostra(sim)
def aos(t, qps=12): return int(t * qps) / qps  # efeito desenhado a 12 por segundo: cara de desenho e menos render
