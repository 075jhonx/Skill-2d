"""Efeitos em 3D, no traço das referências: lasca chapada, pedra facetada, fumaça de pincel, clarão e linha de velocidade.
Crie em monta() e chame .anima(t) em quadro(t), DEPOIS de camera(...)."""
from kit import *
from kit import _cam

def _plano(p, a, b): return V(*p) + np.asarray(a)[:, None] * _cam["x"] + np.asarray(b)[:, None] * _cam["y"]  # virado para a câmera
class _Efeito:
    def __init__(s, ini, dura): s.ini, s.dura, s.ps = ini, dura, []
    def forca(s, t, cai=4.): return 0. if t < s.ini else math.exp(-(t - s.ini) * cai)  # para o tremor da câmera
    def anima(s, t):
        on = s.ini <= t < s.ini + s.dura
        for p in s.ps: p.mostra(on)
        if hasattr(s, "luz"): s.luz.hide_render = not on
        if on: s.passo(t - s.ini)
    def _luz(s, pos, c):
        l = bpy.data.lights.new("fogo", "POINT"); l.color = cor(c); l.shadow_soft_size = 0; l.energy = 0; l.cycles.use_multiple_importance_sampling = False
        s.luz = bpy.data.objects.new("fogo", l); s.luz.location = pos; bpy.context.scene.collection.objects.link(s.luz)

class Lascas(_Efeito):
    """Punhado de lascas chapadas de várias cores. modo: 'estouro', 'ar' (flutuando) ou 'cai'."""
    def __init__(s, pos, ini=0., dura=3., n=160, raio=1., cores=("#ffe27a", "#ffb02e", "#f07a1e", "#c9541c", "#fff3c4"), modo="estouro", tam=.05, forca=4., area=(6, 6, 4)):
        super().__init__(ini, dura); s.pos, s.n, s.modo, s.r, s.tam, s.f, s.area = V(*pos), n, modo, raio, tam, forca, area; s.nc = len(cores); R = lambda k: np.array([sorte(i * 3.1 + k * 17) for i in range(n)])
        s.rnd = [R(k) for k in range(8)]; s.idx = [np.arange(k, n, s.nc) for k in range(s.nc)]
        for k, c in zip(s.idx, cores): s.ps.append(Peca((np.zeros((6 * len(k), 3)), [[6 * i + j for j in range(6)] for i in range(len(k))]), chapado(c, 1.1), 0, liso=False, sombra=False))
    def passo(s, u):
        r = s.rnd
        if s.modo == "estouro":
            a = r[0] * 2 * math.pi; e = np.arcsin(r[1] * 1.3 - .3); v = s.f * (.35 + r[2]) ; q = (1 - np.exp(-2.6 * u)) / 2.6
            P = s.pos + np.stack([np.cos(a) * np.cos(e) * v * q, np.sin(a) * np.cos(e) * v * q, np.sin(e) * v * q + .9 * q - 1.1 * u * u * (.4 + r[3])], -1) * s.r; P[:, 2] = np.maximum(P[:, 2], .02); vive = np.clip((s.dura * (.35 + .65 * r[4]) - u) * 4, 0, 1)
        else:
            z = (r[1] + u * (.05 if s.modo == "ar" else -.16) * (.5 + r[2])) % 1; P = s.pos + (np.stack([r[0] + .02 * np.sin(u + r[3] * 9), r[3] + .02 * np.cos(u * .8 + r[0] * 9), z], -1) - V(.5, .5, 0)) * V(*s.area); vive = np.minimum(1, 8 * np.minimum(z, 1 - z))
        t = s.tam * (.45 + 1.1 * r[5]) * vive; g = np.stack([r[6] * 6 + u * (3 + 5 * r[7]), r[7] * 6 + u * 4 * r[6]], -1); h = np.arange(6) * math.pi / 3
        A = np.stack([np.cos(g[:, 0]), np.sin(g[:, 0]) * np.cos(g[:, 1]), np.sin(g[:, 0]) * np.sin(g[:, 1])], -1); B = np.cross(A, np.stack([np.sin(g[:, 1]), np.cos(g[:, 1]), 0 * t + .3], -1)); B /= np.linalg.norm(B, axis=1)[:, None]
        v = P[:, None] + (t[:, None] * np.cos(h) * 1.5)[..., None] * A[:, None] + (t[:, None] * np.sin(h) * .8)[..., None] * B[:, None]
        for p, k in zip(s.ps, s.idx): p.muda(v[k].reshape(-1, 3))

class Explosao(_Efeito):
    """Estouro completo: fumaça de pincel, fogo, pedras, lascas, anel e luz que pinta a cena."""
    def __init__(s, pos, ini, raio=1., dura=2.6, fumaca=("#ffd9a8", "#e8ae94", "#b98aa0"), pedra="#b98a72"):
        super().__init__(ini, dura); s.pos, s.r = V(*pos), raio; ic = esfera(1, n=22, m=32); s.b = []
        for i in range(27):
            quente = i < 7; v = ic[0]; rel = .82 + .20 * np.abs(np.sin(v[:, 0] * 4 + i)) + .16 * np.abs(np.sin(v[:, 1] * 4.5 + 2 * i)) + .14 * np.abs(np.sin(v[:, 2] * 5 + i * 3)); m = v * rel[:, None]
            p = Peca((m, ic[1]), fogo() if quente else tinta(fumaca[i % 3], "pincel", esc=1.2 * raio, brilho=0), 0, sombra=False)
            s.ps.append(p); s.b.append((p, m, quente, [sorte(i * 5 + k) for k in range(5)]))
        s.pd = []
        for i in range(22):
            v, f = esfera(1, n=4, m=5); v = v * (.75 + .5 * np.array([sorte(i * 9 + int(q)) for q in np.arange(len(v))]))[:, None] if False else v * V(.8 + .5 * sorte(i), .7 + .5 * sorte(i + 3), .8 + .4 * sorte(i + 6))
            p = Peca((v, f), tinta(pedra, brilho=0), .5, liso=False); s.ps.append(p); s.pd.append((p, v, [sorte(i * 7 + k) for k in range(6)]))
        s.anel = Peca((np.zeros((96, 3)), grade(2, 48)), luminoso("#ffe6a8"), 0, sombra=False); s.anel.fac(np.r_[np.zeros(48), np.ones(48)]); s.ps.append(s.anel)
        s.lasca = Lascas(pos, ini, dura, 200, raio, tam=.055 * raio); s._luz(s.pos + V(0, -.6, .5) * raio, "#ff9a3a")
    def anima(s, t): super().anima(t); s.lasca.anima(t)
    def passo(s, u):
        cr = 1 - math.exp(-9 * u)
        for p, m, quente, q in s.b:
            a = q[0] * 6.28; k = s.r * cr * (.25 + .55 * q[1]) * (1 if quente else 1.7); some = suave(u, .12 + .15 * q[2], .5 + .2 * q[2]) if quente else suave(u, .7 + .5 * q[2], 1.6 + q[2]); R = s.r * ((.42 if quente else .30) + .24 * q[3]) * cr * (1 - some) * (1 if quente else 1 + .4 * u)
            p.mostra(R > .01); p.muda((m * max(R, .001)) @ Rz(a + u * (.4 + q[4])).T + s.pos + V(math.cos(a) * k, math.sin(a) * k * .8 + (.3 * s.r if not quente else -.1 * s.r), (q[4] * .9 + (.55 * u if not quente else .1)) * s.r))
        for p, m, q in s.pd:
            a = q[0] * 6.28; v = s.r * (1.4 + 2.6 * q[1]); P = s.pos + V(math.cos(a) * v * u, math.sin(a) * v * u, s.r * (2.2 + 3.4 * q[2]) * u - 4.9 * u * u); P[2] = max(P[2], .06)
            p.muda(m * s.r * (.05 + .13 * q[3] ** 2) @ (Rx(u * 9 * q[4]) @ Rz(u * 7 * q[5])).T + P)
        g = np.arange(48) * 2 * math.pi / 48; r = s.r * 3.6 * (1 - math.exp(-5 * u)); s.anel.muda(np.concatenate([_plano(s.pos, r * .93 * np.cos(g), r * .93 * np.sin(g)), _plano(s.pos, r * np.cos(g), r * np.sin(g))])); s.anel.fac(np.r_[np.zeros(48), np.full(48, .9 * (1 - suave(u, .08, .5)))])
        s.luz.data.energy = 260 * s.r ** 2 * math.exp(-3.4 * u)

class Impacto(_Efeito):
    """Soco: ondas de choque, estrela de batida e pedrinhas. Ponha o mesmo intervalo em IMPACTO para o quadro ficar preto e branco."""
    def __init__(s, pos, ini, raio=1., dura=.7):
        super().__init__(ini, dura); s.pos, s.r = V(*pos), raio
        s.an = [Peca((np.zeros((144, 3)), grade(3, 48)), luminoso("#ffffff"), 0, sombra=False) for _ in range(3)]
        s.est = Peca((np.zeros((28, 3)), [list(range(28))]), chapado("#ffffff", 1.2), 1.4, liso=False, sombra=False); s.ps = s.an + [s.est]; s.lasca = Lascas(pos, ini, 1.4, 60, raio, ("#ffffff", "#e8d8c8", "#b8a0a0"), tam=.05 * raio)
    def anima(s, t): super().anima(t); s.lasca.anima(t)
    def passo(s, u):
        g = np.arange(48) * 2 * math.pi / 48; atras = s.pos + _cam["f"] * .5 * s.r
        for i, p in enumerate(s.an):
            r = s.r * (.5 + .55 * i) * (1 + 1.3 * (1 - math.exp(-6 * u))); p.muda(np.concatenate([_plano(atras, r * k * np.cos(g), r * k * np.sin(g)) for k in (.82, .93, 1.)])); p.fac(np.r_[np.zeros(48), np.full(48, .7 * (1 - suave(u, .1, .65))), np.zeros(48)])
        k = np.arange(28); r = s.r * (.75 * math.exp(-u * 7) + .001) * np.where(k % 2, .32, .75 + .5 * np.array([sorte(int(q)) for q in k])); a = k * 2 * math.pi / 28; s.est.mostra(u < .22); s.est.muda(_plano(s.pos - _cam["f"] * .35 * s.r, r * np.cos(a), r * np.sin(a)))

class Coluna(_Efeito):
    """Magia: coluna de luz com borda em zigue-zague, tremendo."""
    def __init__(s, pos, ini, dura=2., alt=9., larg=1.2, c="#ffcf4a"):
        super().__init__(ini, dura); s.pos, s.alt, s.l = V(*pos), alt, larg; f = (np.zeros((48, 3)), grade(2, 24, False))
        s.borda = [Peca(f, luminoso("#ffffff"), 0, sombra=False) for _ in range(2)]; s.meio = Peca((np.zeros((120, 3)), grade(5, 24, False)), luminoso(c), 0, sombra=False); s.ps = s.borda + [s.meio]
        for b in s.borda: b.fac(np.full(48, 1.5))
        s.meio.fac(np.r_[np.zeros(24), np.full(24, .45), np.full(24, 1.5), np.full(24, .45), np.zeros(24)]); s._luz(s.pos + V(0, -1, 1.5), c)
    def passo(s, u):
        q = np.linspace(0, 1, 24); lado = _cam["x"]; ab = estala(u, 0, .25) * (1 - suave(u, s.dura - .3, s.dura)); s8 = int(u * 12); b = []
        for l in (-1, 1): z = np.array([sorte(i * 3 + s8 * 7 + (l > 0) * 50) - .5 for i in range(24)]); b.append(l * s.l * ab * (.35 + .75 * np.sin(math.pi * (.12 + .8 * q)) ** .8) + z * .32 * s.l * ab)
        P = s.pos + V(0, 0, 1) * (q * s.alt)[:, None]; L = lambda o: P + o[:, None] * lado
        for p, o in zip(s.borda, b): p.muda(np.concatenate([L(o - .035), L(o + .035)]))
        s.meio.muda(np.concatenate([L(b[0]), L(b[0] * .5), L(0 * q), L(b[1] * .5), L(b[1])])); s.luz.data.energy = 160 * ab

class Estrela(_Efeito):
    """Brilho de estrela (faísca, joia, poder na mão). Pode seguir um ponto: .pos = ..."""
    def __init__(s, pos, ini, dura=.8, raio=.5, c="#fff0b0"):
        super().__init__(ini, dura); s.pos, s.r = V(*pos), raio; s.h = Peca((np.zeros((33, 3)), [[i, (i + 1) % 32, 32] for i in range(32)]), luminoso(c), 0, sombra=False); s.e = Peca((np.zeros((16, 3)), [list(range(16))]), chapado("#ffffff", 1.4), 0, liso=False, sombra=False); s.h.fac(np.r_[np.zeros(32), 1.6]); s.ps = [s.h, s.e]; s._luz(s.pos, c)
    def passo(s, u):
        k = math.sin(math.pi * lim(u / s.dura)) ** .6 * (1 + .12 * math.sin(u * 50)); a = np.arange(32) * 2 * math.pi / 32; p = s.pos - _cam["f"] * .1; R = s.r * k
        s.h.muda(np.concatenate([_plano(p, 1.4 * R * np.cos(a), 1.4 * R * np.sin(a)), [p]])); i = np.arange(16); r = R * np.where(i % 2, .10, np.where(i % 4 == 0, 1.1, .55)); a = i * math.pi / 8 + .2 * u; s.e.muda(_plano(p - _cam["f"] * .02, r * np.cos(a), r * np.sin(a))); s.luz.location = p; s.luz.data.energy = 60 * k * s.r

class Velocidade(_Efeito):
    """Linhas de velocidade nas bordas do quadro."""
    def __init__(s, ini, dura=.6, n=46, c="#fff6e4"):
        super().__init__(ini, dura); s.n = n; s.p = Peca((np.zeros((3 * n, 3)), [[3 * i, 3 * i + 1, 3 * i + 2] for i in range(n)]), chapado(c, 1.1), 0, liso=False, sombra=False); s.ps = [s.p]
    def passo(s, u):
        z = 1.; ah = z * _cam["alt"] / 2; aw = ah * (9 / 16 if bpy.context.scene.render.resolution_y > bpy.context.scene.render.resolution_x else 16 / 9); q = int(u * 15); v = []; c = _cam["pos"] + _cam["f"] * z
        for i in range(s.n):
            a = (i + sorte(i + q * 31)) * 2 * math.pi / s.n; r0 = .62 + .35 * sorte(i * 3 + q * 7); d = .006 + .012 * sorte(i + q); P = lambda r, g: (r * aw * 1.5 * math.cos(g), r * ah * 1.5 * math.sin(g)); v += [P(r0, a), P(1.3, a - d), P(1.3, a + d)]
        v = np.array(v); s.p.muda(_plano(c, v[:, 0], v[:, 1]))

class Grito(_Efeito):
    """Palavra que estoura na tela (KRASH, contagem, número de poder). x, y de -1 a 1; tam em fração da altura do quadro.
    Medido no vídeo 2: entra em 3 quadros passando do ponto, segura 0,9 s com um risco de raios no começo e sai subindo."""
    def __init__(s, txt, x, y, ini, dura=1., tam=.16, c="#ff5a4a", borda="#fff6ea", fundo="#3a1420", giro=.10, raios=True):
        import os
        super().__init__(ini, dura); s.x, s.y, s.t, s.g = x, y, tam, giro; s.cam = []
        fonte = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf") if os.path.exists(f)), None)
        def malha(off):
            k = bpy.data.curves.new("g", "FONT"); k.body = txt; k.shear = .22; k.offset = off; k.align_x = "CENTER"; k.align_y = "CENTER"; k.resolution_u = 4; k.space_character = 1.06
            if fonte: k.font = bpy.data.fonts.load(fonte, check_existing=True)
            o = bpy.data.objects.new("g", k); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
            return np.array([q.co[:2] for q in m.vertices]), [list(p.vertices) for p in m.polygons]
        for off, c2, dx, dy, z in ((.10, fundo, .05, -.07, .0), (.10, fundo, 0, 0, .001), (.055, borda, 0, 0, .002), (0., c, 0, 0, .003)):
            v, f = malha(off); p = Peca((np.zeros((len(v), 3)), f), chapado(c2, 1.05), 0, liso=False, sombra=False); s.ps.append(p); s.cam.append((v + V(dx, dy), z))
        s.larg = np.ptp(s.cam[0][0][:, 0]); s.r = Peca((np.zeros((60, 3)), [[3 * i, 3 * i + 1, 3 * i + 2] for i in range(20)]), chapado(fundo), 0, liso=False, sombra=False) if raios else None
        if s.r: s.ps.append(s.r)
    def passo(s, u):
        k = estala(u, 0, .12); fim = suave(u, s.dura - .13, s.dura); D = 1.2; H = D * _cam["alt"]; r = bpy.context.scene.render; asp = r.resolution_x / r.resolution_y
        T = min(s.t, asp * .9 / s.larg) * H * max(k, .01) * (1 - .9 * fim); cx, cy = s.x * H * asp / 2, (s.y + .15 * fim) * H / 2; co, se = math.cos(s.g), math.sin(s.g); base = _cam["pos"] + _cam["f"] * D
        for (v, z), p in zip(s.cam, s.ps): p.muda(_plano(base - _cam["f"] * z, cx + T * (v[:, 0] * co - v[:, 1] * se), cy + T * (v[:, 0] * se + v[:, 1] * co)))
        if s.r:
            s.r.mostra(u < .28); a = (np.arange(20) + .3) * 2 * math.pi / 20; q = min(1, u / .28); w, h = s.larg * .62, .85; pt = lambda rr, da: np.stack([cx + T * rr * w * np.cos(a + da), cy + T * rr * h * np.sin(a + da)], -1)
            m = np.stack([pt(1.15 + .35 * q, 0), pt(1.9, -.02 * (1 - q)), pt(1.9, .02 * (1 - q))], 1).reshape(-1, 2); s.r.muda(_plano(base + _cam["f"] * .001, m[:, 0], m[:, 1]))
