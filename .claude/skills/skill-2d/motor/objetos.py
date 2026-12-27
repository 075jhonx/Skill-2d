"""Objetos de cena. Todos têm mexe(pos, ang=0, tomba=0, vira=0): pos do ponto de apoio, ang em volta de z, tomba em volta de x, vira em volta de y."""
from kit import *
import escultura as E3

class Obj:
    def __init__(s, partes): s.ps = [(Peca(m, mat, peso, **k), np.asarray(m[0], float)) for m, mat, peso, k in partes]
    def mexe(s, pos, ang=0., tomba=0., vira=0., E=1., R=None):
        R = (Rz(ang) @ Rx(tomba) @ Ry(vira)) if R is None else R
        for p, v in s.ps: p.muda((v * E) @ R.T + V(*pos))
        return s
    def mostra(s, sim):
        for p, _ in s.ps: p.mostra(sim)
_t = lambda c, p="lisa", **k: tinta(c, p, brilho=k.pop("b", 0), tons=True, **k); parte = lambda m, c, peso=1., b=0., p="lisa", **k: (m, c if not isinstance(c, str) else _t(c, p, b=b), peso, k)
METAL, OURO, MADEIRA, COURO = "#8d97a8", "#e8b23c", "#a06a3a", "#6a4028"

def balde(): return Obj([parte(torno([(0, 0), (.20, 0), (.25, .40), (.225, .40), (.19, .06), (0, .06)], 18), MADEIRA), parte(junta([torno([(r, z), (r + .012, z), (r + .016, z + .045), (r + .004, z + .045)], 18) for r, z in ((.206, .06), (.236, .29))]), METAL, .5), parte(tubo([(.235 * math.cos(a), 0, .38 + .30 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .012, 6, 1), METAL, .5), parte(torno([(0, .34), (.232, .34)], 18), chapado("#3f9ac8"), 0)])
def bigorna(): return Obj([parte(E3.funde([caixa(0, 0, 0, .78, .50, .16, .04), caixa(0, 0, .14, .40, .32, .28, .05), caixa(.02, 0, .40, .95, .42, .22, .05), move(tubo([(-.42, 0, .52), (-.70, 0, .54), (-.98, 0, .56)], [.14, .10, .02], 12, 2))], .022, 2), "#5a6274", 1., .5)])
def colher(torta=0.): return Obj([parte(junta([tubo([(0, 0, 0), (0, 0, .16), (.10 * torta, 0, .30), (.22 * torta, 0, .40)], [.016, .013, .012, .014], 8, 2), move(esfera(1, (.055, .022, .075), 8, 12), Ry(torta * .9), (.24 * torta, 0, .46))]), "#c2cad6", .7, .6)])
def machado(): return Obj([parte(tubo([(0, 0, -.35), (0, 0, .65)], .026, 8, 2), MADEIRA, .7), parte((np.array([(0, -.02, .42), (0, -.02, .66), (.34, -.004, .78), (.38, -.004, .54), (.34, -.004, .30), (0, .02, .42), (0, .02, .66), (.34, .004, .78), (.38, .004, .54), (.34, .004, .30)], float), [[4, 3, 2, 1, 0], [5, 6, 7, 8, 9], [0, 1, 6, 5], [1, 2, 7, 6], [2, 3, 8, 7], [3, 4, 9, 8], [4, 0, 5, 9]]), METAL, .8, .6, liso=False)])
def martelo_thor():  # cabeça alta em cunha, com nós entalhados: desenho dos amuletos nórdicos, não o do cinema
    cab = (np.array([(sx * w, sy * .15, z) for z, w in ((0, .40), (.20, .30), (.40, .10)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float), [[3, 2, 1, 0], [8, 9, 10, 11]] + [[i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j] for i in range(2) for j in range(4)])
    no = [tubo([(x + .055 * math.cos(a), -.155, z + .055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)], .011, 6, 1) for x, z in ((-.20, .09), (0, .11), (.20, .09), (0, .25))]
    return Obj([parte(move(cab, Rx(math.pi), (0, 0, .95)), "#7d8aa4", 1., .7, liso=False), parte(move(junta(no), Rx(math.pi) @ Rz(math.pi), (0, 0, .95)), OURO, .3, .5), parte(tubo([(0, 0, -.12), (0, 0, .60)], .038, 10, 2), COURO, .7), parte(torno([(.0, -.17), (.055, -.16), (.055, -.12), (0, -.11)], 10), OURO, .4, .5)])
def lanca(): return Obj([parte(tubo([(0, 0, -1.3), (0, 0, 1.25)], .026, 8, 2), "#c89a4a", .7, .4), parte((np.array([(0, 0, 1.95), (.11, 0, 1.42), (0, .035, 1.36), (-.11, 0, 1.42), (0, -.035, 1.36), (0, 0, 1.15)], float), [[0, 2, 1], [0, 3, 2], [0, 4, 3], [0, 1, 4], [5, 1, 2], [5, 2, 3], [5, 3, 4], [5, 4, 1]]), "#e6f2ff", .8, .7, liso=False), parte(junta([torno([(.028, z), (.05, z + .02), (.028, z + .05)], 10) for z in (1.10, .4, -.5)]), OURO, .3, .5), parte(junta([tubo([(.03 * math.cos(a), .03 * math.sin(a), z), (.03 * math.cos(a + 2), .03 * math.sin(a + 2), z + .3)], .006, 5, 1) for a, z in ((0, .5), (2, .7), (4, .2))]), chapado("#7fe0ff", 1.4), 0)])
def tampa(): return Obj([parte(torno([(0, 0), (.34, 0), (.36, .03), (.33, .05), (.18, .10), (0, .12)], 26), "#b9724a", 1., .6), parte(move(esfera(.05, n=8, m=10), T=(0, 0, .16)), COURO, .6)])
def alaude(): return Obj([parte(E3.funde([esfera(1, (.24, .11, .30), 14, 20), move(esfera(1, (.15, .09, .20), 12, 16), T=(0, 0, .24))], .02, 3), "#c8803c", 1., .4), parte(tubo([(0, -.03, .30), (0, -.03, .82)], [.038, .03], 8, 2), COURO, .7), parte(move(torno([(0, 0), (.075, 0), (.075, .01), (0, .01)], 14), Rx(math.pi / 2), (0, -.105, .02)), chapado("#3a2018"), 0), parte(junta([tubo([(x, -.115, -.16), (x * .7, -.066, .80)], .003, 4, 1) for x in (-.024, -.008, .008, .024)]), chapado("#f4ead0"), 0)])
def cesto(): return Obj([parte(torno([(0, 0), (.26, 0), (.36, .26), (.33, .27), (.24, .05), (0, .05)], 20), "#b58248"), parte(junta([torno([(.27 + .035 * i, .05 * i + .02), (.285 + .035 * i, .05 * i + .035), (.27 + .035 * i, .05 * i + .05)], 20) for i in range(1, 5)][:3]), "#8a5a2c", .4), parte(move(esfera(1, (.29, .24, .10), 10, 18), T=(0, 0, .22)), "#eadfc8"), parte(move(esfera(.125, n=12, m=16), T=(0, -.05, .33)), "#ffdcc4", .8), parte(junta([move(esfera(1, (.012, .008, .018), 6, 8), T=(l * .045, -.168, .345)) for l in (-1, 1)]), chapado("#2a1a1c"), 0), parte(move(esfera(1, (.05, .05, .03), 8, 10), T=(0, -.06, .455)), "#f0d58a", .5)])
def tora(): return Obj([parte(move(torno([(0, 0), (.24, 0), (.26, .04), (.25, .55), (0, .55)], 14), T=(0, 0, 0)), "#8a5a34", 1., 0., "lisa"), parte(torno([(0, .552), (.24, .552)], 14), "#e2b878", 0)])
def caneca(): return Obj([parte(torno([(0, 0), (.085, 0), (.095, .02), (.085, .20), (.07, .20), (.07, .03), (0, .03)], 14), MADEIRA, .7), parte(tubo([(.085, 0, .16), (.15, 0, .15), (.15, 0, .06), (.085, 0, .05)], .013, 6, 2), MADEIRA, .5), parte(torno([(0, .19), (.05, .215), (.078, .19)], 12), "#fff6e0", .4)])
def trono(): return Obj([parte(junta([caixa(0, 0, 0, 1.9, 1.4, .25), caixa(0, .02, .25, 1.35, 1.05, .55), caixa(0, .50, .60, 1.45, .22, 2.6, .08)] + [caixa(l * .72, -.05, .60, .20, 1.05, .55, .05) for l in (-1, 1)]), OURO, 1., .5), parte(junta([caixa(0, -.02, .80, 1.10, .95, .10, .04), caixa(0, .38, .95, 1.05, .06, 1.9, .03)]), "#8f2f44", .5), parte(junta([move(esfera(.17, n=10, m=14), T=(l * .72, .50, 3.25)) for l in (-1, 1)] + [tubo([(l * .62, .5, 3.1), (l * 1.1, .5, 3.5), (l * 1.0, .5, 4.1)], [.10, .07, .01], 10, 2) for l in (-1, 1)]), "#fff0c0", .8, .4)])

class Fogo:
    """Fogo de desenho em três camadas, sem suporte. anima(t, forca)."""
    def __init__(s, pos, tam=1., cores=("#ff7a1c", "#ffb52e", "#fff2a0"), n=3): s.p0, s.t, s.n = V(*pos), tam, n; s.f = [[Peca((np.zeros((14, 3)), [list(range(14))]), chapado(c, 1.2), 0, liso=False, sombra=False) for c in cores] for _ in range(n)]
    def anima(s, t, forca=1.):
        from kit import _cam
        t = int(t * 12) / 12  # fogo a 12 desenhos por segundo, como nas referências
        for j, fs in enumerate(s.f):
            dx = (j - (s.n - 1) / 2) * .38 * s.t; g = s.t * forca * (.75 + .5 * sorte(j + 3))
            for i, p in enumerate(fs):
                q = np.linspace(0, 1, 7); w = (.36 - .09 * i) * np.sin(math.pi * (.16 + .84 * q)) ** .8 * g; h = (1.15 - .28 * i) * g * (1 + .14 * math.sin(t * 9 + i + j * 2)); o = .12 * q ** 1.5 * np.sin(t * 7 + q * 4 + i + j * 2) * g
                P = s.p0 + dx * _cam["x"] + V(0, 0, 1) * (q * h)[:, None] - _cam["f"] * (.02 + .03 * i + .01 * j); p.muda(np.concatenate([P + (o - w)[:, None] * _cam["x"], (P + (o + w)[:, None] * _cam["x"])[::-1]]))
