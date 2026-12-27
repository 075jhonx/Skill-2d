"""Cena 2, segunda parte: o cesto na neve."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diretor import *
from elenco_odin import *
from sets_odin import *
from cenario import _poe
def monta():
    global neve, ces, pedra, bri, poste_
    novo("pintado", sol=(-.4, .35, .85), cor_sol="#cfe0ff"); campo_neve(); neve = Neve((9, 9, 6), 200); ces = cesto(); ces.mexe((0, 0, .02), .25); pedra = Obj([parte(esfera(.055, (1, .7, 1.2), 7, 9), "#9aa0aa", .7, .3, liso=False), parte(junta([tubo([(0, 0, .05), (l * .07, -.03, .12), (l * .15, .05, .17)], .008, 5, 1) for l in (-1, 1)]), "#4a3226", .4)]); pedra.mexe((.03, -.30, .20)); bri = Estrela((.03, -.38, .20), 0., 999., .16, "#ffd070")
    _poe([move(esfera(1, (1.4, .8, .22), 8, 18), T=(x, y, 0)) for x, y in ((-.9, .5), (1.1, .3), (.2, 1.2))], tinta("#f2f7ff", brilho=0), peso=0); poste_ = Fogo((-2.6, 2.6, 2.25), .5, n=1); _poe([tubo([(0, 0, 0), (0, 0, 2.05)], .07, 8, 1), torno([(.05, 2.0), (.22, 2.28), (.25, 2.28), (.10, 1.95)], 10)], tinta("#4a3a34", brilho=0), -2.6, 2.6)
def sempre(t, p): neve.anima(aos(t)); poste_.anima(t); k = .55 + .45 * math.sin(aos(t) * 2.2); bri.r = .10 + .07 * k; bri.ini = t - 1.; bri.dura = 2.; bri.anima(t)
PLANOS = [P(((-2.2, -8.5, 2.6), (0, 3, 2.0), 28, (-1.2, -6.5, 2.0), (0, 2, 1.5), 30), dur=3.0), P(((.5, -2.3, 1.05), (0, 0, .30), 46), [("narrador", "Ninguém te explicou nada. Só ficou a pedra.")]), P(((.15, -1.5, .62), (0, 0, .30), 50, (.6, -7.5, 3.2), (0, 2, 1.0), 34), [("narrador", "E a certeza de que seu pai não te quis.")], antes=.5, depois=1.4)]
DURACAO, FALAS, quadro = dirige(PLANOS, dict, sempre, "c04")
