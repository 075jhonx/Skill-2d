"""Mar, barco, serpente gigante, chuva e raio."""
from kit import *
from kit import _cam, _mats
import escultura as E3

class Mar:
    """Mar até o horizonte. anima(t, forca, calmo): forca = altura das ondas; calmo = raio, em volta de 'centro', onde ele já virou espelho."""
    def __init__(s, centro=(0, 0), fundo="#0d3550", meio="#1c6a80", claro="#5fb3ba", espuma="#eefaf6", calmo=("#2a86b8", "#8fd4e0"), perto=-14., longe=420.):
        s.c = V(*centro); n, m = 190, 150; y = perto + (np.geomspace(1, 1 + (longe - perto) / 6, n) - 1) * 6; y = np.r_[np.linspace(perto, 16, 110), 16 + (np.geomspace(1, (longe - 16) / 5 + 1, n - 109)[1:] - 1) * 5]
        u = np.linspace(-1, 1, m); s.Y = np.broadcast_to(y[:, None], (n, m)); s.X = u[None] * (14 + np.maximum(0, y - perto)[:, None] * 1.5); s.n, s.m = n, m
        k = bpy.data.materials.new("mar"); k.use_nodes = True; k.cycles.emission_sampling = "NONE"; N = Nos(k.node_tree); A = lambda q: N("Attribute", "Fac", attribute_name=q); sm = lambda v, a, b: N("MapRange", interpolation_type="SMOOTHSTEP", ent={0: v, 1: a, 2: b})
        nor = N("NewGeometry", "Normal"); p = N("NewGeometry", "Position"); luz = N("VectorMath", "Value", operation="DOT_PRODUCT", ent={0: nor, 1: tuple(SOL)}); alt = A("alt"); cal = A("cal")
        des = N.conta("MULTIPLY", N.conta("SUBTRACT", N("TexNoise", ent={"Vector": p, "Scale": .9, "Detail": 3.}), .5), .5)
        c = N.mistura(sm(N.conta("ADD", alt, des), .30, .36), fundo, meio); c = N.mistura(sm(N.conta("ADD", alt, des), .68, .74), c, claro)
        N("TexVoronoi", feature="DISTANCE_TO_EDGE", ent={"Vector": N("VectorMath", operation="MULTIPLY", ent={0: p, 1: (.42, .30, .0)}), "Scale": 1.}); veia = N.n.outputs["Distance"]
        c = N.mistura(N.conta("MULTIPLY", sm(veia, .050, .030), N.conta("MULTIPLY", sm(alt, .35, .8), .55)), c, claro)
        N("CameraData"); dist = N.n.outputs["View Distance"]
        liso = N.mistura(sm(dist, 6., 120.), calmo[0], calmo[1]); c = N.mistura(cal, c, liso)
        esp = N.conta("ADD", A("esp"), N.conta("MULTIPLY", N.conta("SUBTRACT", N("TexNoise", ent={"Vector": p, "Scale": 2.6, "Detail": 5., "Roughness": .65}), .5), 1.1)); c = N.mistura(sm(esp, .52, .58), c, espuma)
        em = N("Emission", ent={0: c}); fr = N("LayerWeight", 1, ent={0: .5}); esp_ = N("BsdfAnisotropic", ent={"Color": (.95, .98, 1.), "Roughness": .03})
        k_ = N.conta("MULTIPLY", N.conta("ADD", N.conta("MULTIPLY", cal, .55), .12), sm(fr, .55, .97)); N("OutputMaterial", ent={0: N("MixShader", ent={0: k_, 1: em, 2: esp_})})
        s.p = Peca((np.stack([s.X, s.Y, 0 * s.X], -1).reshape(-1, 3), grade(n, m, False)), k, 0, sombra=False)
    def _h(s, x, y, t):
        f = 0.; r = np.hypot(x, y)
        for i, (l, a, d, v) in enumerate(((17., 1., .35, 1.0), (11., .62, -.5, 1.25), (6.3, .34, .9, 1.6), (3.7, .17, -1.2, 2.1), (2.1, .08, .2, 2.8))):
            k = 2 * math.pi / l; q = np.sin((x * math.sin(d) - y * math.cos(d)) * k + t * v * 1.6 + i * 2.1); f = f + a * (1.3 * ((q + 1) / 2) ** 1.7 - .55)  # crista fina, vale largo
        return f
    def anima(s, t, forca=1., calmo=0., pontos=()):
        """pontos: [(x, y, raio, força)] onde a água espuma, como em volta da serpente."""
        r = np.hypot(s.X - s.c[0], s.Y - s.c[1]); cal = np.clip((calmo - r) / (1.5 + calmo * .06), 0, 1) if calmo > 0 else 0 * r; perto = 1 - .72 * np.exp(-(r / 3.2) ** 2)
        h0 = s._h(s.X, s.Y, t); h = h0 * forca * (1 - cal) * perto; aro = np.exp(-((r - calmo) / (1.1 + calmo * .035)) ** 2) * (calmo > .1); h = h + aro * min(3.2, .8 + calmo * .03) * (calmo < 300)
        esp = np.clip((h0 - .72) * .62, 0, .62) * (1 - cal) * min(1, forca) + aro * 1.2
        for x, y, R, f in pontos: esp = esp + f * np.exp(-((np.hypot(s.X - x, s.Y - y) - R) / (R * .28)) ** 2)
        h = h + .02 * np.sin(r * 2.2 - t * 5) * np.exp(-r / 5) * cal
        s.p.muda(np.stack([s.X, s.Y, h], -1).reshape(-1, 3)); s.p.fac(np.clip((h0 + 1.4) / 3.6, 0, 1).ravel(), "alt"); s.p.fac(cal.ravel(), "cal"); s.p.fac(esp.ravel(), "esp")
    def altura(s, x, y, t, forca=1., calmo=0.): return float(s._h(np.array(x), np.array(y), t)) * forca * .28 * (1 - lim(calmo / 3))

class Barco:
    """Barquinho de tábuas, ao longo de x, com vara de pesca. mexe(pos, giro, tomba)."""
    def __init__(s, c="#a8683a", comp=3.2, larg=1.55):
        q = np.linspace(-1, 1, 25); a = np.linspace(-1, 1, 15); W = larg / 2 * np.sqrt(np.clip(1 - np.abs(q) ** 2.6, 0, 1)) + .015; Q = lambda k, f: np.stack([q[:, None] * comp / 2 * k + 0 * a[None], W[:, None] * k * np.sign(a)[None] * np.abs(a[None]) ** .8, f + (.52 + .34 * np.abs(q[:, None]) ** 3) * np.abs(a[None]) ** 2.4 + .16 * np.abs(q[:, None]) ** 3], -1)
        ext, dent = Q(1., -.12), Q(.95, -.05); g = grade(25, 15, False); uv = np.stack(np.broadcast_arrays(a[None] * 1.4, q[:, None] * 1.6), -1).reshape(-1, 2); mat = tinta(c, "madeira", eixo="uv", esc=.55, brilho=0)
        s.ps = []; add = lambda m, k, peso=.8, **kw: s.ps.append((Peca(m, k, peso, **kw), np.asarray(m[0], float)))
        add((ext.reshape(-1, 3), g), mat, uv=uv); add((dent.reshape(-1, 3), [f[::-1] for f in g]), tinta("#7d4a28", "madeira", eixo="uv", esc=.55, brilho=0), 0, uv=uv)
        b = lambda j: tubo(ext[:, j] + V(0, 0, .01), .035, 8, 2); add(junta([b(0), b(-1)]), tinta("#c98a50", brilho=0)); add(junta([caixa(x, 0, .27, .26, larg * .86, .05, .015) for x in (-.05, .95)]), tinta("#c98a50", "madeira", brilho=0))
        add(junta([tubo(ext[i] * V(1, 1.012, 1) , .018, 6, 1) for i in (4, 8, 12, 16, 20)]), tinta("#8a5430", brilho=0), .5)
    def mexe(s, pos, giro=0., tomba=0.):
        R = Rz(giro) @ Rx(tomba); s.R, s.pos = R, V(*pos)
        for p, v in s.ps: p.muda(v @ R.T + s.pos)
class Vara:
    def __init__(s): a = tubo([(0, 0, i * .1) for i in range(12)], .02, 6, 1); s.a = Peca(a, tinta("#6a4326", brilho=0), .5); s.b = Peca(tubo([(0, 0, i * .1) for i in range(14)], .006, 4, 1), chapado("#f4f4ee"), 0); s.c = Peca(esfera(.07, n=8, m=10), tinta("#e0402c", brilho=0), .5)
    def mexe(s, mao, ponta, boia, folga=.3):
        q = np.linspace(0, 1, 12)[:, None]; mao, ponta, boia = V(*mao), V(*ponta), V(*boia); s.a.muda(tubo(mao + (ponta - mao) * q - V(0, 0, .16) * q ** 3, np.linspace(.022, .009, 12), 6, 1)[0]); q = np.linspace(0, 1, 14)[:, None]; p = ponta - V(0, 0, .16)
        s.b.muda(tubo(p + (boia - p) * q - V(0, 0, folga) * 4 * q * (1 - q), .006, 4, 1)[0]); s.c.muda(esfera(.07, n=8, m=10)[0] + boia)

class Serpente:
    """Serpente do mar. corpo(C, g): C é a linha do corpo (da água até a nuca); rabo=1 afina o começo. cabeca(pos, frente, boca). Tudo escala com g."""
    def __init__(s, pele="#1f7a72", pele2="#2f9c86", barriga="#e8d9a0", crista="#d8503c", olho="#ffd83a"):
        s.n, s.m = 90, 26; (v, f), uv = E3.malha_tecido(s.n, s.m, 26.); uv = uv * V(8, 1); s.corpo_ = Peca((v, f), tinta(pele, "telha", pele2, eixo="uv", esc=1.6, brilho=.35), 1.2, uv=uv)
        (v, f), uv = E3.malha_tecido(s.n, 14, 20.); s.bar = Peca((v, f), tinta(barriga, brilho=0), .5); s.anel = Peca(junta([tubo([(0, 0, 0), (0, 0, 1), (0, 0, 2)], .1, 6, 1)] * 26), tinta(tuple(q * .72 for q in cor(barriga)), brilho=0), 0)
        s.nc = 24; s.cr = Peca((np.zeros((s.nc * 6, 3)), sum([[[i * 6, i * 6 + 1, i * 6 + 2], [i * 6 + 5, i * 6 + 4, i * 6 + 3], [i * 6, i * 6 + 3, i * 6 + 4, i * 6 + 1], [i * 6 + 1, i * 6 + 4, i * 6 + 5, i * 6 + 2]] for i in range(s.nc)], [])), tinta(crista, brilho=0), 1., liso=False)
        e = lambda E, T, R=np.eye(3): move(esfera(1, E, 14, 22), R, T); L = (-1, 1)  # cabeça: frente em -y
        cran = E3.funde([e((.62, .72, .50), (0, .10, .12)), e((.46, .78, .30), (0, -.75, .06)), e((.34, .34, .24), (0, -1.38, .05))] + [e((.20, .34, .16), (l * .36, -.30, .44), Rz(-l * .25)) for l in L] + [e((.13, .15, .11), (l * .17, -1.50, .22)) for l in L] + [e((.26, .40, .30), (l * .46, .18, -.10)) for l in L], .035, 4)
        mand = E3.funde([e((.42, .80, .16), (0, -.62, -.10)), e((.30, .30, .13), (0, -1.28, -.08)), e((.44, .36, .22), (0, .05, -.04))], .035, 4); dente = lambda x, y, z, h: torno([(.055 * h * 2.6, 0), (.045 * h * 2.6, h * .5), (0, h)], 7)
        chi = [move(tubo([(l * .36, .32, .46), (l * .56, .80, .82), (l * .50, 1.35, .98)], [.13, .09, .012], 10, 2)) for l in L] + [tubo([(l * .56, .30, .10), (l * .92, .66, .22), (l * 1.10, 1.02, .16)], [.09, .06, .01], 8, 2) for l in L]
        ys = np.linspace(-1.42, -.35, 7); d1 = junta([move(dente(0, 0, 0, .30 if i == 1 else .17), np.diag([1., 1., -1.]) @ np.eye(3), (l * (.17 + .17 * (y + 1.42)), y, -.06)) for l in L for i, y in enumerate(ys)]); d2 = junta([move(dente(0, 0, 0, .24 if i == 0 else .14), T=(l * (.15 + .17 * (y + 1.35)), y + .06, .0)) for l in L for i, y in enumerate(ys)])
        bar = [e((.50, .40, .05), (l * .62, .42, .02), Rz(l * .5) @ Ry(l * .9)) for l in L]
        T = lambda c, **k: tinta(c, brilho=k.pop("b", .3), tons=True); mk = lambda m, c, p=1., **k: (Peca(m, c if not isinstance(c, str) else T(c), p, **k), np.asarray(m[0], float))
        s.cima = [mk(cran, pele), mk(junta(chi), "#e8dcb8"), mk((d1[0], [f[::-1] for f in d1[1]]), "#fff8e4", .5), mk(junta([e((.17, .15, .13), (l * .43, -.50, .33), Rz(-l * .5)) for l in L]), chapado(olho, 1.3), .8), mk(junta([e((.035, .06, .115), (l * .50, -.605, .335), Rz(-l * .5)) for l in L]), chapado("#1a0c12"), 0), mk(junta(bar), crista, .8), mk(e((.33, .95, .10), (0, -.55, -.07)), chapado("#5a1020"), 0)]
        s.baixo = [mk(mand, barriga), mk(d2, "#fff8e4", .5), mk(junta([e((.20, .62, .06), (0, -.62, .06))]), chapado("#d8405a"), .4)]
    def corpo(s, C, g=3., fim=.62, rabo=0.):
        C = np.asarray(C, float); perf = lambda q: g * np.interp(q, [0, .55, .9, 1], [1., .92, .66, fim]) * (1 - rabo * (1 - np.clip(np.asarray(q) / .62, .02, 1) ** .8)); s.corpo_.muda(E3.tecido(C, lambda q, a: perf(q) + 0 * a, s.n, s.m))
        c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; at = lambda q: np.stack([np.interp(np.asarray(q) * c[-1], c, C[:, k]) for k in range(3)], -1); q = np.linspace(0, 1, 60); P = at(q); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        lado = np.cross(T, V(0, 0, 1) if abs(T[30][2]) < .9 else V(1, 0, 0)); X = V(1, 0, 0); F = np.cross(X[None], T); F *= -np.sign(F[:, 1] + 1e-6)[:, None]; F /= np.linalg.norm(F, axis=1)[:, None] + 1e-9  # F: para a frente (-y)
        s.bar.muda(E3.tecido(P + F * perf(q)[:, None] * .36, lambda q_, a: perf(q_) * .72 + 0 * a, s.n, 14)); f = lambda q_: np.stack([np.interp(q_, q, F[:, k]) for k in range(3)], -1); fr = []
        for i in range(26):
            k = (i + .5) / 26; o, r, n = at([k])[0], float(perf(k)), unit(f(k)); a = np.array([-.75, 0, .75]); fr.append(tubo(o + n * r * .36 + r * .735 * (np.sin(a)[:, None] * X + np.cos(a)[:, None] * n), .035 * r, 6, 1)[0])
        s.anel.muda(np.concatenate(fr)); v = []
        for i in range(s.nc):
            k0, k1 = (i + .15) / s.nc, (i + .95) / s.nc; o0, o1, r, n = at([k0])[0], at([k1])[0], float(perf((k0 + k1) / 2)), unit(f((k0 + k1) / 2)); top = (o0 + o1 * 1.6) / 2.6 - n * r * (1.75 + .25 * math.sin(i * 1.9)); w = X * r * .06; tri = [o0 - n * r * .9, top, o1 - n * r * .9]; v += [q_ - w for q_ in tri] + [q_ + w for q_ in tri]
        s.cr.muda(np.array(v))
    def cabeca(s, pos, frente, boca=.3, g=3., rola=0.):
        y = -unit(V(*frente)); x = np.cross(y, V(0, 0, 1)); x = unit(x) if np.linalg.norm(x) > .05 else V(1, 0, 0); z = np.cross(x, y); R = np.stack([x, y, z], -1) @ Ry(rola); pos = V(*pos); up, dn = Rx(-boca * .35), Rx(boca * .75)
        for p, v in s.cima: p.muda(g * v @ (R @ up).T + pos)
        for p, v in s.baixo: p.muda(g * (v + V(0, 0, -.10)) @ (R @ dn).T + pos)
    def mostra(s, sim):
        for p in [s.corpo_, s.bar, s.anel, s.cr] + [q[0] for q in s.cima + s.baixo]: p.mostra(sim)

class Chuva:
    """Riscos de chuva na frente da câmera. forca de 0 a 1."""
    def __init__(s, n=150, c="#cfe6f2"): s.n = n; s.p = Peca((np.zeros((4 * n, 3)), [[4 * i + j for j in range(4)] for i in range(n)]), macio(c), 0, liso=False, sombra=False)
    def anima(s, t, forca=1.):
        s.p.mostra(forca > .02); q = int(t * 24); R = lambda k: np.array([sorte(i * 1.7 + k * 31 + q * 13.7) for i in range(s.n)]); z = 2. + 9 * R(1); ah = z * _cam["alt"] / 2; aw = ah * bpy.context.scene.render.resolution_x / bpy.context.scene.render.resolution_y; x, y, L = (R(2) * 2 - 1) * aw * 1.1, (R(3) * 2 - 1) * ah * 1.1, ah * (.10 + .16 * R(4)); w = .0016 * z
        P = lambda a, b: _cam["pos"] + _cam["f"] * z[:, None] + a[:, None] * _cam["x"] + b[:, None] * _cam["y"]; s.p.muda(np.stack([P(x - w, y), P(x + w, y), P(x + w - L * .22, y - L), P(x - w - L * .22, y - L)], 1).reshape(-1, 3)); s.p.fac(np.tile([.0, .0, .55 * forca, .55 * forca], s.n))
class Raio:
    """Raio no céu. quando: lista de instantes. anima devolve o clarão (0 a 1), para passar ao céu."""
    def __init__(s, quando, pos=((-60, 150),), alt=95.): s.q, s.pos, s.alt = quando, pos, alt; s.b = Peca((np.zeros((2 * 26, 3)), grade(2, 26, False)), chapado("#f4fbff", 1.5), 0, sombra=False); s.g = Peca((np.zeros((3 * 26, 3)), grade(3, 26, False)), luminoso("#9fd0ff"), 0, sombra=False); s.g.fac(np.r_[np.zeros(26), np.full(26, .8), np.zeros(26)])
    def anima(s, t):
        u, i = min(((t - q, i) for i, q in enumerate(s.q) if t >= q), default=(9, 0)); on = u < .22 and not .07 < u < .10; s.b.mostra(on); s.g.mostra(on)
        if on:
            x, y = s.pos[i % len(s.pos)]; k = np.linspace(0, 1, 26); z = np.array([sorte(j * 3.3 + i * 17) - .5 for j in range(26)]); X = x + np.cumsum(z) * 5; P = np.stack([X, np.full(26, y), s.alt * (1 - k)], -1); l = _cam["x"]; w = (1 - .6 * k)[:, None]; s.b.muda(np.concatenate([P - l * .55 * w, P + l * .55 * w])); s.g.muda(np.concatenate([P - l * 5 * w, P, P + l * 5 * w]))
        return math.exp(-u * 9) * (0 if .07 < u < .10 else 1)
