"""Cena 4: fingir é difícil. A casa que anda e o vale partido."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diretor import *
from elenco_odin import *
from sets_odin import *
from cenario import _poe
def monta():
    global E, luz, casinha, porta_, toco, metade, mach, racha, agua, terra, poeira, est
    novo("pintado", sol=(-.6, -.55, .62), cor_sol="#fff0d4"); luz = vila(); E = dict(eu=palito("eu"), viz=vizinho(), ylva=ylva())
    casinha = Grupo(lambda: (casa_nordica(0, 3.6, 0., w=2.6, d=2.6, cor_="#a06c40", telha="#8a4a3a", esc=1.35), _poe([caixa(0, 0, 0, 1.24, .12, 2.36, .03)], tinta("#4a3024", brilho=0), 0, 1.82)))
    porta_ = Obj([parte(junta([caixa(.52, 0, 0, 1.04, .09, 2.2, .02)]), "#b87840", .8), parte(junta([caixa(.52, -.05, z, 1.0, .03, .09, .01) for z in (.35, 1.75)] + [move(esfera(.055, n=8, m=10), T=(.92, -.09, 1.05))]), "#5a5a6a", .5)])
    toco = tora(); metade = [Obj([parte((np.array([(0, -.24, 0), (.12 * s, -.21, 0), (.24 * s, 0, 0), (.12 * s, .21, 0), (0, .24, 0), (0, -.24, .55), (.12 * s, -.21, .55), (.24 * s, 0, .55), (.12 * s, .21, .55), (0, .24, .55)], float), [q if s > 0 else q[::-1] for q in ([4, 3, 2, 1, 0], [5, 6, 7, 8, 9], [0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9])]), "#c08a50", .9, 0., liso=False)]) for s in (-1, 1)]; mach = machado()
    z = lambda y: .22 + .055 * abs(y); ys = np.linspace(.4, 60, 40); L = np.array([(math.sin(y * 1.3) * .10 * min(4, y * .2) - z(y) * .8, y) for y in ys]); D = np.array([(math.sin(y * 1.3 + .7) * .10 * min(4, y * .2) + z(y) * .8, y) for y in ys])
    fai = lambda A, B, h: (np.concatenate([np.c_[A, np.full(40, h)], np.c_[B, np.full(40, h)]]), [[i, i + 40, i + 41, i + 1][::-1] for i in range(39)])
    racha = Peca(fai(L - V(.12, 0), D + V(.12, 0), .015), chapado("#3a2430"), 0, sombra=False); agua = Peca(fai(L, D, .03), chapado("#3f9ad0"), 0, sombra=False); terra = [racha, agua]; est = Lascas((0, .8, .3), 1e9, 1.6, 90, 1.5, ("#c08a50", "#8a5a34", "#e0c090"), tam=.07, forca=4.); poeira = Lascas((0, 1.4, .1), 1e9, 1.3, 60, 1.6, ("#e8dcc4", "#cdbb9c"), tam=.10, forca=2.6)
def sempre(t, p):
    [f.anima(t) for f in luz]; k = p.get("tipo"); casinha.mostra(k == "casa"); porta_.mostra(k == "casa"); toco.mostra(False) if not p.get("inteira") else None
    if k != "lenha": mach.mostra(False); [m.mostra(False) for m in metade]
    for q in terra: q.mostra(p.get("vale", 0) == 1 or (p.get("vale") == 2 and t > p["ini"] + 1.05))
    est.ini = p["ini"] + 1.0 if p.get("vale") == 2 else 1e9; est.anima(t); poeira.ini = p["ini"] + .95 if p.get("porta") else 1e9; poeira.anima(t)
def porta(u, d, t): a = -1.9 * (1 - suave(d, .3, .95)); x = 2.0 * suave(d, .95, 1.30); casinha.move(x, 0, .10 * math.sin(min(1, max(0, (d - .95) / .35)) * math.pi)); porta_.mostra(True); porta_.mexe((-.52 + x, 1.72, .08), a); TREMOR[0] = .10 * (.95 < d < 1.35)
def parada(u, d, t): casinha.move(2.0, 0, 0); porta_.mostra(True); porta_.mexe((1.48, 1.72, .08), 0.)
def corta(u, d, t):
    m = E["eu"].mao_em; g = 2.6 * (1 - suave(d, .82, .98)); h = (m["d"] + m["e"]) / 2; mach.mostra(True); mach.mexe(h, 0, .55 - g * .55 if d < .98 else 1.25, 0., R=Rx(-.2 + 1.55 * suave(d, .82, .98)) @ Rz(-1.5708)); k = suave(d, 1.0, 1.4); toco.mostra(d < 1.0); toco.mexe((0, -.75, 0)) if d < 1 else None
    for s, q in zip((-1, 1), metade): q.mostra(d >= 1.0); q.mexe((s * .75 * k, -.75, .25 * math.sin(k * math.pi)), 0, 0, s * 1.4 * k)
    TREMOR[0] = .22 * math.exp(-(d - 1.0) * 5) * (d > 1.0)
EU = lambda **k: dict(x=0, y=.1, ang=0., **k)
PLANOS = [
    P(((-1.0, -7.2, 1.9), (.6, 2, 2.2), 28), [("narrador", "Fingir que é fraco dá trabalho.")], a=dict(eu=dict(x=.75, y=.9, ang=2.6, mao="aponta", emo="neutro")), f=porta, depois=1.0),
    P(((1.6, -2.7, 1.6), (.9, .8, 1.5), 42), dur=1.3, a=dict(eu=dict(x=.75, y=.9, ang=-.2, mao="solto", emo="medo")), f=parada),
    P(((.9, -6.4, 1.7), (0, 1.5, 1.45), 32), dur=2.6, a=dict(eu=dict(x=0, y=.05, ang=.0, mao=[(0, "sobe"), (.84, "carrega")], emo=[(0, "esforco"), (1.1, "choque")], incl=lambda d: -.1 + .35 * suave(d, .82, .98))), f=corta),
    P(((0, -5.5, 7.5), (0, 22, 0), 26, (0, -6.5, 10.5), (0, 24, 0), 26), dur=2.2, a=dict(eu=dict(x=0, y=.05, ang=3.1, mao="carrega"))),
    P(((-2.2, -4.0, 1.7), (-1.0, .4, 1.5), 38), [("viz", "Esse rio sempre foi aí?")], a=dict(viz=dict(x=-1.6, y=.5, ang=.5, mao="cintura", emo="tedio"), eu=dict(x=1.2, y=.4, ang=-.4, mao="solto", emo="medo"))),
    P(((.6, -3.0, 1.6), (1.15, .4, 1.52), 48), [("eu", "Sempre.")], a=dict(eu=dict(x=1.2, y=.4, ang=-.35, mao="solto", emo=[(0, "medo"), (.5, "deboche")]), viz=dict(x=-1.6, y=.5, ang=.9)), depois=1.1)]
PLANOS[0].update(tipo="casa", porta=1); PLANOS[1].update(tipo="casa"); PLANOS[2].update(tipo="lenha", vale=2, inteira=1); [p.update(vale=1) for p in PLANOS[3:]]
DURACAO, FALAS, quadro = dirige(PLANOS, lambda: E, sempre, "c05")
