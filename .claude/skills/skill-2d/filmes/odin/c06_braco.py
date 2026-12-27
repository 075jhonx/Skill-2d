"""Cena 4: a queda de braço na taverna."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diretor import *
from elenco_odin import *
from sets_odin import *
from cenario import _poe
def monta():
    global E, luz, conf
    novo("pintado", sol=(-.45, -.75, .55), cor_sol="#ffe2b4"); luz = taverna(); mesa(0, -.1, 1.5, 1.0, .82, "#b87840"); caixote(-1.05, .0, .75, .52); E = dict(eu=palito("eu"), men=menina(), bo=bo(), viz=vizinho(), va=vizinha()); conf = Lascas((0, .2, 1.4), 1e9, 2.2, 90, 1.3, ("#ffd84a", "#e8503a", "#4aa0d8", "#fff4d0"), tam=.05, forca=3.)
def sempre(t, p): [f.anima(t) for f in luz]; conf.ini = p["ini"] + .1 if p.get("viva") else 1e9; conf.anima(t)
G = dict(bo=dict(x=-1.9, y=1.7, ang=.4, emo="alegria", mao="alto"), viz=dict(x=.2, y=2.1, ang=0, emo="alegria", mao="alto"), va=dict(x=1.7, y=1.9, ang=-.3, emo="alegria", mao="alto"))
G0 = {k: {**v, "emo": "neutro", "mao": "cintura"} for k, v in G.items()}
PLANOS = [P(((0, -5.6, 1.6), (0, .3, 1.35), 36), dur=1.8, a=dict(men=dict(x=-1.05, y=.0, z=.52, ang=.95, mao="segura", emo="raiva"), eu=dict(x=1.05, y=.05, ang=-1.0, mao="segura", emo="esforco"), **G0)),
          P(((-.5, -2.6, 1.6), (-1.0, .1, 1.42), 46), dur=1.1, a=dict(men=dict(x=-1.05, y=.0, z=.52, ang=.5, mao="segura", emo="furia"))),
          P(((0, -5.2, 1.6), (0, .3, 1.45), 36), dur=2.4, a=dict(men=dict(x=-1.05, y=.0, z=lambda d: .52 + abs(math.sin(d * 7)) * .22, ang=.25, mao="alto", emo="alegria"), eu=dict(x=1.05, y=.05, z=lambda d: abs(math.sin(d * 7 + .8)) * .14, ang=-.25, mao="alto", emo="alegria"), **G))]
PLANOS[2]["viva"] = 1
DURACAO, FALAS, quadro = dirige(PLANOS, lambda: E, sempre, "c06")
