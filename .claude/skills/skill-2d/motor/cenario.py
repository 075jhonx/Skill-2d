"""Peças de cenário. O cenário nasce do tema do roteiro: junte estas peças, mude cor e luz, e crie as que faltarem.
Toda peça usa (x, y) no chão e 'ang' em radianos.
ESCALA (medida na referência): o personagem tem 2,2. Porta passa de 2,4; janela fica acima da cabeça; coluna tem 3x a altura dele e a
grossura do corpo; tocha tem a altura dele; rua tem 5 personagens de largura. Cenário pequeno estraga o estilo."""
from kit import *

def _poe(ms, mat, x=0, y=0, z=0, ang=0, peso=None, E=1., **k):
    return Peca(move(junta(ms), Rz(ang), (x, y, z), E), mat, EST["cen"] if peso is None else peso, **k)
def bloco(w, d, h, x=0, y=0, z=0, q=.35):
    """Pedra ou almofada: caixa bem arredondada. q menor = mais quadrada."""
    v, f = esfera(1, n=10, m=16); v = np.sign(v) * np.abs(v) ** q; return v * V(w / 2, d / 2, h / 2) + V(x, y, z), f

def chao(c="#d9c3a0", padrao="piso", c2=None, esc=1., tam=80, z=0.):
    v = V((-tam, -tam, z), (tam, -tam, z), (tam, tam, z), (-tam, tam, z)); return Peca((v, [[0, 1, 2, 3]]), tinta(c, padrao, c2, esc, eixo="xy", brilho=0), 0)
def parede(x, y, w, h, ang=0, c="#e8d8b8", padrao="pincel", c2=None, esc=1., d=.2):
    return _poe([caixa(0, 0, 0, w, d, h)], tinta(c, padrao, c2, esc, eixo="xz" if abs(math.cos(ang)) > .7 else "yz", brilho=0), x, y, 0, ang)
def muro_pedra(x, y, w, h, ang=0, cores=("#c9a27e", "#b98d6e", "#d8b894", "#a98378"), tam=.42, d=.4, sem=0):
    """Muro de pedra arredondada de verdade, com massa no fundo."""
    _poe([caixa(0, .08, 0, w, d * .7, h)], tinta("#7a5a4c", brilho=0), x, y, 0, ang, 0)
    ms = [[] for _ in cores]; z = 0; i = sem * 100
    while z < h - .05:
        al = tam * (.62 + .2 * sorte(i)); u = -w / 2 - tam * sorte(i + 1)
        while u < w / 2:
            i += 1; l = tam * (.75 + .8 * sorte(i)); m = max(-w / 2, u); n = min(w / 2, u + l)
            if n - m > .12: ms[int(sorte(i + 5) * len(cores))].append(bloco(n - m - .03, d * (1 + .25 * sorte(i + 7)), al - .03, (m + n) / 2, 0, z + al / 2))
            u += l
        z += al
    for m, c in zip(ms, cores):
        if m: _poe(m, tinta(c, "pincel", esc=.5, brilho=0), x, y, 0, ang)
def _telhado(w, d, h, sobe, sai, mat):
    """Telhado de duas águas; cumeeira no eixo y. Devolve malha e uv em metros, para a telha não esticar."""
    vs, fs, uv = [], [], []; a, b = w / 2 + sai, d / 2 + sai; q = math.hypot(a, sobe * a / (w / 2)); z0 = h - sobe * sai / (w / 2)
    for l in (1, -1):
        n = len(vs)
        for e in (.09, 0):
            vs += [(l * a, -b, z0 + e), (l * a, b, z0 + e), (0, b, h + sobe + e), (0, -b, h + sobe + e)]; uv += [(0, 0), (2 * b, 0), (2 * b, q), (0, q)]
        F = [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [2, 6, 7, 3], [1, 5, 6, 2], [3, 7, 4, 0]]
        fs += [[n + k for k in (f if l > 0 else f[::-1])] for f in F]
    return (np.array(vs, float), fs), uv
def casa(x, y, ang=0, w=3., d=4., h=2.6, telha="#d8502e", muro="#f1e4c8", viga="#7a4a2c", janela="#3f7fa8", folha="#2f7f9c", chamine=True, enxaimel=True, sobe=None, porta=True, esc=1.95):
    """Casa com telhado; a frente (triângulo) fica virada para -y quando ang=0. Medidas antes de multiplicar por esc."""
    sobe = sobe or w * .62; T = lambda ms, c, p="pincel", **k: _poe(ms, tinta(c, p, esc=.8, brilho=0, eixo="xz" if abs(math.cos(ang)) > .7 else "yz"), x, y, 0, ang, E=esc, **k)
    tri = (V((-w / 2, -d / 2, h), (w / 2, -d / 2, h), (0, -d / 2, h + sobe), (-w / 2, d / 2, h), (w / 2, d / 2, h), (0, d / 2, h + sobe)), [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]])
    T([caixa(0, 0, 0, w, d, h)], muro); T([tri], muro, liso=False)
    m, uv = _telhado(w, d, h, sobe, .35, None); uv = np.array(uv) * esc; Peca(move(m, Rz(ang), (x, y, 0), esc), tinta(telha, "telha", esc=1.5, eixo="uv", brilho=0), EST["cen"], liso=False, uv=uv)
    vg = [tubo([(0, -d / 2 - .34, h + sobe + .1), (0, d / 2 + .34, h + sobe + .1)], .08, 8, 1)]
    if enxaimel:
        f = -d / 2 - .02; B = lambda x0, z0, x1, z1, e=.13: tubo([(x0, f, z0), (x1, f, z1)], e / 2, 4, 1)
        vg += [B(-w / 2, h, w / 2, h), B(-w / 2, .1, -w / 2, h), B(w / 2, .1, w / 2, h), B(0, h, 0, h + sobe * .95), B(-w * .28, h, 0, h + sobe * .5), B(w * .28, h, 0, h + sobe * .5), B(-w / 2, h * .52, w / 2, h * .52), B(-w / 2, h, 0, h + sobe), B(w / 2, h, 0, h + sobe)]
        for l in (-1, 1): vg += [tubo([(l * (w / 2 + .02), -d / 2, z), (l * (w / 2 + .02), d / 2, z)], .06, 4, 1) for z in (h * .52, h - .06)] + [tubo([(l * (w / 2 + .02), q, 0), (l * (w / 2 + .02), q, h)], .06, 4, 1) for q in np.linspace(-d / 2, d / 2, 4)]
    vd, fl, mo = [], [], []
    def jan(px, pz, l=.5, a=.6, lado=0):
        g = (lambda m: m) if not lado else (lambda m: move(m, Rz(lado * math.pi / 2), (0, 0, 0)))
        fy = -d / 2 if not lado else -w / 2
        vd.append(g(caixa(px, fy, pz, l, .06, a))); mo.extend(g(q) for q in (caixa(px, fy - .03, pz - .05, l + .14, .1, .06), caixa(px, fy - .03, pz + a, l + .14, .1, .06), caixa(px, fy - .035, pz, .04, .05, a), caixa(px, fy - .035, pz + a / 2, l, .05, .04)))
        fl.extend(g(caixa(px + s * (l / 2 + .15), fy - .03, pz - .02, .24, .06, a + .04)) for s in (-1, 1))
    jan(0, h + sobe * .16, .4, .45); jan(-w * .25, h * .60); jan(w * .25, h * .60)
    for l in (-1, 1):
        for q in (-d * .25, d * .25): jan(q, h * .60, lado=l)
    if porta: mo.append(caixa(0, -d / 2 - .02, 0, .8, .1, h * .5)); fl.append(caixa(0, -d / 2 - .06, 0, .62, .1, h * .5 - .1))
    T(vg + mo, viga, "madeira"); T(vd, janela, "lisa", peso=0); T(fl, folha)
    if chamine: T([caixa(w * .22, d * .2, h + sobe * .3, .42, .42, sobe * .9, .04), caixa(w * .22, d * .2, h + sobe * 1.2, .54, .54, .12, .03)], "#c9b49a")
def arvore(x, y, alt=6.5, c="#5fae3c", tronco="#7a5236", sem=0):
    _poe([tubo([(0, 0, 0), (.05, 0, alt * .3), (0, .05, alt * .6)], [.16, .11, .08])], tinta(tronco, "madeira", brilho=0), x, y); moita(x, y, alt * .34, c, alt * .68, sem + int(x * 7 + y * 3), 13)
def moita(x, y, r=.5, c="#5fae3c", z=0., sem=0, n=9):
    ms = [[], []]
    for i in range(n):
        a = sorte(i + sem) * 6.28; k = r * (.35 + .5 * sorte(i + sem + 9)); v, f = esfera(r * (.42 + .22 * sorte(i + sem + 3)), n=9, m=12)
        v = v * (1 + .10 * np.sin(v[:, 0] * 14 / r) * np.sin(v[:, 2] * 12 / r + v[:, 1] * 9 / r))[:, None]; ms[i % 2].append((v + V(k * math.cos(a), k * math.sin(a), z + r * (.3 + .55 * sorte(i + sem + 5))), f))
    for m, q in zip(ms, (1., .78)): _poe(m, tinta(tuple(q * p for p in cor(c)), "pincel", esc=.35, brilho=0), x, y)
def colinas(dist=60, c="#7cbf4a", longe="#6f9fd0", sem=0):
    """Campo e serra no horizonte."""
    for i in range(9):
        a = -1.3 + 2.6 * i / 8; R = dist * (1.5 + .3 * sorte(i + sem)); _poe([esfera(1, (dist * .5, dist * .2, dist * (.13 + .12 * sorte(i + sem + 4))), 12, 24)], tinta(longe, "pincel", esc=12, brilho=0), R * math.sin(a), R * math.cos(a), 0, -a, 0, sombra=False)
        R = dist * (.85 + .2 * sorte(i + sem + 8)); _poe([esfera(1, (dist * .42, dist * .25, dist * (.05 + .05 * sorte(i + sem + 2))), 12, 24)], tinta(c, "pincel", esc=8, brilho=0), R * math.sin(a), R * math.cos(a), 0, -a, 0, sombra=False)
def poste(x, y, alt=7., c="#b8703c"):
    _poe([torno([(0, 0), (.24, 0), (.24, .12), (.13, .3), (.10, .4), (.09, alt - .4), (.13, alt - .34), (.07, alt - .25), (.11, alt - .12), (0, alt + .1)], 12)], tinta(c, "madeira", brilho=0), x, y)
def bandeirinhas(a, b, cai=.6, n=16, cores=("#e8503a", "#2f9ab0", "#f2c23c", "#5a48b8", "#f4efe6")):
    """Varal de bandeirinha de um ponto (x,y,z) a outro."""
    a, b = V(*a), V(*b); q = np.linspace(0, 1, 2 * n + 1)[:, None]; P = a + (b - a) * q; P[:, 2] -= cai * 4 * (q * (1 - q))[:, 0]
    _poe([tubo(P, .012, 5, 1)], tinta("#efe6d8", brilho=0), peso=0); ms = [[] for _ in cores]
    for i in range(n):
        p0, p1 = P[2 * i], P[2 * i + 1]; t = (p0 + p1) / 2 - V(0, .04 * math.sin(i), np.linalg.norm(p1 - p0) * 1.15); ms[i % len(cores)].append((np.array([p0, p1, t]), [[0, 1, 2]]))
    for m, c in zip(ms, cores):
        if m: _poe(m, tinta(c, brilho=0), peso=0, liso=False)
def barril(x, y, alt=1.4, c="#c08a4a"):
    r = alt * .36; p = lambda q, k=1.: r * k * (1 + .22 * math.sin(math.pi * q)); L = [(0, 0)] + [(p(q), q * alt) for q in np.linspace(0, 1, 9)] + [(p(1) * .85, alt), (p(1) * .85, alt * .95), (0, alt * .95)]
    _poe([torno(L, 24)], tinta(c, "madeira", esc=.5, brilho=0), x, y)
    _poe([torno([(p(q, 1.02), q * alt - .03), (p(q, 1.05), q * alt - .03), (p(q, 1.05), q * alt + .03), (p(q, 1.02), q * alt + .03)], 24) for q in (.12, .34, .66, .88)], tinta("#3a3f58", brilho=0), x, y)
def caixote(x, y, w=1.4, h=.95, z=0, ang=0, c="#d09a58"):
    ms = [caixa(0, 0, k * h / 4 + .01, w, w * .8, h / 4 - .02, .02) for k in range(4)] + [caixa(sx * w * .5, sy * w * .4, 0, .1, .1, h, .02) for sx in (-1, 1) for sy in (-1, 1)]
    _poe(ms, tinta(c, "madeira", esc=.6, brilho=0), x, y, z, ang)
def vaso(x, y, t=.85, c="#c8623c", flores=("#f2a0b8", "#fff2d8", "#e8503a")):
    _poe([torno([(0, 0), (t * .32, 0), (t * .46, t * .7), (t * .56, t * .7), (t * .56, t * .88), (t * .46, t * .88), (0, t * .8)], 20)], tinta(c, "pincel", esc=.4, brilho=0), x, y); moita(x, y, t * .6, "#4f9a3c", t * .7, int(x * 9))
    for j, f in enumerate(flores): _poe([esfera(t * .10, n=6, m=8) if False else move(esfera(t * .10, n=6, m=8), T=(t * .62 * math.sin(k * 1.9 + j), -t * .30 - t * .3 * sorte(k + j), t * (1.0 + .55 * sorte(k * 3 + j)))) for k in range(5)], tinta(f, brilho=0), x, y)
def mesa(x, y, w=2.6, d=1.3, h=.95, c="#c98d52", padrao="madeira", ang=0):
    _poe([caixa(0, 0, h - .1, w, d, .1, .03)] + [caixa(sx * (w / 2 - .1), sy * (d / 2 - .1), 0, .1, .1, h - .1, .02) for sx in (-1, 1) for sy in (-1, 1)], tinta(c, padrao, brilho=0), x, y, 0, ang)
def coluna(x, y, alt=8., r=.62, c="#efe6d6", ouro="#e0aa3e", padrao="marmore"):
    _poe([torno([(0, 0), (r * 1.6, 0), (r * 1.6, .25), (r * 1.25, .3), (r * 1.25, .42), (r, .5), (r * .92, alt - .7), (r * .92, alt)], 24)], tinta(c, padrao, brilho=0), x, y)
    _poe([torno([(r, alt - .7), (r * 1.15, alt - .66), (r, alt - .6), (r * 1.1, alt - .4), (r * 1.6, alt - .1), (r * 1.7, alt - .1), (r * 1.7, alt + .1), (0, alt + .1)], 24), torno([(r * 1.2, .42), (r * 1.34, .46), (r * 1.34, .52), (r, .56)], 24)], tinta(ouro, "pincel", brilho=.4), x, y)
def arco(x, y, vao=5., alt=8., d=.9, ang=0, c="#efe6d6", ouro="#e0aa3e"):
    """Arco redondo apoiado na altura 'alt'."""
    def faixa(r0, r1, p):
        a = np.linspace(0, math.pi, 25); A = lambda r, y: np.stack([r * np.cos(a), np.full(25, y), alt + r * np.sin(a)], -1)
        v = np.concatenate([A(r0, -p), A(r1, -p), A(r1, p), A(r0, p), A(r0, -p)]); return v, [q[::-1] for q in grade(5, 25, False)]
    _poe([faixa(vao / 2, vao / 2 + .45, d / 2)], tinta(c, "marmore", brilho=0), x, y, 0, ang); _poe([faixa(vao / 2 - .06, vao / 2 + .10, d / 2 + .05), faixa(vao / 2 + .38, vao / 2 + .5, d / 2 + .05)], tinta(ouro, "pincel", brilho=.4), x, y, 0, ang)
def cortina(x, y, w=2.2, h=7.5, c="#3f8fc0", ang=0, z=.1):
    u = np.linspace(-1, 1, 33); v = np.concatenate([np.stack([u * w / 2 * (1 - .25 * math.sin(math.pi * q)), .10 * np.sin(u * 16), np.full(33, z + h * q)], -1) for q in np.linspace(0, 1, 8)]); _poe([(v, grade(8, 33, False))], tinta(c, brilho=0), x, y, 0, ang)
def barraca(x, y, w=2.4, ang=0, cores=("#2f8fb0", "#f4efe6"), madeira="#b8783f", esc=1.5):
    """Barraca de feira com toldo listrado."""
    _poe([caixa(sx * w / 2, sy, 0, .1, .1, 2.3 + .35 * (sy > 0), .02) for sx in (-1, 1) for sy in (-.6, .6)] + [caixa(0, -.5, 0, w, .5, .9, .03)], tinta(madeira, "madeira", brilho=0), x, y, 0, ang, E=esc); n = 10; l = (w + .3) / n; ms = [[], []]
    for i in range(n):
        u = -(w + .3) / 2 + i * l; b = [(u + l * k / 6, -1.05, 2.12 - .20 * math.sin(math.pi * k / 6)) for k in range(7)]; ms[i % 2].append((np.array([(u, .7, 2.72), (u + l, .7, 2.72), (u + l, -1.0, 2.25), (u, -1.0, 2.25)] + b), [[0, 3, 2, 1], [3, 4] + list(range(5, 11)) + [2]]))
    for m, c in zip(ms, cores): _poe(m, tinta(c, brilho=0), x, y, 0, ang, E=esc, liso=False)
def lampiao(x, y, z, luz="#ffd070"):
    _poe([torno([(0, 0), (.10, 0), (.13, .05), (.10, .3), (.16, .34), (0, .5)], 6)], tinta("#4a3a44", brilho=0), x, y, z, liso=False); _poe([esfera(.12, n=8, m=10)], chapado(luz, 1.6), x, y, z + .18, peso=0)
def poca(x, y, rx=1.2, ry=.5, c="#7fb4dc"):
    a = np.arange(28) * 2 * math.pi / 28; r = 1 + .12 * np.sin(a * 3 + x); _poe([(np.stack([rx * r * np.cos(a), ry * r * np.sin(a), np.full(28, .012)], -1), [list(range(28))])], tinta(c, "marmore", "#d8ecfa", .5, brilho=0), x, y, peso=0, sombra=False)
def mancha(alvo, w=3., h=1., giro=.6, dx=0., dy=0., longe=6.):
    """Sombra dura cortando a cena (galho, telhado, janela): uma placa invisível entre o sol e o alvo."""
    x = unit(np.cross(V(0, 0, 1), SOL)); y = np.cross(SOL, x); x, y = x * math.cos(giro) + y * math.sin(giro), y * math.cos(giro) - x * math.sin(giro)
    c = V(*alvo) + SOL * longe + x * dx + y * dy; p = Peca((np.array([c - x * w / 2 - y * h / 2, c + x * w / 2 - y * h / 2, c + x * w / 2 + y * h / 2, c - x * w / 2 + y * h / 2]), [[0, 1, 2, 3]]), chapado("#000000"), 0); p.o.visible_camera = False; return p

# ---------------------------------------------------------------- templo, museu, ruína
def coluna_pintada(x, y, alt=8., r=.72, base="#e9b48a", faixas=("#c8503c", "#2f4fa0", "#e8c890", "#3f8fa8", "#c8503c", "#2f4fa0"), pe="#7a4a5a", sem=0):
    """Coluna grossa com faixas pintadas embaixo e no topo, e desenhos no meio."""
    R = lambda z: r * (1.12 - .22 * z / alt); T = lambda z0, z1, c, k=1.: _poe([torno([(R(z0) * k, z0), (R(z0) * k * 1.02, z0 + .02), (R(z1) * k * 1.02, z1 - .02), (R(z1) * k, z1)], 28)], tinta(c, "pincel", esc=1.5, brilho=0), x, y)
    _poe([torno([(0, 0), (r * 1.75, 0), (r * 1.6, .35), (r * 1.15, .42), (0, .42)], 28)], tinta(pe, "pincel", brilho=0), x, y); T(.4, alt, base, .985); z = .5
    for c in faixas: T(z, z + .26, c); z += .29
    for i, c in enumerate(faixas[:3]): T(alt - 1.7 + i * .24, alt - 1.48 + i * .24, c)
    _poe([torno([(r, alt - 1.), (r * 1.1, alt - .9), (r * 1.55, alt - .1), (r * 1.6, alt), (0, alt)], 28)], tinta("#2f7f98", "listra", "#e8b03c", .16, brilho=0), x, y); glifos(x, y, .001, alt - z - 2., 0, z + .15, sem=sem, raio=lambda q: R(q) * 1.012)
_G = {"sol": [[(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 25)[:-1] for r in [.30 if int(round(a / (math.pi / 12))) % 2 else .42]]],
      "onda": [[(q, .06 * math.sin(q * 18) + k + e) for q, e in [(q, .05) for q in np.linspace(-.42, .42, 14)] + [(q, -.05) for q in np.linspace(.42, -.42, 14)]] for k in (-.22, 0, .22)],
      "olho": [[(.44 * math.cos(a), .20 * math.sin(a) * abs(math.sin(a)) + .05) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], [(-.10, -.14), (.02, -.14), (-.08, -.42), (-.16, -.40)]],
      "planta": [[(.05, -.42), (.05, 0), (-.05, 0), (-.05, -.42)]] + [[(0, -.05), (.10 * math.cos(b) + .20 * math.sin(b), .20 * math.cos(b) - .10 * math.sin(b)), (.46 * math.sin(b), .46 * math.cos(b)), (-.10 * math.cos(b) + .20 * math.sin(b), .20 * math.cos(b) + .10 * math.sin(b))] for b in (-.8, 0, .8)],
      "barra": [[(k - .05, -.32), (k + .05, -.32), (k + .05, .32), (k - .05, .32)] for k in (-.24, 0, .24)],
      "seta": [[(-.05, -.42), (.05, -.42), (.05, .1), (.28, .1), (0, .44), (-.28, .1), (-.05, .1)]]}
def glifos(x, y, w, h, ang=0, z=.6, tam=.62, cores=("#b8402c", "#2f4f90", "#2f7f88", "#7a3c34"), sem=0, raio=None):
    """Desenhos pintados na parede (frente em -y) ou em volta de uma coluna (raio)."""
    ms = [[] for _ in cores]; nx = max(1, int(w / (tam * 1.35))) if not raio else 7; i = sem * 31
    for l in range(max(0, int(h / (tam * 1.3)))):
        for k in range(nx):
            i += 1; zz = z + (l + .5) * tam * 1.3
            for pol in _G[list(_G)[int(sorte(i * 1.7) * 6)]]:
                p = np.array(pol) * tam
                if raio: a = (k + .5 * (l % 2)) * 2 * math.pi / nx + p[:, 0] / raio(zz); r = raio(zz + 0) ; v = np.stack([np.sin(a) * r, -np.cos(a) * r, zz + p[:, 1]], -1)
                else: v = np.stack([(k + .5 - nx / 2) * w / nx + p[:, 0], np.full(len(p), -.012), zz + p[:, 1]], -1)
                ms[int(sorte(i * 2.3) * len(cores))].append((v, [list(range(len(p)))]))
    for m, c in zip(ms, cores):
        if m: _poe(m, tinta(c, brilho=0), x, y, 0, ang, 0, liso=False, sombra=False)
def faixa_mosaico(x, y, w, z, ang=0, h=.34, cores=("#c8503c", "#f0dcae", "#2f7f98", "#e8a83c", "#2f4f90")):
    """Barra de azulejos coloridos na parede."""
    n = max(3, int(w / (h * 1.15))); ms = [[] for _ in cores]
    for i in range(n): ms[i % len(cores)].append(caixa((i + .5 - n / 2) * w / n, 0, z, w / n * .86, .08, h * .8, .02))
    _poe([caixa(0, .02, z - h * .12, w, .08, h, .02)], tinta("#4a2c48", brilho=0), x, y, 0, ang)
    for m, c in zip(ms, cores): _poe(m, tinta(c, brilho=0), x, y, 0, ang, 0)
class Tocha:
    """Pedestal com fogo chapado em três camadas. Chame .anima(t)."""
    def __init__(s, x, y, alt=1.9, c="#2c3a78", ouro="#d8a04a"):
        _poe([torno([(0, 0), (.42, 0), (.42, .12), (.26, .2), (.15, .4), (.13, alt - .5), (.18, alt - .42), (.14, alt - .35)], 10)], tinta(c, brilho=0), x, y, liso=False); _poe([torno([(.14, alt - .36), (.46, alt), (.50, alt), (.50, alt + .08), (0, alt + .02)], 10)], tinta(ouro, brilho=0), x, y, liso=False)
        s.b, s.f = V(x, y, alt), [Peca((np.zeros((14, 3)), [list(range(14))]), chapado(c, 1.2), 0, liso=False, sombra=False) for c in ("#ff7a1c", "#ffb52e", "#fff2a0")]
    def anima(s, t):
        from kit import _cam
        for i, p in enumerate(s.f):
            q = np.linspace(0, 1, 7); w = (.36 - .09 * i) * np.sin(math.pi * (.16 + .84 * q)) ** .8; h = (1.15 - .28 * i) * (1 + .10 * math.sin(t * 9 + i + s.b[0])); o = .10 * q ** 1.5 * np.sin(t * 7 + q * 4 + i + s.b[0])
            P = s.b + V(0, 0, 1) * (q * h)[:, None] - _cam["f"] * (.03 + .03 * i); p.muda(np.concatenate([P + (o - w)[:, None] * _cam["x"], (P + (o + w)[:, None] * _cam["x"])[::-1]]))
def anfora(x, y, alt=1.3, c="#2f5fa0", faixa="#e8b04c"):
    p = [(0, 0), (.16, 0), (.2, .05), (.36, .35), (.42, .58), (.30, .80), (.16, .88), (.17, .94), (.26, 1.), (.20, 1.), (0, .95)]; _poe([torno([(r * alt, z * alt) for r, z in p], 22)], tinta(c, "pincel", brilho=0), x, y); _poe([torno([(r * alt, z * alt) for r, z in ((.425, .54), (.435, .56), (.42, .63), (.40, .65))], 22)], tinta(faixa, brilho=0), x, y)
def escadaria(x, y, w=5., n=9, prof=.55, alt=.28, c="#8a5a78", ang=0):
    _poe([caixa(0, i * prof + prof / 2 + (n - i) * 0, 0, w, prof, (i + 1) * alt, .03) for i in range(n)], tinta(c, "pincel", esc=2, brilho=0), x, y, 0, ang)
def entulho(area, n=20, c="#b98a86", sem=0):
    x0, x1, y0, y1 = area; R = lambda k: sorte(k + sem * 77); _poe([move(esfera(.05 + .16 * R(i) ** 2, (1.2, 1, .7), 6, 8), T=(x0 + (x1 - x0) * R(i + 100), y0 + (y1 - y0) * R(i + 200), .04)) for i in range(n)], tinta(c, brilho=0), liso=False)
def luz_de_janela(alvo, vaos=3, vao=1.5, tapa=2.2, comp=14., giro=.5):
    """Penumbra com faixas de luz no chão e nas paredes, como luz entrando por janelas altas."""
    p = vao + tapa
    for i in range(-vaos // 2, vaos // 2 + 2): mancha(alvo, comp, tapa, giro, dy=(i - .5) * p, longe=16)
    for s in (-1, 1): mancha(alvo, comp * 3, 30, giro, dy=s * ((vaos / 2 + 1) * p + 14), longe=16)

# ---------------------------------------------------------------- fundo pintado (vídeo 1: cenário é uma pintura parada, só a frente é 3D)
class Fundo:
    """Pintura atrás de tudo, presa à câmera. zoom, dx e dy escolhem o recorte; borra desfoca (use em close). Chame .anima() depois de camera(...)."""
    def __init__(s, img, zoom=1., dx=0., dy=0., borra=0.):
        import os, subprocess, tempfile
        if not os.path.exists(img): raise FileNotFoundError(f"fundo não encontrado: {img}")
        if borra:
            d = os.path.join(tempfile.mkdtemp(), "f.png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", img, "-vf", f"gblur={borra}", d], check=True); img = d
        i = bpy.data.images.load(os.path.abspath(img)); s.asp = i.size[0] / i.size[1]; s.z, s.dx, s.dy = zoom, dx, dy
        m = bpy.data.materials.new("fundo"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree); N("OutputMaterial", ent={0: N("Emission", ent={0: N("TexImage", image=i)})})
        s.p = Peca((np.zeros((4, 3)), [[0, 1, 2, 3]]), m, 0, liso=False, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], sombra=False)
    def anima(s):
        from kit import _cam
        r = bpy.context.scene.render; q = r.resolution_x / r.resolution_y; D = 300.; H = D * _cam["alt"] * max(1., q / s.asp) * s.z; W = H * s.asp; c = _cam["pos"] + _cam["f"] * D + _cam["x"] * s.dx * W + _cam["y"] * s.dy * H
        s.p.muda(np.array([c + _cam["x"] * a * W / 2 + _cam["y"] * b * H / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
class SombraChao:
    """Mancha escura e macia nos pés: prende o personagem no chão pintado, que não recebe sombra de verdade."""
    def __init__(s, c="#241a3c", forca=.6):
        k = ("sombrachao", c); from kit import _mats
        if k not in _mats:
            m = bpy.data.materials.new("sc"); m.use_nodes = True; m.cycles.emission_sampling = "NONE"; N = Nos(m.node_tree); N("OutputMaterial", ent={0: N("MixShader", ent={0: N("Attribute", "Fac", attribute_name="fac"), 1: N("BsdfTransparent"), 2: N("Emission", ent={0: cor(c)})})}); _mats[k] = m
        s.p = Peca((np.zeros((49, 3)), [[i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i] for i in range(24)] + [[24 + i, 24 + (i + 1) % 24, 48] for i in range(24)]), _mats[k], 0, sombra=False); s.p.fac(np.r_[np.zeros(24), np.full(25, forca)])
    def anima(s, x, y, rx=.55, ry=.24, z=.01):
        a = np.arange(24) * math.pi / 12; e = lambda k: np.stack([x + rx * k * np.cos(a), y + ry * k * np.sin(a), np.full(24, z)], -1); s.p.muda(np.concatenate([e(1.), e(.55), [[x, y, z]]]))
