"""Cenários do filme de Odin. Cada função monta um lugar inteiro e devolve o que se mexe."""
from kit import *
from cenario import *
from cenario import _poe
from objetos import *
from efeitos import *
import escultura as E3

def montanhas(dist=120., n=11, c="#5f7698", neve="#f2f7ff", sem=0, larg=1.35, alt=.42):
    """Serra com neve no topo, em volta do horizonte da frente (y > 0)."""
    corpo, topo = [], []
    for i in range(n):
        a = -larg + 2 * larg * i / (n - 1) + .10 * (sorte(i + sem) - .5); R = dist * (.9 + .5 * sorte(i + sem + 9)); h = dist * alt * (.55 + .6 * sorte(i + sem + 4)); w = h * (1.15 + .4 * sorte(i + sem + 2)); m = 14
        q = np.arange(m) * 2 * math.pi / m; an = lambda k, z, j: np.stack([w * k * np.cos(q) * (1 + .22 * np.sin(q * 3 + j + i)), w * k * np.sin(q) * (1 + .22 * np.cos(q * 2 + j + i)), np.full(m, z) + h * .05 * np.sin(q * 5 + i * 2 + j)], -1)
        P = (R * math.sin(a), R * math.cos(a), -h * .04); v = np.concatenate([an(1, 0, 0), an(.62, h * .38, 1), an(.30, h * .70, 2), an(.02, h, 3)]); corpo.append(move((v, grade(4, m)), T=P))
        z = lambda k: h * (.56 + .10 * np.sin(q * 4 + i)); r0 = .44 + .03 * np.sin(q * 4 + i + 3); v = np.concatenate([np.stack([w * r0 * np.cos(q) * (1 + .22 * np.sin(q * 3 + 1.6 + i)), w * r0 * np.sin(q) * (1 + .22 * np.cos(q * 2 + 1.6 + i)), z(0)], -1), an(.33, h * .72, 2), an(.02, h * 1.02, 3)]); topo.append(move((v, grade(3, m)), T=P))
    _poe(corpo, tinta(c, "pincel", esc=dist * .06, brilho=0), peso=0, liso=False, sombra=False); _poe(topo, tinta(neve, brilho=0), peso=0, liso=False, sombra=False)
def pinheiro(x, y, alt=4., c="#2f6a4c", neve=False):
    _poe([torno([(.10, 0), (.10, alt * .25)], 8)], tinta("#5a3a28", brilho=0), x, y)
    ms = [torno([(0, z), (alt * r, z - alt * .02), (alt * r * .45, z + alt * .14), (0, z + alt * .30)], 11) for r, z in ((.24, alt * .18), (.19, alt * .38), (.13, alt * .58), (.08, alt * .74))]; _poe(ms, tinta(c, "pincel", esc=.5, brilho=0), x, y, liso=False)
    if neve: _poe([torno([(alt * r * .82, z + alt * .035), (alt * r * .42, z + alt * .155), (0, z + alt * .31)], 11) for r, z in ((.24, alt * .18), (.19, alt * .38), (.13, alt * .58), (.08, alt * .74))], tinta("#f4f8ff", brilho=0), x, y, peso=0, liso=False)
def casa_nordica(x, y, ang=0., w=3., d=4.4, cor_="#8a5a38", telha="#5c4a52", esc=1.6, neve=False):
    """Casa de tora com telhado íngreme e cabeças de dragão na cumeeira."""
    casa(x, y, ang, w=w, d=d, h=1.9, telha=telha, muro=cor_, viga="#4a3024", janela="#ffcf70", folha="#a8452e", chamine=False, sobe=w * .85, esc=esc)
    R = Rz(ang); h = (1.9 + w * .85 + .1) * esc
    for s in (-1, 1):
        y0 = s * (d / 2 + .34) * esc; P = [(0, y0 * .92, h - .05), (0, y0 * 1.05, h + .5), (0, y0 * 1.18, h + 1.0), (0, y0 * 1.30, h + .95)]; m = junta([tubo(P, [.16, .13, .11, .05], 8, 2), tubo([(0, y0 * 1.12, h + 1.02), (0, y0 * 1.02, h + 1.35)], [.05, .01], 6, 1)]); Peca(move(m, R, (x, y, 0)), tinta("#b07a3c", brilho=0), .5)
    if neve: _poe([move(caixa(0, 0, 0, w * 1.05 * esc * .5, (d + .5) * esc, .16, .06), Ry(l * math.atan2(w * .85, w / 2)), (l * w * .26 * esc, 0, (1.9 + w * .46) * esc)) for l in (-1, 1)], tinta("#f4f8ff", brilho=0), x, y, 0, ang)
def cerca(x0, y0, x1, y1, n=8):
    ms = []; q = np.linspace(0, 1, n)
    for k in q: x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k; ms.append(tubo([(x, y, 0), (x + .03 * math.sin(k * 40), y, .95 + .1 * sorte(k * 99))], .055, 7, 2))
    ms += [tubo([(x0, y0, z), ((x0 + x1) / 2, (y0 + y1) / 2, z + .04), (x1, y1, z - .02)], .035, 6, 2) for z in (.38, .74)]; _poe(ms, tinta("#7a5236", brilho=0))

def vila(noite=False, neve=False):
    """Praça da vila nórdica entre a serra e o fiorde. Câmera em y < 0."""
    if noite: ceu("#101a44", "#3a4a8a", "#5a6aa8", "#2a3468", .35); nevoa("#4a5a9a", 25, 160, .7)
    else: ceu("#2f86dc", "#ffe9c8", "#ffffff", "#c2cdea", .45); nevoa("#cfe0f0", 30, 190, .65)
    chao("#b8a488" if not neve else "#e6eef8", "tijolo" if not neve else "pincel", esc=2.4, tam=60); _poe([move(esfera(1, (70, 30, .3), 6, 30), T=(0, 48, -.2))], tinta("#7fae58" if not neve else "#eef4fc", "pincel", esc=6, brilho=0), peso=0, sombra=False); montanhas(130, sem=2)
    casa_nordica(-8.2, 7, .95, neve=neve); casa_nordica(-8.6, 17, .75, cor_="#7a4c30", telha="#4c5a66", neve=neve); casa_nordica(8.4, 8, -.95, cor_="#96683c", telha="#6a4038", neve=neve); casa_nordica(8.2, 18, -.7, telha="#4a5248", neve=neve); casa_nordica(.8, 27, 0., w=4., d=6., cor_="#8a5a38", telha="#5a3c3c", esc=1.9, neve=neve)
    for i in range(16): a = -1.2 + 2.4 * i / 15; R = 36 + 14 * sorte(i); pinheiro(R * math.sin(a), R * math.cos(a), 6 + 4 * sorte(i + 5), neve=neve)
    cerca(-6.4, 3.6, -3.9, 2.2); cerca(4.2, 2.4, 6.6, 3.9); barril(-4.6, 2.9, 1.3); caixote(5.3, 2.2); barril(6.2, 2.0, 1.2); _poe([torno([(0, 0), (.95, 0), (1.0, .75), (.80, .75), (.78, .1), (0, .1)], 20)], tinta("#8f8a96", "tijolo", esc=.7, brilho=0), -1.9, 9.); _poe([caixa(l * .9, 0, 0, .12, .12, 2.1) for l in (-1, 1)] + [caixa(0, 0, 2.0, 2.4, 1.0, .12)], tinta("#6a4430", brilho=0), -1.9, 9.)
    luz = [Fogo((x, y, 2.45), .55, n=1) for x, y in ((-3.6, 4.6), (3.9, 5.0))]
    for x, y in ((-3.6, 4.6), (3.9, 5.0)): _poe([tubo([(0, 0, 0), (0, 0, 2.2)], .07, 8, 1), torno([(.05, 2.15), (.22, 2.45), (.25, 2.45), (.10, 2.1)], 10)], tinta("#4a3a34", brilho=0), x, y)
    return luz
def ferraria():
    """Oficina por dentro: pedra, vigas, fornalha acesa, janela com luz e ferramentas."""
    ceu("#3a2a34", "#5a3a34"); nevoa("#6a3a30", 9, 40, .45); chao("#8a6a58", "piso", "#7a5c50", esc=1.1); muro_pedra(0, 5.2, 14, 5.2, cores=("#8f7a74", "#7c6a6a", "#a08a7c", "#6c5e66"), tam=.72, sem=2); muro_pedra(-6.4, 1.5, 9, 5.2, 1.5708, cores=("#8f7a74", "#7c6a6a", "#a08a7c"), tam=.72, sem=5); muro_pedra(6.4, 1.5, 9, 5.2, -1.5708, cores=("#8f7a74", "#7c6a6a", "#a08a7c"), tam=.72, sem=8)
    _poe([caixa(x, 1.2, 4.4, .34, 9, .36) for x in (-4, -1.3, 1.4, 4.1)] + [caixa(x, 4.75, 0, .36, .36, 4.6) for x in (-5.6, -1.5, 5.6)], tinta("#5a3a28", "madeira", brilho=0)); _poe([caixa(0, 1.2, 4.75, 13, 9, .2)], tinta("#3a2620", brilho=0), peso=0)
    # fornalha
    _poe([bloco(3.2, 1.9, 1.15, 0, 0, .55, .25), bloco(.75, 1.9, 1.5, -1.2, .05, 1.7, .25), bloco(.75, 1.9, 1.5, 1.2, .05, 1.7, .25), bloco(3.4, 2.0, .7, 0, .05, 2.65, .25), bloco(2.0, 1.4, 2.2, 0, .3, 3.9, .3)], tinta("#8a5a50", "tijolo", esc=.8, brilho=0), 3.0, 4.1); _poe([caixa(0, .2, 1.05, 1.9, 1.5, 1.3, .05)], chapado("#7a1c10"), 3.0, 4.1, peso=0); _poe([move(esfera(.13 + .06 * sorte(i), n=6, m=8), T=(-.75 + 1.5 * sorte(i + 3), -.70 + .5 * sorte(i + 8), 1.14)) for i in range(22)], chapado("#ff6a22", 1.1), 3.0, 4.1, peso=0)
    f = Fogo((3.0, 3.42, 1.12), 1.05); l = bpy.data.lights.new("forja", "POINT"); l.color = cor("#ff8a3a"); l.energy = 260; l.shadow_soft_size = 0; o = bpy.data.objects.new("forja", l); o.location = (2.6, 2.2, 1.9); bpy.context.scene.collection.objects.link(o)
    # janela, prateleira e ferramentas
    _poe([caixa(0, 0, 0, 1.7, .14, 1.5)], chapado("#ffe6b0", 1.15), -3.5, 4.86, 1.9, peso=0); _poe([caixa(0, -.05, -.12, 2.0, .22, .14), caixa(0, -.05, 1.48, 2.0, .22, .14), caixa(-.92, -.05, 0, .14, .2, 1.5), caixa(.92, -.05, 0, .14, .2, 1.5), caixa(0, -.04, 0, .08, .16, 1.5), caixa(0, -.04, .72, 1.7, .16, .08)], tinta("#5a3a28", brilho=0), -3.5, 4.8, 1.9)
    _poe([caixa(0, 0, 3.0, 2.4, .10, .12)] + [caixa(-1. + .4 * i, -.12, 1.75 + .2 * (i % 2), .07, .05, 1.2 - .2 * (i % 2)) for i in range(6)], tinta("#4a3428", brilho=0), .1, 4.8); _poe([caixa(-1. + .4 * i, -.14, 1.65 + .2 * (i % 2), .22, .16, .22) for i in range(6)], tinta(METAL, brilho=.4), .1, 4.8)
    barril(-5.3, 3.9, 1.35); barril(-4.2, 4.2, 1.15); caixote(5.2, 2.2, 1.2, .8); mesa(-4.9, 1.6, 1.3, 2.4, 1.0, "#8a5a38"); return f, o
def tapecaria():
    """Mundo de fios de ouro sobre pano azul, tudo chapado."""
    ceu("#1c2450", "#1c2450"); Peca((V((-9, 2, -3), (9, 2, -3), (9, 2, 8), (-9, 2, 8)), [[0, 1, 2, 3]]), chapado("#243066"), 0)
    fios = [tubo([(x, 1.98, -3), (x, 1.98, 8)], .006, 4, 1) for x in np.linspace(-6, 6, 90)]; _poe(fios, chapado("#2c3a78"), peso=0); ou = "#f0c050"
    borda = junta([caixa(0, 1.9, z, 13, .03, .07, .01) for z in (-.55, -.25, 4.55, 4.85)] + [move(tubo([(math.cos(a) * .13, 0, math.sin(a) * .13) for a in np.linspace(0, 2 * math.pi, 9)], .02, 5, 1), T=(x, 1.88, z)) for x in np.arange(-6, 6.1, .45) for z in (-.36, 4.74)]); Peca(borda, chapado(ou), 0)
def campo_neve():
    ceu("#16204c", "#5a6aa8", "#7a88c0", "#3a4680", .5); nevoa("#5a6aa8", 14, 90, .8); chao("#dfe8f6", "pincel", esc=4); montanhas(110, c="#46588a", sem=7); [pinheiro(x, y, a, "#2a5058", True) for x, y, a in ((-6, 7, 5), (-3.5, 11, 6), (4.5, 6, 5.5), (7, 10, 7), (1.5, 15, 6), (-9, 14, 8), (10, 16, 8), (-1.5, 19, 7))]; _poe([move(esfera(1, (6, 3, .5), 8, 20), T=(x, y, -.1)) for x, y in ((-5, 4), (5, 9), (0, 14))], tinta("#eef4ff", brilho=0), peso=0)
class Neve:
    def __init__(s, area=(12, 12, 6), n=160): s.l = Lascas((0, 2, 0), 0, 999, n, cores=("#ffffff", "#e4eeff"), modo="cai", tam=.03, area=area)
    def anima(s, t): s.l.anima(t)
def taverna():
    """Taverna quente: madeira, lareira, escudos, mesas e velas."""
    ceu("#3a2420", "#5a3424"); nevoa("#7a4028", 9, 36, .4); chao("#9a6a44", "madeira", "#6a4428", esc=1.4); parede(0, 5.2, 16, 5, c="#8a5a38", padrao="madeira", esc=1.2); parede(-7, 1, 10, 5, 1.5708, c="#7e5234", padrao="madeira", esc=1.2); parede(7, 1, 10, 5, -1.5708, c="#7e5234", padrao="madeira", esc=1.2)
    _poe([caixa(x, 1, 4.3, .34, 10, .34) for x in (-4.5, -1.5, 1.5, 4.5)] + [caixa(x, 4.9, 0, .4, .4, 4.6) for x in (-6, -2.2, 2.2, 6)], tinta("#4a2e20", brilho=0)); _poe([caixa(0, 1, 4.6, 15, 10, .2)], tinta("#3a241c", brilho=0), peso=0)
    muro_pedra(-4.1, 4.75, 2.6, 2.6, cores=("#8f7a74", "#7c6a6a", "#a08a7c"), tam=.5, sem=3); _poe([caixa(0, -.35, 0, 1.5, .3, 1.3, .1)], chapado("#4a120c"), -4.1, 4.75, peso=0); f = Fogo((-4.1, 4.05, .1), .95)
    for x, c, d in ((0, "#c8402f", "#f0e0c0"), (4.1, "#2f6f9a", "#f0c050")):
        _poe([move(torno([(0, 0), (.62, 0), (.62, .08), (0, .14)], 28), Rx(math.pi / 2))], tinta(c, brilho=0), x, 4.95, 2.7); _poe([move(torno([(.48, 0), (.62, 0), (.62, .11), (.48, .12)], 28), Rx(math.pi / 2)), move(esfera(.15, n=8, m=12), T=(0, -.10, 0))], tinta(d, brilho=.3), x, 4.95, 2.7)
    mesa(-4.3, 1.6, 1.8, 1.3, .92, "#a86c3c"); mesa(4.6, 2.2, 1.8, 1.3, .92, "#a86c3c"); barril(5.9, 4.0, 1.5); barril(2.9, 4.2, 1.3); [caneca().mexe((x, y, .92), a) for x, y, a in ((-4.6, 1.3, .3), (-3.9, 1.8, 2.), (4.3, 2.0, 1.), (5.0, 2.4, .2))]
    v = [Fogo((x, y, z), .16, n=1) for x, y, z in ((-4.2, 1.5, 1.10), (4.7, 2.1, 1.10))]; _poe([move(torno([(0, 0), (.05, 0), (.05, .18), (0, .18)], 8), T=(x, y, .92)) for x, y in ((-4.2, 1.5), (4.7, 2.1))], tinta("#f4e6c8", brilho=0)); return [f] + v
