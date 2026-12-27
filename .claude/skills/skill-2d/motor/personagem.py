"""Personagem montável: cada vídeo escolhe pele, cabelo, roupa e acessórios. Ele não é fixo."""
from kit import *
import escultura as E3

# lid: abertura do olho; la: inclinação da pálpebra (+ brava); bz, ba, bc: sobrancelha (altura, inclinação, arco)
# pup: tamanho da pupila; k: curva da boca (+ sorri); mw: largura; o: abertura; rub: rubor; gota/lagr: suor e lágrima; zz: boca em zigue-zague; tens: riscos de tensão na testa
_N = dict(lid=.95, la=0., bz=0., ba=0., bc=.05, pup=1., k=.25, mw=1., o=0., rub=0., gota=0., lagr=0., incl=0., cab=0., zz=0., tens=0.)
EMOCOES = {n: {**_N, **e} for n, e in {
    "neutro": {},
    "raiva": dict(lid=.68, la=.5, bz=-.07, ba=.55, bc=-.02, pup=.85, k=-.8, rub=.55, incl=.1, cab=.1),
    "furia": dict(lid=.6, la=.6, bz=-.08, ba=.6, bc=0., pup=.55, k=-.2, mw=.8, incl=.12, cab=.18, tens=1.),
    "alegria": dict(lid=1., bz=.08, bc=.09, pup=1.15, k=1., mw=1.25, o=.35, rub=.15, incl=-.05, cab=-.08),
    "feliz_fechado": dict(lid=0., bz=.06, bc=.09, k=1., mw=1.2, rub=.2, cab=-.05),
    "tristeza": dict(lid=.8, la=-.3, bz=.05, ba=-.5, pup=1.15, k=-.2, mw=.8, lagr=1., incl=.08, cab=.2, zz=1.),
    "medo": dict(lid=1.12, bz=.14, ba=-.35, pup=.5, k=-.5, o=.2, mw=1.1, gota=1., incl=-.12, cab=-.05),
    "choque": dict(lid=1.2, bz=.2, bc=.1, pup=.42, k=0., mw=.8, o=.9, incl=-.16, cab=-.12),
    "esforco": dict(lid=.42, la=.35, bz=-.05, ba=.45, k=-.2, mw=1.1, o=.22, rub=.6, gota=1., cab=.10),
    "deboche": dict(lid=.5, bz=.02, bc=.06, k=.8, mw=.9, cab=-.06, incl=-.04),
    "tedio": dict(lid=.42, bz=-.03, bc=0., k=-.15, mw=.9, cab=.05),
}.items()}

# mão: (para fora, para frente, altura) e quanto os dedos abrem
POSES = {
    "solto": ((.31, .05, .49, .3),) * 2, "cintura": ((.30, .10, .74, .1),) * 2, "alto": ((.74, .10, 1.72, 1.),) * 2,
    "abre": ((.74, .28, 1.02, 1.),) * 2, "cruza": ((-.06, .36, .98, .3), (-.06, .40, .88, .3)),
    "medo": ((.17, .52, 1.12, .7),) * 2, "aponta": ((.30, .76, 1.18, -1.), (.31, .05, .49, .3)),
    "soco": ((.06, .86, 1.46, 0.), (.40, -.1, .92, 0.)), "guarda": ((.24, .50, 1.06, 0.), (.20, .56, 1.02, 0.)),
    "carrega": ((.10, .40, .62, .1),) * 2, "segura": ((.16, .50, .60, .1),) * 2, "sobe": ((.34, .05, 1.78, 1.),) * 2, "pesca": ((.20, .42, .78, .1), (.10, .40, .74, .1)), "acena": ((.72, .16, 1.55, 1.), (.31, .05, .49, .3)),
}
# proporções medidas nos vídeos, para uma altura de 2,24. cab: escala da cabeça; hz: altura do quadril; tl: tronco; br: ombro ao pulso
CORPOS = {
    "jovem":   dict(cab=.60, hz=.90, tl=.66, br=.66, pe=.13),   # cabeça 29%, tronco 30%, perna 40%
    "heroi":   dict(cab=.70, hz=.80, tl=.70, br=.52, pe=.17),   # cabeça 33%, tronco 27%, perna 40%: medido na foto que o usuário marcou
    "cartum":  dict(cab=.76, hz=.74, tl=.64, br=.58, pe=.13),   # cabeça 36%, tronco 32%, perna 32%
    "rapaz":   dict(cab=.62, hz=.93, tl=.68, br=.60, pe=.15),   # cabeça 28%, perna 41%: adolescente, como no vídeo da academia
    "chibi":   dict(cab=.84, hz=.47, tl=.65, br=.40, pe=.215),  # folha do usuário, com a cabeça menor a pedido dele
}
NO, NL = 41, 24  # pontos do contorno do olho e das linhas

def _trans(chaves, t, d, tab, passa=True):
    """Valor atual de uma linha do tempo [(instante, nome)], com troca rápida que passa do ponto."""
    ant, atual, ini = chaves[0][1], chaves[0][1], -9
    for q, n in chaves:
        if t >= q: ant, atual, ini = atual, n, q
    return tab[ant], tab[atual], (estala(t, ini, d) if passa else suave(t, ini, ini + d)), t - ini

class Personagem:
    def __init__(s, nome, pele="#f3c39a", cabelo="curto", cor_cabelo="#4a2618", roupa="#2f8f86", gola=None, manga=1., calca="#2f2f48",
                 sapato="#f4efe6", iris="#7a4426", chapeu=None, cor_chapeu="#8a5a34", colete=None, cinto=None, saia=None, capa=None,
                 bigode=None, barba=None, orelha="redonda", velho=False, tam=1., largo=1., detalhe=True, mao=None,
                 iris2=None, corado=False, estampa=None, cor_estampa="#f6cf1c", moletom=False, sola=None, cadarco=None, olho=1., tipo_olho=None, corpo=None, forma=(.56, .53, .54), grosso=1., bochecha=0., cor_sob=None, rosto=None, avental=None, pedra=None, venda=None):
        """barba: True (cheia), "cavanhaque" ou uma cor. estampa: texto no peito. moletom: capuz caído, cordão e barra. iris2: cor de baixo da íris.
        forma: raios da cabeça; bochecha: 0 é bola; 1 é crânio com têmpora, maçã, queixo, nuca e nariz; rosto: ajustes de cx, w, h, by (olho), pr (íris), my (boca), sz (sobrancelha).
        avental: cor do avental de couro; pedra: cor da pedra pendurada no pescoço."""
        s.nome, s.tam, s.largo, s.detalhe, s.cap = nome, tam, largo, detalhe, capa
        s.sem = sum(map(ord, nome)); s.tem, s.mao_em = {}, {}  # mao_em: onde cada mão está, para prender objeto
        s.R = V(*forma); s.C = CORPOS[corpo or EST["corpo"]]; est = tipo_olho or EST["olho"]
        s.boch = bochecha; s.f = rosto or {}; s.gr = grosso; s.tpele = tinta(pele, unico=True, brilho=0, tons=True); s.cpele = V(*cor(pele))
        T = lambda c, **k: tinta(c, brilho=0, tons=True, **k); Tp = lambda c: tinta(c, "pano", brilho=0, tons=True) if detalhe else T(c)
        s.pc = {}
        def P(n, malha, mat, peso=1., **k): s.pc[n] = (Peca(malha, mat, peso, **k), np.asarray(malha[0], float))
        P("cabeca", s._casca(), s.tpele)
        if orelha:
            o3 = [[move(q, Rz(-l * .55), s._sup(l * 1.60, s.f.get("oz", -.14), 1.02)) for q in E3.orelha(l)] for l in (-1, 1)]; m = [q[0] for q in o3] if orelha == "redonda" else \
                [move(tubo([(l * .5, 0, -.04), (l * .68, .10, .06), (l * .86, .2, .22)], [.12, .08, .012], chato=.5)) for l in (-1, 1)]
            P("orelha", junta(m), s.tpele)
            if orelha == "redonda": P("miolo", junta([q[1] for q in o3]), tinta(tuple(s.cpele * V(.95, .74, .68)), brilho=0), 0)
        s.coberto = chapeu in ("aba", "palha", "bone", "capuz", "lenco"); s._cabelo(P, cabelo, cor_cabelo, est)
        if chapeu: s._chapeu(P, chapeu, cor_chapeu)
        s.corado = corado; s.gr = grosso; s.olho = olho; s.iris2 = iris2 or tuple(x * .4 + .6 * y for x, y in zip(cor("#ffd9b8"), cor(iris))); s.csob = cor_cabelo
        if barba == "cavanhaque":
            fio = [s._mecha(a, -1.00 + .10 * (a / .36) ** 2 + .05 * R3, a * (1.10 + .35 * R3), -1.10 + .12 * (a / .36) ** 2 - .17 * (1 - (a / .36) ** 2) - .13 * R3, .0040, 1.025 + .05 * R3, .015) for a, R3 in ((q, sorte(k * 3.3)) for k, q in enumerate(np.linspace(-.36, .36, 52)))]
            P("barba", junta(fio + [s._mecha(a * .6, -.845 - .5 * abs(a), a * 1.1, -1.03, .004, 1.03) for a in np.linspace(-.055, .055, 11)]), chapado(cor_cabelo), 0); barba = None
        cc = barba if isinstance(barba, str) else cor_cabelo
        if bigode: P("bigode", junta([s._mecha(l * .01, -.50 - .16 * bool(s.f), l * .42, -.60 - .15 * bool(s.f), .070, 1.07) for l in (-1, 1)]), tinta(bigode if isinstance(bigode, str) else cor_cabelo))
        if barba: P("barba", junta([s._mecha(a, (-.42 - .1 * math.cos(a)) if not s.f else -.98 + .62 * (abs(a) / 1.25) ** 1.6, a * .9, -1.18, .11, 1.10, .16) for a in np.linspace(-1.25, 1.25, 11)]), tinta(cc))
        # corpo: tubos refeitos a cada quadro
        tb = tubo([(0, 0, i * .1) for i in range(9)], .1, 20); s.colete = colete; s.esc = detalhe
        if s.esc:
            m, uv = E3.malha_tecido(); s.ft, s.fm, s.fc3 = E3.tronco(s.sem, largo, moletom), {l: E3.manga(s.sem + i * 50, grosso) for i, l in enumerate("de")}, {l: E3.calca(s.sem + i * 70, grosso) for i, l in enumerate("de")}
            P("tronco", m, Tp(roupa), uv=uv)
        else: P("tronco", tb, T(roupa))
        if not saia: P("quadril", tb, T(calca))
        if colete: P("colete", tb, T(colete))
        br = tubo([(0, 0, i * .1) for i in range(9)], .1)
        s.manga = manga
        for l in "de":
            lado = 1 if l == "d" else -1; cheia = s.esc and manga >= .9; tm = T(mao) if mao else s.tpele
            P("braco" + l, m if cheia else br, s.tpele if manga < .15 else Tp(roupa) if cheia else T(roupa), **(dict(uv=uv) if cheia else {})); P("ante" + l, br, s.tpele)
            if not s.esc: P("perna" + l, br, T(calca)); P("mao" + l, s._mao(1., 1), tm); P("pe" + l, move(esfera(.15, (.9, 1.35, .75), 12, 18), T=(0, -.06, .10)), T(sapato)); continue
            P("perna" + l, m, Tp(calca), uv=uv)
            for q in ("aberta", "solta", "punho", "aponta"): P("mao" + l + q, E3.mao(q, lado), tm, .75)
            corpo_, sola_, bico_, cad_ = [(q[0] * V(1.24, 1.14, 1.12), q[1]) for q in E3.tenis()]; ts = T(sapato); P("pe" + l, corpo_, ts); P("bico" + l, bico_, ts, .5); P("sola" + l, sola_, T(sola or ("#e2745a" if sapato == "#f4efe6" else "#3a2520")))
            if cadarco: P("cad" + l, cad_, T(cadarco), .5)
        if moletom:
            g3, b3 = E3.capuz(); P("capuzc", g3, T(roupa)); P("capuzb", b3, T(roupa))
            z = np.linspace(0, 1, 9)[:, None]; X = np.linspace(-1, 1, 15)[None] * (.185 - .070 * np.clip(z - .25, 0, 1) / .75); P("bolso", E3.placa(X, .152 + .125 * z + 0 * X, lambda x, z: s._frente(x, z, 0.)), T(roupa), .7)
            P("cordao", junta([tubo([(l * .080, 0, .50), (l * .088, 0, .44), (l * .082, 0, .345)], .0095, 8, 2) for l in (-1, 1)] + [tubo([(l * .082, 0, .345), (l * .082, 0, .305)], .0145, 8, 2) for l in (-1, 1)]), T(tuple(x * .6 for x in cor(roupa))), .5)
        if avental:  # do peito ao joelho, solto da perna embaixo
            z = np.linspace(-.50, .37, 22)[:, None]; X = np.linspace(-1, 1, 17)[None] * (.175 - .070 * np.clip((z - .16) / .21, 0, 1)); frente = lambda x, z: s._frente(x, np.maximum(z, .14), .018) - .05 * np.clip(.14 - z, 0, 1) + .010 * np.sin(x * 38) * np.clip(.10 - z, 0, .3) / .3
            P("avental", E3.placa(X, z + 0 * X, frente, .006), Tp(avental)); al = lambda l: tubo([(l * .100, float(s._frente(l * .1, .36, .02)), .36), (l * .125, float(s._frente(l * .125, .46, .015)), .46), (l * .120, -.02, .565)], .013, 8, 2)
            P("alca", junta([al(1), al(-1)] + [tubo([(l * .165, float(s._frente(l * .165, .15, .015)), .15), (l * .235 * largo, 0, .155), (l * .10, .215 * largo, .16)], .012, 8, 2) for l in (-1, 1)]), T(tuple(q * .7 for q in cor(avental))), .6)
        if venda:  # tapa-olho no olho esquerdo da tela
            a = np.linspace(0, 2 * math.pi, 25)[:-1]; X = np.concatenate([s._sup(-.44 + .27 * k * np.cos(a), -.20 + .30 * k * np.sin(a), 1.055 - .01 * k) for k in (1., .6, .05)]); P("venda", (X, grade(3, 24)), T(venda), .8)
            P("tira", tubo(s._sup(np.linspace(-math.pi, math.pi, 40), .10 + .22 * np.sin(np.linspace(-math.pi, math.pi, 40) + .3), 1.03), .014, 6, 1), T(venda), .4)
        if pedra:
            y = float(s._frente(0, .40, .060)); fio = [tubo([(l * .105, float(s._frente(l * .105, .52, .02)), .53), (l * .05, float(s._frente(l * .05, .46, .035)), .465), (0, y, .425)], .006, 6, 2) for l in (-1, 1)]
            P("cordel", junta(fio), T("#4a3226"), .4); v, f = esfera(.036, (1, .7, 1.2), 7, 9); P("pedra", (v + V(0, y, .395), f), T(pedra), .7, liso=False)
        if estampa: P("estampa", s._texto(estampa), chapado(cor_estampa), 0, liso=False)
        if gola: P("gola", torno([(.13, .02), (.23, -.03), (.27, .03), (.22, .11), (.13, .10)], 24), T(gola))
        if cinto: P("cinto", torno([(.255, -.05), (.275, -.04), (.275, .03), (.255, .04)], 24), T(cinto)); P("fivela", caixa(0, -.27, -.05, .11, .03, .09, .01), tinta("#e8c05a"))
        if saia: P("saia", s._saia(), T(saia))
        if capa: P("capa", (np.zeros((11 * 9, 3)), grade(11, 9, False)), T(capa))
        s._rosto(est, iris, cor_cabelo, velho, cor_sob)

    # ---- superfície da cabeça: a = lado, b = altura (em ângulo); tudo do rosto é colado por aqui
    def _sup(s, a, b, k=1.):
        a, b = np.asarray(a, float), np.asarray(b, float); c = s.boch; x, y, z = np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b) + 0 * a
        if c:  # crânio: c = 1 é o desenho completo
            G = lambda v, m, w: np.exp(-((v - m) / w) ** 2); fr, tr = np.clip(np.cos(a), 0, 1), np.clip(-np.cos(a), 0, 1); q = np.maximum(np.cos(b), 1e-6) ** -.10  # lados mais retos que uma bola
            x = x * q * (1 + c * (-.035 * G(b, .10, .22) * fr + .045 * G(b, -.40, .24) * fr - .10 * G(b, -1.05, .35)))   # têmpora, maçã do rosto, queixo
            y = y * q * (1 + c * (.03 * G(b, .15, .50) * tr - .05 * G(b, -.75, .30) * tr - .05 * G(b, -.12, .20) * fr ** 4 + .05 * G(b, -.95, .22) * fr ** 6))  # nuca cheia, pescoço fundo, órbita, queixo à frente
            z = np.where(z > 0, z * (1 - .05 * c), z)
            an = (a + math.pi) % (2 * math.pi) - math.pi; y = y - c * (.120 * G(an, 0, .085) * G(b, -.47, .075) + .050 * G(an, 0, .06) * G(b, -.33, .13) + .040 * (G(an, .10, .05) + G(an, -.10, .05)) * G(b, -.50, .05))  # nariz: ponta, dorso e asas
        return np.stack([x, y, z], -1) * s.R * k
    def _casca(s, n=90, m=150):
        a = np.arange(m) * 2 * math.pi / m + math.pi / 2; return np.concatenate([s._sup(a, np.full(m, b)) for b in np.linspace(-math.pi / 2, math.pi / 2, n)]), grade(n, m)
    def _frente(s, x, z, fora):
        """y da frente do tronco no ponto (x, z), para colar bolso, estampa e cordão."""
        tl = s.C["tl"]; z = np.asarray(z) * tl / .56; r = np.interp((z - .12) / (tl - .12), [0, .1, .2, .42, .68, .84, .93, 1], [.238, .245, .266, .256, .243, .226, .185, .14]) * s.largo; return -.90 * np.sqrt(np.maximum(r * r - np.asarray(x) ** 2, 1e-4)) - fora
    def _mecha(s, a0, b0, a1, b1, larg, k=1.1, cai=0.):
        """Mecha em forma de folha, deitada sobre a cabeça, de (a0,b0) até (a1,b1)."""
        q = np.linspace(0, 1, 9); p = s._sup(a0 + (a1 - a0) * q, b0 + (b1 - b0) * q, 1) * (1 + (k - 1) * np.sin(math.pi * (.25 + .7 * q)))[:, None]
        p[:, 2] -= cai * q**2
        n = p / np.linalg.norm(p, axis=1)[:, None]; T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; l = np.cross(T, n)
        w = larg * np.sin(math.pi * (.18 + .82 * q)) ** .8 * (1 - .25 * q) + .004; a = np.arange(8) * math.pi / 4
        v = p[:, None] + np.cos(a)[None, :, None] * (l * w[:, None])[:, None] + np.sin(a)[None, :, None] * (n * w[:, None] * .42)[:, None]
        return v.reshape(-1, 3), grade(9, 8) + [list(range(7, -1, -1)), list(range(64, 72))]
    def _gomo(s, a0, b0, a1, b1, larg, alto, abre, n=13):
        # gomo de cabelo: folha grossa com quina no meio (dois tons), que nasce colada na cabeça e solta a ponta. Devolve a malha e a faixa de brilho
        q = np.linspace(0, 1, n); p = s._sup(a0 + (a1 - a0) * q ** 1.15, b0 + (b1 - b0) * q, 1) * (1.02 + alto * np.sin(math.pi * np.minimum(1, .18 + q * .62)) + abre * q ** 2.2)[:, None]
        N_ = p / np.linalg.norm(p, axis=1)[:, None]; T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; l = np.cross(T, N_); w = larg * np.interp(q, [0, .18, .5, .78, 1], [.55, .95, .92, .46, .005]); h = w * .55
        c = np.array([(-1., -.10), (-.55, .62), (0, 1.), (.55, .62), (1., -.10), (0, -.45)]); v = p[:, None] + (c[None, :, 0] * w[:, None])[..., None] * l[:, None] + (c[None, :, 1] * h[:, None])[..., None] * N_[:, None]
        m = len(c); f = grade(n, m) + [list(range(m - 1, -1, -1))]; q0 = .30 + .08 * math.sin(a0 * 9); u = np.linspace(-.80, .80, 7); C = lambda z, x: np.stack([np.interp(z, q, p[:, k]) for k in range(3)], -1) + (x * np.interp(z, q, w))[:, None] * np.stack([np.interp(z, q, l[:, k]) for k in range(3)], -1) + ((np.interp(np.abs(x), [0, .55, 1], [1., .62, -.10]) * np.interp(z, q, h)) + .006)[:, None] * np.stack([np.interp(z, q, N_[:, k]) for k in range(3)], -1)
        zig = np.array([0, 1, .15, .85, .1, 1, 0]) * .07; b = np.concatenate([C(q0 - .035 + zig * .4, u), C(q0 + .050 + zig, u)]); return (v.reshape(-1, 3), f), (b, grade(2, 7, False))
    def _texto(s, txt):
        """Texto em malha, centrado no peito. O "?" tem desenho próprio: grosso, com ponto quadrado."""
        if txt == "?":
            v, f = E3.interroga(); return v * .242 + V(0, 0, .361), f
        c = bpy.data.curves.new("t", "FONT"); c.body = txt; c.align_x = "CENTER"; c.align_y = "CENTER"; c.offset = .055; c.resolution_u = 6; o = bpy.data.objects.new("t", c)
        bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        v = np.array([q.co[:] for q in m.vertices]); f = [list(p.vertices) for p in m.polygons]; v -= (v.max(0) + v.min(0)) / 2; e = min(.27 / np.ptp(v[:, 1]), .30 / np.ptp(v[:, 0]))
        return np.stack([v[:, 0] * e, 0 * v[:, 0], v[:, 1] * e + .335], -1), f
    def _calota(s, frente, lado, tras, k=1.08):
        """Capa de cabelo com a borda limpa: a altura da borda muda da testa para a nuca."""
        m, n = 72, 12; a = np.arange(m) * 2 * math.pi / m - math.pi; x = np.abs(a)
        b0 = np.interp(x, [0, .8, 1.15, 1.5, math.pi], [frente, frente - .04, lado, lado - .05, tras])
        L = [s._sup(a, b0, .94)] + [s._sup(a, b0 + (math.pi / 2 - b0) * (i / (n - 1)) ** .9, 1.0 + (k - 1) * min(1, .55 + i * .3)) for i in range(n)]
        return np.concatenate(L), grade(n + 1, m)
    def _cabelo(s, P, tipo, c, est):
        s.careca = tipo == "careca"
        if s.careca: return
        mat = tinta(c, brilho=.28 if est == "iris" and tipo != "cachos" else .1)
        R = lambda i: sorte(i + s.sem)
        borda = lambda a, f, l, t: float(np.interp(abs(a), [0, .8, 1.15, math.pi], [f, f - .04, l, t]))
        def camadas(f, l, t, larg=.15, cai=0., n=20, k=1.12, frente=True):
            if s.coberto: k = 1.05  # cabe embaixo do chapéu
            ms = []
            for cam, (topo, m) in enumerate(((.7, n), (.62, n)) if s.coberto else ((1.15, n), (.8, n))):
                for i in range(m):
                    a = -math.pi + (i + .5 * cam + .3 * R(i)) * 2 * math.pi / m; b = borda(a, f, l, t) - .06 + .1 * R(i + 40 * cam)
                    if abs(a) < .75 and not frente: continue
                    fr = abs(a) < 1.0
                    ms.append(s._mecha(a * .75 + .2 * cam, topo + .1, a + (R(i + 9) - .5) * .2, b, larg, k + .03 * cam, 0 if fr else cai * (.7 + .5 * R(i + 3))))
            return ms
        if tipo == "curto": ms = [s._calota(.62, .12, -.55)] + camadas(.55, .05, -.6)
        elif tipo == "franja": ms = [s._calota(.50, -.30, -.75, 1.1)] + camadas(.34, -.35, -.85, .13, n=24, k=1.15)
        elif tipo == "liso": ms = [s._calota(.42, -.45, -.95, 1.13)]
        elif tipo == "longo":
            ms = [s._calota(.62, -.2, -.9, 1.1)] + camadas(.5, -.45, -1.0, .11, .55, 30, 1.13)
        elif tipo in ("rebelde", "rebelde_longo"):  # mechas grandes e pontudas, bagunçadas, com faixa de brilho
            G = []
            for cam, (n, topo, larg, alto, abre) in enumerate(((15, .52, .205, .07, .20), (12, .88, .215, .13, .24), (7, 1.20, .205, .17, .26))):
                for i in range(n):
                    a = -math.pi + (i + .5 * (cam % 2) + .25 * (R(i + 31 * cam) - .5)) * 2 * math.pi / n; fr = abs(a) < .95; b = (.27 if fr else np.interp(abs(a), [.95, 1.35, math.pi], [-.02, -.25, -.78])) + .16 * (R(i + 7 + 31 * cam) - .5) + .16 * cam
                    G.append(s._gomo(a * .82, topo, a * 1.04 + (.26 if fr else .16) * (1 if a > -.15 else -1) * (.6 + R(i + 3)), b, larg * (.85 + .3 * R(i + 5)), alto, abre * (.7 + .8 * R(i + 9)) * (1.15 if fr else 1.25)))
                    if tipo == "rebelde_longo" and not fr: (v_, f_), g_ = G[-1]; k_ = np.clip(-(v_[:, 2] + .02) / .55, 0, 1.2)[:, None]; G[-1] = (np.concatenate([v_ * V(1, 1, 1)]) - V(0, 0, 1) * k_ * (.55 + .25 * R(i + 2)), f_), g_
            for a, b1, q0 in ((-.12, .62, .30), (-.5, 1.15, .42), (.45, 1.25, .36), (2.4, .95, .45), (-2.2, .85, .40)): G.append(s._gomo(a, 1.38, a * 1.15, b1 - .30, .13, .18, q0))  # fios que espetam
            P("brilhoc", junta([g[1] for g in G]), chapado(tuple(.45 * q + .55 for q in cor(c))), 0, liso=False); ms = [s._calota(.52, .02, -.62, 1.04)] + [g[0] for g in G]; mat = tinta(c, brilho=0, tons=True)
        elif tipo == "topete":
            ms = [s._calota(.60, .10, -.5)] + camadas(.62, .02, -.55, .13, n=16, frente=False) + \
                 [tubo([(x, -.36, .40), (x * 1.2 - .05, -.42, .66), (x + .16, -.40, .78 - abs(x) * .3)], [.15, .12, .01]) for x in (-.2, 0., .18)]
        elif tipo == "cachos":
            ms = [s._calota(.55, -.1, -.6)]
            for i in range(46):
                b = math.asin(1 - 1.62 * (i + .5) / 46); a = (i * 2.399963 + math.pi) % (2 * math.pi) - math.pi
                if b > borda(a, .52, -.3, -.75): ms.append(move(esfera(.17 + .05 * R(i), n=10, m=14), T=s._sup(a, b, 1.14)))
        elif tipo == "coque": ms = [s._calota(.62, .02, -.7, 1.09)] + camadas(.6, 0., -.72, .10, n=22, k=1.09) + [move(esfera(.19, n=12, m=18), T=(0, .08, .70))]
        else: raise ValueError(f"cabelo desconhecido: {tipo}")
        P("cabelo", junta(ms), mat)
    def _chapeu(s, P, tipo, c):
        A, T = Rx(-.12), (0, .03, .26); m = tinta(c, "pincel", esc=.35)
        if tipo in ("aba", "palha"):
            r = .98 if tipo == "aba" else .92
            a = move(torno([(.50, .02), (r, -.02), (r + .03, .02), (r, .05), (.52, .07), (.50, .30), (.43, .44), (.25, .47), (.0, .42 if tipo == "aba" else .47)], 40), A, T)
            if tipo == "aba": v = a[0]; v[:, 2] += .20 * np.clip(np.abs(v[:, 0]) - .5, 0, 1) ** 1.3  # aba dobrada dos lados
            P("chapeu", a, m); P("fita", move(torno([(.52, .07), (.545, .08), (.535, .16), (.51, .16)], 40), A, T), tinta("#5b2a1c" if tipo == "aba" else "#c23b2e"))
        elif tipo == "bone":
            P("chapeu", move(torno([(.55, -.02), (.61, 0), (.60, .14), (.48, .32), (.25, .40), (0, .42)], 40), Rx(-.1), (0, .02, .16)), m)
            P("fita", move(torno([(0, -.02), (.36, -.02), (.38, 0), (.36, .03), (0, .04)], 30), Rx(.12), (0, -.55, .18)), m)
        elif tipo == "coroa":
            a = np.arange(40) * 2 * math.pi / 40; al = np.where(np.arange(40) % 4 == 0, .26, .10)
            an = lambda r, z: np.stack([r * np.cos(a), r * np.sin(a), z * np.ones(40)], -1)
            P("chapeu", move((np.concatenate([an(.57, 0), an(.61, 0), an(.63, al), an(.59, al), an(.57, 0)]), grade(5, 40)), Rx(-.1), (0, 0, .30)), tinta("#f0b93a", brilho=.7))
            P("fita", move(junta([move(esfera(.05, n=8, m=10), T=(.62 * math.sin(q), -.62 * math.cos(q), .06)) for q in np.linspace(-1.2, 1.2, 5)]), Rx(-.1), (0, 0, .30)), tinta("#5fd0e8", brilho=.8))
        elif tipo in ("capuz", "lenco"):
            m2, n = 60, 14; a = np.arange(m2) * 2 * math.pi / m2 - math.pi
            b0 = np.interp(np.abs(a), [0, .62, .95, 1.15, math.pi], [.62, .42, -.55, -1.05, -1.2])
            L = [s._sup(a, b0, 1.06), s._sup(a, b0 - .02, 1.33)] + [s._sup(a, b0 + (math.pi / 2 - b0) * i / (n - 1), 1.32) for i in range(n)]
            v = np.concatenate(L)
            if tipo == "capuz": v[:, 1] += .28 * np.clip(v[:, 2], 0, 1) * (v[:, 1] > 0); v[:, 2] += .10 * np.clip(v[:, 1] + .2, 0, 1)
            P("chapeu", (v, grade(n + 2, m2)), m)
        else: raise ValueError(f"chapéu desconhecido: {tipo}")
    def _mao(s, aberta, l):
        """Palma, três dedos e polegar. Eixo -z aponta para onde o braço vai."""
        ms = [esfera(.105, (1, .72, 1), 10, 14)]; ap = lim(-aberta); aberta = max(0, aberta)
        for i in (-1, 0, 1):
            f = .06 + .10 * aberta + (.13 * ap if i == 0 else 0)  # aberta < 0: dedo apontando
            ms.append(tubo([(i * .055, -.02 * (1 - aberta), -.06), (i * (.06 + .035 * aberta), -.07 * (1 - aberta), -.07 - f * .7), (i * (.055 + .06 * aberta), -.09 * (1 - aberta), -.08 - f)], [.042, .042, .036], 8, 3))
        ms.append(tubo([(-l * .07, -.03, 0), (-l * (.10 + .05 * aberta), -.06, -.05), (-l * (.09 + .08 * aberta), -.08, -.09)], [.042, .04, .034], 8, 3)); return junta(ms)
    def _saia(s):
        a = np.arange(40) * 2 * math.pi / 40; d = 1 + .07 * np.sign(np.sin(a * 10))
        return np.concatenate([np.stack([(r * (1 + (d - 1) * i / 4)) * np.cos(a), r * (1 + (d - 1) * i / 4) * np.sin(a), np.full(40, z)], -1)
                               for i, (r, z) in enumerate([(.24, .08), (.27, 0), (.36, -.2), (.44, -.38), (.50, -.54)])]), [q[::-1] for q in grade(5, 40)]

    # ---- rosto desenhado
    def _rosto(s, est, iris, cc, velho, cor_sob=None):
        s.est = est; L = EST["linha"]; s.velho = velho
        cheia = (np.zeros((4 * NO + 1, 3)), grade(4, NO) + [[3 * NO + j, 3 * NO + (j + 1) % NO, 4 * NO] for j in range(NO)])
        fita = (np.zeros((2 * NO, 3)), grade(2, NO, False)); fita2 = (np.zeros((2 * NL, 3)), grade(2, NL, False))
        s.fc = {}
        def D(n, m, c): s.fc[n] = Peca(m, chapado(c), 0, sombra=False)
        if s.detalhe or est == "cheio":
            for l in "de":
                D("branco" + l, cheia, "#fbf7ff"); D("pup" + l, cheia, L if est == "cheio" else "#20101f")
                D("linha" + l, fita, L)
                D("cilio" + l, fita2, L)
                if est == "iris": s.fc["pup" + l].me.materials[0] = globals()["iris"](iris, s.iris2 if isinstance(s.iris2, str) else tuple(s.iris2))
                if est != "cheio": D("bri" + l, cheia, "#ffffff"); D("brj" + l, cheia, "#ffffff")
                D("gotaL" + l, cheia, "#3a5fd0"); D("gota" + l, cheia, "#c8ecff")
                if est == "iris": D("boch" + l, cheia, "#ffffff"); s.fc["boch" + l].me.materials[0] = macio(tuple(s.cpele * V(1., .42, .44))); s.fc["boch" + l].fac(np.r_[np.zeros(NO), np.full(NO, .16), np.full(NO, .40), np.full(NO, .58), .64])
            if est == "iris":
                for i in range(6): D(f"risco{i}", fita2, tuple(s.cpele * V(.95, .42, .42)))
                for i in range(7): D(f"tens{i}", fita2, tuple(s.cpele * V(.45, .40, .42)))
                for l in "de": D("vinco" + l, fita2, tuple(s.cpele * V(.62, .50, .50)))
            if est == "iris": D("nariz", fita2, tuple(s.cpele * V(.45, .25, .25)))
        for l in "de": D("sob" + l, fita2, L if est != "iris" else cor(cor_sob) if cor_sob else tuple(x * .55 for x in cor(cc)))
        D("boca", cheia, L if est == "cheio" else "#5a1424"); D("bocal", fita2, L)
        if est != "cheio" and s.detalhe: D("lingua", cheia, "#d8566a"); D("dente", cheia, "#ffffff")
        if velho:
            for i in range(6): D(f"ruga{i}", fita2, tuple(s.cpele * V(.62, .40, .42)))
    def _cheia(s, n, a, b, k):
        """Preenche um contorno (a,b): encolhe em anéis até o meio, para acompanhar a curva da cabeça."""
        ca, cb = a.mean(), b.mean(); q = [1, .75, .5, .25]
        s.tem[n] = np.concatenate([s._sup(ca + (a - ca) * e, cb + (b - cb) * e, k) for e in q] + [s._sup([ca], [cb], k)])
    def _fita(s, n, a, b, w, k):
        T = np.stack([np.gradient(a), np.gradient(b)], -1); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        s.tem[n] = np.concatenate([s._sup(a - T[:, 1] * w, b + T[:, 0] * w, k), s._sup(a + T[:, 1] * w, b - T[:, 0] * w, k)])
    def _expressao(s, e, t, ab, olha):
        g = np.linspace(0, 2 * math.pi, NO); q = np.linspace(-1, 1, NL); fino = {"branco": 1., "cheio": 1.7, "iris": .85}[s.est]
        pisca = 1. if (t * .31 + sorte(s.sem)) % 1 > .045 else 0.
        lid = e["lid"] * pisca if e["lid"] < 1.15 else e["lid"]
        cx, w, h, by = {"branco": (.33, .215, .27, -.10), "cheio": (.34, .20, .20, -.08), "iris": (.39, .180, .265, -.17)}[s.est]; cx, w, h, by = (s.f.get(k, v) for k, v in zip(("cx", "w", "h", "by"), (cx, w, h, by))); w, h = w * s.olho, h * s.olho
        for lt, l in (("d", 1), ("e", -1)):
            topo = lambda x: by - h + 2 * h * lid * .97 + e["la"] * .30 * (x - cx) * 1.6 - (.42 * h * ((x - cx) / w) ** 2 if s.est == "iris" else 0)   # x medido para fora
            ox, oy = w * np.cos(g), h * np.sin(g)
            def corta(x, y): return np.minimum(y, topo(x))
            a, b = cx + ox * (1.04 if lid > 1 else 1), corta(cx + ox, by + oy * max(1, lid * .95))
            aberto = lid > .12
            if s.detalhe or s.est == "cheio":
                if aberto:
                    pr = {"branco": (.105, .185), "cheio": (.17, .20), "iris": s.f.get("pr", (.158, .240))}[s.est]; pr = (pr[0] * s.olho, pr[1] * s.olho); p = e["pup"] if s.est != "iris" else .55 + .45 * e["pup"]
                    px = cx - .035 * (s.est == "branco") + l * olha[0] * .10; py = by - .02 + olha[1] * .08
                    ponto = lambda f, dx=0., dy=0.: (np.clip(px + dx + pr[0] * p * f * np.cos(g), cx - w * .97, cx + w * .97), corta(px + dx + pr[0] * p * f * np.cos(g), py + dy + pr[1] * p * f * np.sin(g)))
                    s._cheia("branco" + lt, l * a, b, 1.006); s._cheia("pup" + lt, l * ponto(1.)[0], ponto(1.)[1], 1.012)
                    if s.est == "iris":
                        x, y = ponto(1.); mx, my_ = x.mean(), y.mean(); anel = lambda c, o_, e_: np.concatenate([(o_ + (c - o_) * k_) for k_ in (1, .75, .5, .25)] + [[o_]]) - e_
                        s.at["pup" + lt] = (anel(x, mx, px) / (pr[0] * p), anel(y, my_, py) / (pr[1] * p))
                    if s.est != "cheio":
                        x, y = ponto(.24, -.050 * l * p, .105 * p); s._cheia("bri" + lt, l * x, y, 1.022); x, y = ponto(.13, .06 * l * p, -.09 * p); s._cheia("brj" + lt, l * x, y, 1.022)
                    em_cima = b > topo(a) - .012
                    s._fita("linha" + lt, l * a, b, np.where(em_cima | (np.sin(g) > .30), .030 if s.est == "iris" else .020, .007 if s.est != "cheio" else 0.) * fino, 1.026)
                    if s.est == "cheio": s.tem["branco" + lt] = None
                    x = cx + w * np.linspace(.80, 1.28, NL); y = np.minimum(topo(x), by + h * .75) + .05 * np.linspace(0, 1, NL) ** 1.5
                    s._fita("cilio" + lt, l * x, y, .016 * fino * np.linspace(1, .1, NL), 1.027)
                else:
                    for n in ("branco", "pup", "bri", "brj", "cilio"): s.tem[n + lt] = None
                    x = np.linspace(-1, 1, NO); arco = -.07 if e["lid"] < .1 and e["k"] > .5 else .07  # feliz fecha para cima
                    s._fita("linha" + lt, l * (cx + w * 1.05 * x), by - .03 + arco * (x * x - .5), .019 * fino * (1.02 - x**4), 1.026)
                for n, liga, gx, gy, fase in (("lagr", e["lagr"], cx + .08, by - h * .9, .55), ("gota", e["gota"] * (l > 0), .78, .42, .8)):
                    if liga > .5:
                        f = (t * fase + .5 * (l < 0)) % 1 if not EST.get("segura") else .12; r = .062 * min(1, f * 5)
                        for nn, k in (("gotaL", 1.25), ("gota", 1.)):
                            ga = gx + r * k * np.cos(g) * np.where(np.sin(g) > 0, 1 - np.sin(g) ** 1.5 * .9 if False else 1 - np.clip(np.sin(g), 0, 1) * .85, 1); gb = gy - f * .28 + r * k * np.where(np.sin(g) > 0, 2.1, 1.15) * np.sin(g)
                            s._cheia(nn + lt, l * ga, gb, 1.03 if nn == "gotaL" else 1.034)
                        break
                else: s.tem["gota" + lt] = s.tem["gotaL" + lt] = None
                if s.est == "iris": s._cheia("boch" + lt, l * (.72 + .32 * np.cos(g)), -.56 + .22 * np.sin(g), 1.003) if e["rub"] > .1 or s.corado else s.tem.__setitem__("boch" + lt, None)
            bw = .19 if s.est != "iris" else s.f.get("bw", .17)
            s._fita("sob" + lt, l * (cx + bw * q), by + h + (.13 if s.est != "iris" else s.f.get("sz", .17)) + e["bz"] + e["ba"] * .55 * bw * q + e["bc"] * (1 - q * q), (.017 if s.est == "branco" else .032 if s.f else .026) * fino * (1 - np.abs(q) ** 3 * (.85 if s.est != "cheio" else .15)), 1.006)
        if "vincod" in s.fc:
            cor_ = e["rub"] > .1 or s.corado
            for i in range(6):
                l = 1 if i < 3 else -1; a0 = .62 + .05 * (i % 3)
                s._fita(f"risco{i}", l * (a0 + .025 * q), -.50 + .035 * q, .005, 1.006) if cor_ and not s.f else s.tem.__setitem__(f"risco{i}", None)
            for i in range(7): s._fita(f"tens{i}", np.full(NL, .24 + .055 * i), .52 - .04 * (i % 2) + .17 * q, .004, 1.004) if e["tens"] > .5 else s.tem.__setitem__(f"tens{i}", None)
            for lt, l in (("d", 1), ("e", -1)): s._fita("vinco" + lt, l * (cx + w * .8 * q), by + h * max(lid, .3) * 2 - h + .055 + .035 * (1 - q * q) + e["la"] * .3 * w * q, .005, 1.005)
        # boca
        o = max(ab, e["o"] * (1 if ab < .05 else .5)); mw = .16 * e["mw"] * (1 - .25 * o) * (1.15 if s.est == "branco" else .8); my = s.f.get("my", {"branco": -.60, "cheio": -.52, "iris": -.66}[s.est])
        topo = lambda x: my + e["k"] * .055 * (x * x) + .02 * o
        x = np.cos(g); a = mw * x; up = np.sin(g) >= 0; prof = .25 * o * np.sqrt(np.clip(1 - x * x, 0, 1)) ** .8
        b = np.where(up, topo(x), topo(x) - prof)
        if o > .08:
            s._cheia("boca", a, b, 1.008)
            if "dente" in s.fc:
                s._cheia("dente", a * .90, np.where(up, topo(x) - .006, topo(x) - np.minimum(prof * .8, .045)), 1.014)
                s._cheia("lingua", mw * .6 * x, my - .23 * o + .035 * o + .05 * o * np.sin(g), 1.012)
            x2 = np.linspace(0, 2 * math.pi, NL); xx = np.cos(x2); s._fita("bocal", mw * xx, np.where(np.sin(x2) >= 0, topo(xx), topo(xx) - .25 * o * np.sqrt(np.clip(1 - xx * xx, 0, 1)) ** .8), .010 * fino, 1.02)
        else:
            for n in ("boca", "dente", "lingua"): s.tem[n] = None
            dente = (np.abs((q * 4.5 + .5) % 2 - 1) - .5) * .05 if e["zz"] > .5 else 0.
            s._fita("bocal", mw * q * .95, topo(q) + dente, .014 * fino * (1.05 - q**6), 1.02)
        if "nariz" in s.fc: s._fita("nariz", .035 * q, -.47 + .02 * q * q, .007, 1.008) if not s.boch else s._fita("nariz", .10 * q, -.555 + .035 * q ** 2, .009 * (1.05 - q**4), 1.006)
        if s.velho:
            for i, (ax, bb, r, c) in enumerate(((0, .44, .22, .02), (0, .36, .26, .02), (.27, -.60, .02, .1), (-.27, -.60, .02, .1), (.44, -.43, .1, -.03), (-.44, -.43, .1, -.03))):
                s._fita(f"ruga{i}", ax + (r * q if i not in (2, 3) else np.sign(ax) * .05 * (1 - q)), bb + (c * q * q if i not in (2, 3) else c * q), .006, 1.004)

    def visivel(s, sim):
        """Mostra ou esconde o personagem inteiro. pose() cuida do rosto e de qual mão aparece."""
        for p, _ in s.pc.values(): p.mostra(sim)
        if not sim:
            for p in s.fc.values(): p.mostra(False)
    # ---- pose do quadro
    def pose(s, t, x=0., y=0., z=0., ang=0., emo=((0, "neutro"),), mao=((0, "solto"),), olhar=(0., 0.), pupila=None, anda=0., passo=0., agacha=0., incl=0., senta=False, vento=.2, fala=None):
        """ang: 0 olha para a câmera (-y), + vira para a direita do quadro. olhar: giro da cabeça (lado, cima).
        emo e mao: linha do tempo [(instante, nome)]. anda: 0 parado, 1 passo cheio; passo: fase em radianos."""
        A, B, k, dt = _trans(emo, t, .1 if EST.get("segura") else .22, EMOCOES); e = {n: A[n] + (B[n] - A[n]) * k for n in A}
        for n in ("lagr", "gota", "zz", "tens"): e[n] = B[n]
        seg = EST.get("segura")
        ab = boca(s.nome, t) if fala is None else fala
        if EST.get("segura"): ab = boca(s.nome, int(t * 10) / 10) if fala is None else fala; ab = 0. if ab < .15 else .35 if ab < .5 else .8  # três bocas, a 10 por segundo
        A, B, km, _ = _trans(mao, t, .12 if EST.get("segura") else .28, POSES); M = [np.array(a) + (np.array(b) - np.array(a)) * km for a, b in zip(A, B)]
        resp = 0. if EST.get("segura") else math.sin(t * 2.6 + s.sem) * .012; G = s.tam; W = Rz(ang)
        mundo = lambda v: (np.asarray(v) * G) @ W.T + V(x, y, z)
        def poe(n, v):
            if n in s.pc: s.pc[n][0].muda(mundo(v))
        inc = e["incl"] + incl; hz = s.C["hz"] * (1 - .5 * agacha) - (.24 if senta else 0) + abs(math.sin(passo)) * .05 * anda + resp * .3
        qd = V(0, 0, hz); I = Rx(inc); L = s.largo; tl, br = s.C["tl"], s.C["br"]; e56 = tl / .56
        ombro = lambda v: qd + I @ V(*v)
        pesc = ombro((0, 0, tl + resp))
        poe("quadril", tubo([qd + V(0, 0, .02 + .10 * i / 8) for i in range(9)], (.190 if s.esc else .205) * L, 20)[0])
        if s.esc: poe("tronco", E3.tecido([qd + I @ V(0, 0, z) for z in np.linspace(.12, tl + resp, 9)], s.ft))
        else: poe("tronco", tubo([qd + I @ V(0, .02 * math.sin(i / 8 * 3), .17 + (tl - .17) * i / 8 + resp * i / 8) for i in range(9)], np.array([.225, .24, .245, .245, .24, .235, .23, .20, .12]) * L, 20)[0])
        if s.colete:
            v = tubo([qd + I @ V(0, .02 * math.sin(i / 8 * 3), .10 + (tl - .12) * i / 8) for i in range(9)], np.array([.25, .258, .262, .262, .258, .252, .245, .22, .15]) * L * (1.09 if s.esc else 1), 20)[0]
            loc = (v - qd) @ I; f = loc[:, 1] < -.05; ab2 = np.abs(loc[:, 0]) < .10 * L; v = v - (np.where(f & ab2, .06, 0)[:, None] * (I @ V(0, -1, 0))); poe("colete", v)
        for n in ("cordao", "estampa"):  # colados na frente do tronco, na curva dele
            if n in s.pc:
                v = s.pc[n][1].copy(); v[:, 1] += s._frente(v[:, 0], v[:, 2], .022 if n == "cordao" else .016); v[:, 2] = v[:, 2] * e56 + resp * .6; poe(n, v @ I.T + qd)
        for n in ("bolso", "avental", "alca", "cordel", "pedra"):
            if n in s.pc: poe(n, (s.pc[n][1] * V(1, 1, e56)) @ I.T + qd)
        for n in ("capuzc", "capuzb"):
            if n in s.pc: poe(n, (s.pc[n][1] * V(L, L, 1)) @ I.T + pesc)
        for n in ("cinto", "fivela"):
            if n in s.pc: v = s.pc[n][1] * V(L, L, 1); poe(n, v @ I.T + qd + V(0, 0, .03))
        if "saia" in s.pc: v = s.pc["saia"][1].copy(); v[:, 2] *= hz / .60; v[:, 0] += .05 * np.clip(-v[:, 2], 0, 1) * math.sin(t * 3 + passo); poe("saia", v * V(L, L, 1) + qd)
        if "gola" in s.pc: poe("gola", s.pc["gola"][1] @ I.T + pesc)
        fala_m = 0. if EST.get("segura") else .05 * ab
        for i, (lt, l) in enumerate((("d", 1), ("e", -1))):
            m = M[i]; om = ombro((l * (.19 if s.esc else .21) * L, 0, tl - (.15 if s.esc else .10))); kb = br / .62; balan = .22 * anda * math.sin(passo) * l
            hm = om + V(l * (m[0] - .20), -m[1] + balan, m[2] - 1.06 + fala_m * math.sin(t * 11 + i * 2)) * kb  # a pose é medida a partir do ombro
            d = np.linalg.norm(hm - om)
            if d > br * .985: hm = om + (hm - om) * br * .985 / d; d = br * .985  # braço não estica
            cot = (om + hm) / 2 + unit(V(l * .8, .35, -.5)) * math.sqrt(br * br - d * d) / 2; C = np.concatenate([om + (cot - om) * np.linspace(0, .78, 4)[:, None], [cot * .84 + (om + hm) * .08], cot + (hm - cot) * np.linspace(.22, 1, 4)[:, None]]); dir = unit(hm - cot)
            if s.esc and s.manga >= .9: s.fm[lt] = E3.manga(s.sem + i * 50, s.gr, 1 - d / (br * .985)); poe("braco" + lt, E3.tecido(C, s.fm[lt]))
            else: poe("braco" + lt, tubo(C * 1., np.array([.088, .098, .106, .110, .110, .110, .112, .110, .086]) * s.gr)[0] if s.manga >= .9 else tubo(np.stack([np.interp(np.linspace(0, s.manga, 9), np.linspace(0, 1, 9), C[:, k]) for k in range(3)], -1), np.linspace(.092, .112, 9) * s.gr)[0])
            poe("ante" + lt, tubo(C if not (s.esc and s.manga >= .9) else hm + (C - hm) * .12, np.linspace(.07, .058, 9) * s.gr)[0])
            zz = -dir; xx = unit(np.cross(W.T @ V(0, 0, 0) + V(0, 1, 0), zz)) if abs(zz[1]) < .9 else V(1, 0, 0); xx = unit(xx - zz * (xx @ zz)); yy = np.cross(zz, xx)
            RM, pm = np.stack([xx, yy, zz]), hm + dir * .055; s.mao_em[lt] = mundo([pm - zz * .06])[0]
            if s.esc:
                jt = "aponta" if m[3] < -.5 else "punho" if m[3] < .2 else "solta" if m[3] < .7 else "aberta"
                for q in ("aberta", "solta", "punho", "aponta"): s.pc["mao" + lt + q][0].mostra(q == jt)
                poe("mao" + lt + jt, s.pc["mao" + lt + jt][1] * .82 @ RM + pm)
            else: poe("mao" + lt, s._mao(lim(m[3], -1, 1.2), l)[0] * .84 @ RM + pm)
            f = math.sin(passo + (0 if l > 0 else math.pi)); lev = max(0, math.cos(passo + (0 if l > 0 else math.pi)))
            pe = V(l * s.C["pe"] * L, -.30 * anda * f, .14 * anda * lev) if not senta else V(l * .13, -.52, .02)
            qu = qd + V(l * (.092 if s.esc else .115) * L, 0, .02); to = pe + V(0, .045 if s.esc else .02, .185 if s.esc else .13); d = np.linalg.norm(to - qu); jo = (qu + to) / 2 + V(l * (.04 if s.esc else .15), -1, .1) * math.sqrt(max(0, ((s.C["hz"] - .165) * 1.02 if s.esc else s.C["hz"] - .10) ** 2 - d * d)) / 2
            if senta: jo = V(l * .15, -.46, hz + .06)
            cp = curva(qu, jo, to, 9)
            if s.esc: poe("perna" + lt, E3.tecido(cp, s.fc3[lt]))
            else: poe("perna" + lt, tubo(cp, np.linspace(.128, .108, 9) * s.gr)[0])
            Rp = Rz(l * .25) @ Rx(-.5 * anda * max(0, -f) * (1 - lev))
            for n in ("pe", "sola", "cad", "bico"):
                if n + lt in s.pc: poe(n + lt, s.pc[n + lt][1] @ Rp.T + pe)
        # cabeça: amassa e estica quando a emoção troca
        am = 1 + .10 * math.exp(-dt * 9) * math.cos(dt * 24) * (dt < (.3 if EST.get("segura") else 1.2)); E = np.diag([1 / math.sqrt(am), 1 / math.sqrt(am), am]) * s.C["cab"]
        H = Rz(olhar[0] * .9) @ Rx(-olhar[1] * .7 + e["cab"] + inc * .5 - .05 * ab) @ Ry(0. if EST.get("segura") else .05 * math.sin(t * 1.7 + s.sem) + .03 * ab * math.sin(t * 9)) @ E
        ch = pesc + I @ V(0, -.02, .02) + H @ V(0, 0, .50); s.centro_cabeca = mundo([ch])[0]
        for n in ("cabeca", "orelha", "miolo", "cabelo", "brilhoc", "venda", "tira", "chapeu", "fita", "bigode", "barba"):
            if n in s.pc: poe(n, s.pc[n][1] @ H.T + ch)
        s.tem, s.at = {}, {}; s._expressao(e, t, ab, pupila or (olhar[0] * .8, olhar[1] * .8))
        for n, p in s.fc.items():
            v = s.tem.get(n); p.mostra(v is not None)
            if v is not None: p.muda(mundo(v @ H.T + ch))
            if n in s.at: p.fac(s.at[n][0], "ix"); p.fac(s.at[n][1], "iy")
        if s.cap:
            r = np.linspace(0, 1, 11)[:, None]; u = np.linspace(-1, 1, 9)[None]; ft = lim(vento)
            X = u * (.24 + .20 * r) * L; Y = .20 - .12 * u * u + r * (.10 + 1.0 * ft) + .05 * np.sin(u * 7) * r + .10 * ft * np.sin(t * 9 - r * 5 + u); Z = .50 - r * (.95 - .75 * ft) + .06 * ft * np.sin(t * 11 - r * 6)
            poe("capa", np.stack(np.broadcast_arrays(X, Y, Z), -1).reshape(-1, 3) @ I.T + qd)
        r = lim(e["rub"]) * .5; n = s.tpele.node_tree.nodes[s.tpele["rgb"]]; n.outputs[0].default_value = (*(s.cpele * (1 - r) + s.cpele * V(1., .35, .28) * r), 1)

def multidao(n, area, olha=(0., 0.), sem=0, **k):
    """n pessoas variadas e simples na área (x0, x1, y0, y1), olhando para um ponto. Devolve a lista; chame .anima(t)."""
    x0, x1, y0, y1 = area; R = lambda i: sorte(i * 7.7 + sem)
    esc = lambda l, i: l[int(R(i) * len(l)) % len(l)]; gente = []
    for i in range(n):
        q = i * 20; mulher = R(q) > .5
        p = Personagem(f"g{sem}_{i}", pele=esc(["#f3c39a", "#c98a5c", "#8a5534", "#f7d3b2"], q + 1), cabelo=esc(["franja", "liso", "coque", "longo"] if mulher else ["curto", "careca", "franja", "topete"], q + 2),
                       cor_cabelo=esc(["#3a2018", "#c9552a", "#e8b84a", "#cfd0e4", "#23202c"], q + 3), roupa=esc(["#c8402f", "#3a78b8", "#e6a32f", "#f0e8da", "#4f9a55", "#7d53b0"], q + 4),
                       saia=esc(["#2f8f86", "#e6a32f", "#6d4aa6", "#a83a45"], q + 5) if mulher else None, calca=esc(["#4a3a34", "#3a4460", "#6b4a30"], q + 6), sapato="#4a2a20",
                       chapeu="palha" if R(q + 7) > .8 else None, cor_chapeu="#f0c33c", tam=.86 + .2 * R(q + 8) if R(q + 9) > .2 else .6, largo=.9 + .35 * R(q + 10), detalhe=k.get("detalhe", False))
        px, py = x0 + (x1 - x0) * (i + .2 + .6 * R(q + 11)) / n, y0 + (y1 - y0) * R(q + 12)
        p.anima = lambda t, p=p, px=px, py=py, i=i, **kk: p.pose(t, px, py, ang=math.atan2(olha[0] - px, -(olha[1] - py)), **kk)
        gente.append(p)
    return gente
