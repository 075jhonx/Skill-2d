"""Formas esculpidas do personagem: pano com dobra, mão, tênis, orelha e capuz."""
from kit import *

def funde(ms, voxel=.01, alisa=4):
    """Junta várias formas numa pele só, sem emenda."""
    v, f = junta(ms); me = bpy.data.meshes.new("f"); me.from_pydata(v.tolist(), [], f); o = bpy.data.objects.new("f", me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = alisa
    bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r = np.array([q.co[:] for q in m.vertices]), [list(p.vertices) for p in m.polygons]
    bpy.data.objects.remove(o); assert len(r[0]), "funde: nada sobrou, voxel grande demais"; return r

def dobra(q, a, q0, a0, inc, amp, w=.03, larg=.9):
    """Uma prega: crista que cruza o tubo. inc: o quanto ela desce ao dar a volta."""
    d = (a - a0 + math.pi) % (2 * math.pi) - math.pi; return amp * np.exp(-((q - q0 - inc * d) / w) ** 2 - (d / larg) ** 2)
def tecido(P, raio, n=40, m=32):
    """Tubo de pano ao longo de P. raio(q, a) dá o raio em cada ponto: q de 0 a 1 no comprimento, a é o ângulo (-90 graus = frente)."""
    P = np.asarray(P, float); c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, 1, n); P = np.stack([np.interp(q * c[-1], c, P[:, k]) for k in range(3)], -1)
    for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; l = np.cross(T[0], V(0, 1, 0)); l = unit(l) if np.linalg.norm(l) > .3 else V(1, 0, 0); L = []
    for t in T: l = unit(l - t * (l @ t)); L.append(l)  # leva a mesma orientação até o fim: o pano não torce
    L = np.array(L); U = np.cross(L, T); a = np.arange(m) * 2 * math.pi / m; R = np.broadcast_to(raio(q[:, None], a[None]), (n, m))
    v = P[:, None] + (R * np.cos(a))[..., None] * L[:, None] + (R * np.sin(a))[..., None] * U[:, None]; fim = lambda i: P[i] + (v[i] - P[i]) * .3
    return np.concatenate([fim(0)[None], v, fim(-1)[None]]).reshape(-1, 3)
def malha_tecido(n=40, m=32, comp=1.):
    """Faces e uv que combinam com tecido()."""
    q = np.r_[0, np.linspace(0, 1, n), 1]; a = np.abs(np.arange(m) * 2 / m - 1); uv = np.stack(np.broadcast_arrays(a[None] * .35, q[:, None] * comp), -1).reshape(-1, 2)
    return (np.random.default_rng(0).random(((n + 2) * m, 3)), [f[::-1] for f in grade(n + 2, m)]), uv

_I = lambda q, x, y: np.interp(q, x, y)
def manga(sem, gr=1., curvado=0.):
    """Manga de moletom: ombro cheio, sanfona no cotovelo, pano fofo caindo sobre o punho."""
    R = lambda k: sorte(sem + k * 3.7)
    def f(q, a):
        r = _I(q, [0, .08, .3, .5, .68, .80, .86, .875, .895, .985, 1], [.080, .104, .116, .112, .118, .129, .116, .090, .092, .090, .078]) * gr + 0 * a
        for k in range(5): r = r + dobra(q, a, .40 + .06 * k, 6.28 * R(k), .05 * (R(k + 9) - .5), .007 + .014 * curvado, .022, 1.)
        for k in range(5): r = r + dobra(q, a, .69 + .032 * k, 6.28 * R(k + 20), .03 * (R(k + 29) - .5), .009, .020, 1.3)
        for k in range(3): r = r + dobra(q, a, .14 + .07 * k, 1.6 + 3 * R(k + 40), .10, .007, .02, .8)
        return r - .0035 * (np.cos(a * 16) > .3) * ((q > .90) & (q < .98))  # canelado do punho
    return f
def tronco(sem, L=1., barra=True):
    R = lambda k: sorte(sem + k * 5.3)
    def f(q, a):
        r = _I(q, [0, .015, .10, .115, .20, .42, .68, .84, .93, 1], [.20, .238, .238, .250, .264, .254, .242, .222, .175, .12] if barra else [.20, .235, .240, .243, .248, .246, .240, .222, .175, .12]) + 0 * a
        for k in range(8): r = r + dobra(q, a, .15 + .028 * (k % 4), 6.28 * R(k), .04 * (R(k + 9) - .5), .012, .016, .8)
        for s in (0, math.pi):
            for k in range(3): r = r + dobra(q, a, .72 - .09 * k, s - .5 * math.cos(s), -.13 * math.cos(s), .012, .018, .8)  # pregas que saem da axila
        r = r - .003 * (np.cos(a * 30) > .3) * ((q > .02) & (q < .095)) * barra
        return r * L * (1 - .10 * np.sin(a) ** 2)
    return f
def calca(sem, gr=1.):
    R = lambda k: sorte(sem + k * 7.1)
    def f(q, a):
        r = _I(q, [0, .1, .35, .55, .80, .93, 1], [.100, .120, .124, .118, .120, .130, .122]) * gr + 0 * a
        for k in range(4): r = r + dobra(q, a, .80 + .045 * k, 6.28 * R(k), .02, .010, .022, 1.4)
        for k in range(4): r = r + dobra(q, a, .44 + .06 * k, -1.57 + 1.5 * (R(k + 9) - .5), .05 * (R(k + 5) - .5), .011, .018, .9)
        for k in range(3): r = r + dobra(q, a, .10 + .06 * k, -.6 + R(k + 14), .12, .008, .02, .8)
        return r
    return f

_maos = {}
def mao(jeito, l):
    """jeito: aberta, solta, punho ou aponta. Quatro dedos e polegar; -z é para onde o braço vai, -y é a palma."""
    if (jeito, l) not in _maos:
        ms = [esfera(1, (.082, .048, .085), 12, 18), tubo([(0, 0, .10), (0, 0, .0)], [.050, .055], 12)]
        ms = [move(ms[0], T=(0, 0, -.03)), ms[1]] + ([move(esfera(1, (.080, .050, .058), 12, 18), T=(0, -.018, -.055))] if jeito in ("punho", "aponta") else [])
        for i in (-1.5, -.5, .5, 1.5):
            x, c = i * .041, 1 - .10 * abs(abs(i) - .5) - (.12 if i * l > 1 else 0); j = jeito
            if j == "aponta": j = "reto" if i * l < -1 else "punho"
            P = {"aberta": [(x, 0, -.07), (x * 1.35, -.010, -.13), (x * 1.75, -.004, -.07 - .135 * c)], "solta": [(x, 0, -.07), (x * 1.08, -.022, -.12), (x * 1.02, -.040, -.07 - .105 * c)],
                 "punho": [(x, .012, -.066), (x, -.022, -.100), (x * .97, -.058, -.088), (x * .95, -.062, -.040)], "reto": [(x, 0, -.07), (x, -.004, -.14), (x, -.004, -.235)]}[j]
            ms.append(tubo(P, np.linspace(.0275, .0235, len(P)), 10, 3))
        P = {"aberta": [(-l * .045, 0, .0), (-l * .105, -.018, -.040), (-l * .150, -.022, -.085)], "solta": [(-l * .045, -.01, .0), (-l * .098, -.026, -.040), (-l * .108, -.040, -.095)]}.get(jeito, [(-l * .045, -.01, .0), (-l * .080, -.056, -.030), (-l * .030, -.088, -.062)])
        ms.append(tubo(P, [.036, .031, .026], 10, 3)); _maos[jeito, l] = funde(ms, .0075, 3)
    return _maos[jeito, l]

def orelha(l):
    """Devolve a orelha e o miolo dela, centradas na origem, com a face para o lado l."""
    a = np.linspace(0, 2 * math.pi, 22); aro = tubo(np.stack([np.full(22, l * .026), .072 * np.cos(a), .098 * np.sin(a) * (1 + .10 * np.sin(a))], -1), .021, 10, 1)
    return funde([esfera(1, (.030, .078, .100), 12, 18), aro, tubo([(l * .020, -.012, .045), (l * .034, .012, .0), (l * .022, -.022, -.050)], [.010, .016, .012], 8, 3)], .009, 3), move(esfera(1, (.012, .046, .066), 10, 16), T=(l * .031, -.004, .002))

def tenis():
    """Tênis: cabedal, sola, biqueira e cadarço com laço. Frente em -y."""
    a = np.linspace(0, 2 * math.pi, 26); corpo = funde([move(esfera(1, (.098, .125, .078), 14, 22), T=(0, -.135, .070)), move(esfera(1, (.084, .100, .095), 14, 22), T=(0, .030, .085)), move(esfera(1, (.080, .110, .078), 14, 22), Rx(.42), (0, -.050, .112)),
                   tubo(np.stack([.066 * np.cos(a), .022 + .066 * np.sin(a), .168 + .012 * np.sin(a)], -1), .021, 10, 1), move(esfera(1, (.044, .022, .056), 10, 14), Rx(.5), (0, -.062, .190))], .0095, 4)
    t = np.arange(36) * 2 * math.pi / 36; X = (.108 - .012 * np.sin(t) + .004 * np.cos(2 * t)) * np.cos(t); Y = -.058 + .208 * np.sin(t); an = lambda k, z: np.stack([X * k, (Y + .058) * k - .058, np.full(36, z)], -1)
    sola = np.concatenate([an(.2, 0), an(.97, 0), an(1., .008), an(1.01, .034), an(.97, .042), an(.2, .042)]), grade(6, 36)
    bico = tubo([(.092 * math.cos(q), -.150 - .085 * math.sin(q) * .35, .052 + .098 * math.sin(q)) for q in np.linspace(.05, math.pi - .05, 14)], .006, 8, 2); z = lambda y: .200 + (y + .062) * .62
    cad = [tubo([(-.052, y + .010, z(y) - .020), (0, y, z(y) + .004), (.052, y + .010, z(y) - .020)], .0095, 8, 2) for y in (-.100, -.125, -.150)] + [tubo([(-.050 * s, -.100, z(-.100) - .016), (.050 * s, -.125, z(-.125) - .016)], .008, 8, 2) for s in (-1, 1)]
    for s in (-1, 1):
        cad.append(tubo([(0, -.100, .186), (s * .036, -.108, .202), (s * .078, -.122, .186), (s * .080, -.138, .158), (s * .036, -.124, .172), (0, -.104, .186)], .0085, 8, 2)); cad.append(tubo([(0, -.104, .186), (s * .026, -.140, .166), (s * .044, -.176, .134)], .0075, 8, 2))
    return corpo, sola, bico, junta(cad)

def capuz():
    """Capuz caído: gola grossa em volta do pescoço (V na frente) e a bolsa nas costas."""
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 40); tr = (np.sin(a) + 1) / 2  # 0 na frente, 1 atrás
    gola = tubo(np.stack([(.165 + .035 * tr) * np.cos(a), .015 + .165 * np.sin(a), -.055 + .125 * tr ** .7], -1), .040 + .040 * tr, 14, 1)
    bolsa = [move(esfera(1, (.235, .125, .150), 14, 24), Rx(.25), (0, .165, -.045)), move(esfera(1, (.150, .100, .120), 14, 24), T=(0, .205, -.135)), move(esfera(1, (.200, .090, .070), 14, 24), T=(0, .150, .035))]
    return funde([gola], .012, 3), funde(bolsa, .014, 5)
def placa(X, Z, y, grosso=.012):
    """Chapa fina sobre uma superfície: X e Z são grades (n, m), y(x, z) é a frente."""
    n, m = X.shape; F = np.stack([X, y(X, Z) - grosso, Z], -1).reshape(-1, 3); A = np.stack([X, y(X, Z) + .012, Z], -1).reshape(-1, 3); g = grade(n, m, False); k = n * m
    b = [i for i in range(m)] + [i * m + m - 1 for i in range(1, n)] + [(n - 1) * m + i for i in range(m - 2, -1, -1)] + [i * m for i in range(n - 2, 0, -1)]
    return np.concatenate([F, A]), g + [[k + j for j in f[::-1]] for f in g] + [[b[(i + 1) % len(b)], b[i], k + b[i], k + b[(i + 1) % len(b)]] for i in range(len(b))]

def interroga():
    """O "?" do canal E Se? Brasil: grosso, com ponto quadrado. Altura 1, centrado, virado para -y. Use só onde couber natural (roupa, placa, casco, bandeira), não em toda cena."""
    a = np.linspace(3.3, -.75, 16); c = np.r_[[[.068 * math.cos(q), .385 + .062 * math.sin(q)] for q in a], [[.004, .315], [0, .285]]]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = np.stack([-T[:, 1], T[:, 0]], -1) * .027
    v = np.concatenate([c + n, c - n, [[-.029, .205], [.029, .205], [.029, .258], [-.029, .258]]]); m = len(c); v = (v - V(0, (v[:, 1].max() + v[:, 1].min()) / 2)) / np.ptp(v[:, 1])
    return np.stack([v[:, 0], 0 * v[:, 0], v[:, 1]], -1), [[i, i + 1, m + i + 1, m + i] for i in range(m - 1)] + [[2 * m, 2 * m + 1, 2 * m + 2, 2 * m + 3]]
class Bandeira:
    """Bandeira do canal: pano verde com o "?" amarelo dos dois lados. mexe(pe, t, vento, giro)."""
    def __init__(s, alt=1.5, larg=.85, c="#1f8a3c", marca="#ffd21a"):
        s.alt, s.l = alt, larg; s.mastro = Peca(tubo([(0, 0, i * alt / 9) for i in range(10)], .022, 8, 2), tinta("#c98a50", brilho=0), .5); m, uv = placa(*np.meshgrid(np.linspace(0, 1, 18), np.linspace(0, 1, 10)), lambda x, z: 0 * x, .004), None; s.base = np.asarray(m[0]); s.pano = Peca(m, tinta(c, brilho=0, tons=True), .7)
        v, f = interroga(); s.q = v; s.f, s.t_ = Peca((v, f), chapado(marca), 0, liso=False, sombra=False), Peca((v, [k[::-1] for k in f]), chapado(marca), 0, liso=False, sombra=False)
    def mexe(s, pe, t, vento=1., giro=0.):
        a = s.l * .66; R = Rz(giro)
        def onda(u, z, fora): x = u * s.l; return np.stack([x * (1 - .04 * vento), .10 * vento * u * np.sin(u * 7 - t * 11) + fora, s.alt - a + z * a - .10 * (1.2 - vento) * u + .03 * vento * u * np.sin(u * 5 - t * 9)], -1)
        poe = lambda p, v: p.muda(v @ R.T + V(*pe)); poe(s.mastro, tubo([(0, 0, i * s.alt / 9) for i in range(10)], .022, 8, 2)[0]); b = s.base; poe(s.pano, onda(b[:, 0], b[:, 2], np.sign(b[:, 1] - .001) * .006))
        h = .78; u = .5 + s.q[:, 0] * a * h / s.l; z = .5 + s.q[:, 2] * h; poe(s.f, onda(u, z, -.020)); poe(s.t_, onda(1 - u, z, .020))
