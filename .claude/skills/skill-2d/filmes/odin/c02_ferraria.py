"""Cena 1 (corte) e cena 3: o balde e a bigorna."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diretor import *
from elenco_odin import *
from sets_odin import *
from cenario import _poe

def monta():
    global E, fogo, luz, bald, big, brasa, calor
    novo("pintado", sol=(-.55, -.62, .56), cor_sol="#ffe8c8"); fogo, luz = ferraria(); E = dict(eu=palito("eu"), ylva=ylva(), ferreiro=ferreiro()); bald, big = balde(), bigorna(); brasa = Lascas((3., 3.4, 1.3), 0, 999, 36, cores=("#ffd060", "#ff8a30"), modo="ar", tam=.016, area=(3, 2, 3)); calor = Estrela((0, 0, 0), 0., 999., .13, "#ffa040")
def sempre(t, p):
    fogo.anima(t); brasa.anima(int(t * 12) / 12); luz.data.energy = 240 + 40 * math.sin(int(t * 12) * 1.7)
    if not p.get("balde"): bald.mostra(False)
    if not p.get("big"): big.mostra(False)
    if not p.get("calor"): calor.ini = 1e9
    calor.anima(t)
def carrega_balde(u, d, t): bald.mostra(True); m = E["eu"].mao_em; bald.mexe((m["d"] + m["e"]) / 2 + V(0, -.06, -.70 + .012 * math.sin(int(d * 15) * 2.1)), .2, .04 * math.sin(int(d * 15) * 1.7))
def bigorna_em(z=0., x=.0, y=-.1, tomba=0.):
    def f(u, d, t): big.mostra(True); big.mexe((x, y, z(d) if callable(z) else z), 0., 0., tomba)
    return f
def esquenta(z):
    g = bigorna_em(z)
    def f(u, d, t): g(u, d, t); calor.ini, calor.dura = t - .8, 1.6; q = E["eu"].pc["pedra"][0].centro; calor.pos = V(*q)
    return f
B = dict(eu=dict(x=0, y=0, ang=.15, mao="carrega", emo="esforco", incl=.12))
sobe = lambda d: .55 * suave(d, .9, 1.3)
par = lambda e1, e2, m="segura", g=.85, **k: dict(eu=dict(x=-1.05, y=.05, ang=g, mao=m, emo=e1, **k), ylva=dict(x=1.0, y=.05, ang=-g, mao=m, emo=e2, agacha=.0))
PLANOS = [
    P(((-.2, -5.2, 1.45), (.2, .6, 1.30), 32, (-.1, -4.7, 1.4), (.1, .6, 1.25), 32), dur=1.6, a=B, f=carrega_balde),
    P(((2.0, -3.6, 1.8), (1.5, .6, 1.72), 40), [("ferreiro", "Cuidado, Palito. Vai se machucar.")], a={**B, "ferreiro": dict(x=1.75, y=.9, ang=-.7, mao="cintura", emo="deboche")}, f=carrega_balde),
    P(((-.35, -3.0, 1.55), (.02, 0, 1.45), 46), [("eu", "Tá... muito... pesado.")], a=B, f=carrega_balde, depois=.7),
    # cena 3
    P(((-3.2, -5.4, 1.7), (.2, .8, 1.2), 30, (-2.6, -5.0, 1.6), (.2, .8, 1.2), 30), dur=2.4, a=dict(eu=dict(x=-1.05, y=.05, ang=1.25, mao="segura", emo="esforco", incl=.2)), f=bigorna_em()),
    P(((1.4, -3.9, 1.6), (1.6, .8, 1.45), 38), [("ylva", "O que você tá fazendo?")], a=dict(eu=dict(x=-1.05, y=.05, ang=1.25, mao="segura", emo="esforco", incl=.2), ylva=dict(x=3.6, y=.5, para=(1.7, .3), ang=-1.0, mao="solto", emo="deboche")), f=bigorna_em()),
    P(((-.3, -3.3, 1.55), (-.95, .1, 1.45), 48), [("eu", "Carregando.")], a=dict(eu=dict(x=-1.05, y=.05, ang=.7, mao="segura", emo="medo")), f=bigorna_em()),
    P(((.9, -3.2, 1.55), (1.25, .2, 1.50), 48), [("ylva", "Sozinho?")], a=dict(ylva=dict(x=1.3, y=.2, ang=-.6, mao="cintura", emo="tedio")), f=bigorna_em(), depois=.6),
    P(((0, -5.0, 1.25), (0, .3, 1.0), 34), dur=1.4, a=par("choque", [(0, "neutro"), (.5, "alegria")]), f=bigorna_em()),
    P(((.6, -3.1, 1.45), (.95, .1, 1.42), 48), [("ylva", "Pega do outro lado. No três.")], a=par("choque", "alegria"), f=bigorna_em(), depois=.5),
    P(((0, -5.2, 1.4), (0, .3, 1.15), 34), dur=2.4, a=par([(0, "neutro"), (1.2, "deboche")], [(0, "neutro"), (.9, "esforco")]), f=bigorna_em(sobe)),
    P(((-.4, -2.7, 1.62), (-1.0, .05, 1.55), 50, (-.45, -2.4, 1.62), (-1.0, .05, 1.57), 50), [("narrador", "Você já levantou uma montanha para achar um gato."), ("narrador", "Mas ninguém nunca tinha pegado do outro lado.")], a=par("neutro", "esforco"), f=bigorna_em(.55), depois=.6),
    P(((-.55, -2.1, 1.45), (-.92, .0, 1.32), 60), dur=2.0, a=par("neutro", "esforco"), f=esquenta(.55)),
    P(((.6, -3.1, 1.5), (.95, .1, 1.45), 48), [("ylva", "Viu? Levinho.")], a=par("neutro", "alegria"), f=bigorna_em(.55)),
    P(((-.4, -2.9, 1.6), (-1.0, .05, 1.52), 50), [("eu", "Levinho.")], a=par("alegria", "alegria"), f=bigorna_em(.55), depois=1.0),
]
for p in PLANOS[:3]: p["balde"] = True
for p in PLANOS[3:]: p["big"] = True
PLANOS[11]["calor"] = True
DURACAO, FALAS, quadro = dirige(PLANOS, lambda: E, sempre, "c02")
