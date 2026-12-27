"""Cena 2: a tapeçaria da profecia."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diretor import *
from elenco_odin import *
from sets_odin import *
from cenario import _poe
OU, OU2, CL = "#f0c050", "#c07a30", "#fff0c0"
def fig(partes, cor_): return Peca(junta([(np.stack([np.asarray(p, float)[:, 0], np.full(len(p), 1.80), np.asarray(p, float)[:, 1]], -1), [list(range(len(p)))]) for p in partes]), chapado(cor_), 0, liso=False)
circ = lambda x, z, r, n=20, k=1.: [(x + r * math.cos(a) * k, z + r * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n]
def deus(x, h, chifre=True, barba=True, l=1):
    c = [[(x - .42 * h, .1), (x + .42 * h, .1), (x + .20 * h, 1.35 * h), (x - .20 * h, 1.35 * h)], circ(x, 1.58 * h, .24 * h)]; d = [[(x - .18 * h, 1.52 * h), (x + .18 * h, 1.52 * h), (x, .98 * h)]] if barba else []
    if chifre: d += [[(x + s * .18 * h, 1.74 * h), (x + s * .46 * h, 2.02 * h), (x + s * .26 * h, 1.62 * h)] for s in (-1, 1)]
    c += [[(x + l * .2 * h, 1.22 * h), (x + l * .66 * h, 1.40 * h), (x + l * .70 * h, 1.30 * h), (x + l * .24 * h, 1.02 * h)]]; return Grupo(lambda: (fig(c, OU2), fig(d, CL) if d else None, fig([[(x - .42 * h, .1), (x + .42 * h, .1), (x + .37 * h, .24), (x - .37 * h, .24)], [(x - .30 * h, .78 * h), (x + .30 * h, .78 * h), (x + .28 * h, .86 * h), (x - .28 * h, .86 * h)]], OU)))
def monta():
    global deuses, bebe, berco, runas, porta, raios
    novo("ameixa"); tapecaria(); deuses = [deus(-4.2, 1.35), deus(-2.7, 1.55), deus(2.8, 1.5, l=-1), deus(4.3, 1.3, False, l=-1)]
    raios = Grupo(lambda: fig([[(0 + .2 * math.cos(a - .05), 1.5 + .2 * math.sin(a - .05)), (3.4 * math.cos(a - .05), 1.5 + 2.9 * math.sin(a - .05)), (3.4 * math.cos(a + .05), 1.5 + 2.9 * math.sin(a + .05)), (.2 * math.cos(a + .05), 1.5 + .2 * math.sin(a + .05))] for a in np.arange(20) * 2 * math.pi / 20], "#5a5a9a"))
    bebe = Grupo(lambda: (fig([circ(0, .95, .34), [(-.26, .12), (.26, .12), (.20, .66), (-.20, .66)], [(.12, .60), (.52, 1.42), (.62, 1.36), (.24, .48)]], CL), fig([circ(-.11, .97, .04), circ(.11, .97, .04), [(-.10, .82), (.10, .82), (0, .76)], [(-.10, 1.24), (.02, 1.46), (.10, 1.24)]], "#243066")))
    berco = Grupo(lambda: (fig([[(-.75, 0), (.75, 0), (.92, .62), (-.92, .62)], [(-1.0, -.12)] + [(x, -.26 + .14 * x * x) for x in np.linspace(-1, 1, 11)] + [(1.0, -.12)]], OU), fig([[(x - .05, .08), (x + .05, .08), (x + .06, .54), (x - .06, .54)] for x in np.linspace(-.6, .6, 6)], OU2)))
    runas = [Grupo(lambda x=x, k=k: fig([[(x - .05, 3.3), (x + .05, 3.3), (x + .05, 4.1), (x - .05, 4.1)]] + [[(x, z), (x + s * .26, z + .20), (x + s * .26, z + .32), (x, z + .12)] for z, s in k], "#7fe0ff")) for x, k in zip(np.linspace(-2.4, 2.4, 7), (((3.6, 1),), ((3.4, 1), (3.7, 1)), ((3.7, -1), (3.7, 1)), ((3.4, 1), (3.7, -1)), ((3.5, 1),), ((3.4, -1), (3.7, -1)), ((3.6, 1), (3.6, -1))))]
    porta = Grupo(lambda: (fig([[(s * .06, .1), (s * 1.5, .1), (s * 1.5, 2.5), (s * .9, 3.0), (s * .06, 3.2)] for s in (-1, 1)], OU), fig([[(s * (.2 + .32 * i), .3), (s * (.3 + .32 * i), .3), (s * (.3 + .32 * i), 2.4), (s * (.2 + .32 * i), 2.4)] for s in (-1, 1) for i in range(4)], OU2)))
def pose(b=True, r=0, p=False, recuo=0., alto=0., berc=True, dz=0., raio=False):
    [d.mostra(not p) for d in deuses]; [d.move(s * recuo) for d, s in zip(deuses, (-1, -.8, .8, 1))]; bebe.mostra(b); berco.mostra(berc); berco.move(.55 * alto, 0, 1.62 * alto + dz); bebe.move(0, 0, 0 if alto > .02 else .42); [q.mostra(i < r) for i, q in enumerate(runas)]; porta.mostra(p); raios.mostra(raio)
def f1(u, d, t): d = aos(d); pose(alto=suave(d, .9, 1.25), recuo=.75 * suave(d, 1.3, 1.6), raio=d > 1.1)
def f2(u, d, t): pose(b=True, alto=1, recuo=.75, r=int(d * 3.2), raio=True)
def f3(u, d, t): d = aos(d); pose(b=False, berc=False, p=True, r=7); porta.move(0, 0, -3.5 * suave(d, 2.9, 3.5) ** 2); TREMOR[0] = .05 * (3.4 < d < 3.8)
def f4(u, d, t): d = aos(d); pose(b=d < 1.0, berc=True, recuo=.75 + .4 * suave(d, 1.4, 1.8))
C = lambda x, z, l, x1=None, z1=None, l1=None: ((x, -9, z), (x, 2, z), l) if x1 is None else ((x, -9, z), (x, 2, z), l, (x1, -9, z1), (x1, 2, z1), l1)
PLANOS = [P(C(0, 2.1, 44), dur=2.6, f=f1), P(C(0, 2.2, 50, 0, 2.4, 54), [("narrador", "Quando você nasceu, as runas falaram:")], f=f2), P(C(0, 2.1, 50), [("narrador", "“O filho perdido vai derrubar as portas de Valhalla.”")], f=f3, depois=.6),
          P(C(-3, 2.0, 64, -2.6, 2.0, 66), [("narrador", "Os deuses ouviram “fim do mundo”.")], f=lambda u, d, t: pose(alto=1, recuo=.4, raio=False)), P(C(0, 1.9, 48, 0, 1.5, 70), [("narrador", "Na mesma noite, você sumiu do berço.")], f=f4, depois=.8)]
DURACAO, FALAS, quadro = dirige(PLANOS, dict, None, "c03")
