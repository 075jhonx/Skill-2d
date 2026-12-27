"""Roteiro "filho perdido de Odin", cena 1: a serpente, o espirro e o mar virando espelho."""
from kit import *
from elenco import *
from efeitos import *
from mar import *
import escultura as E3
from cenario import colinas

DURACAO = 21.
FALAS = [dict(quem="narrador", ini=4.0, fim=4.85, texto="Você espirra."), dict(quem="palito", ini=8.45, fim=9.4, texto="Desculpa!"),
         dict(quem="narrador", ini=10.2, fim=12.3, texto="Você é filho de Odin."), dict(quem="narrador", ini=12.5, fim=16.2, texto="Mais forte que Thor. Mais forte que qualquer coisa que tenha nome."), dict(quem="narrador", ini=16.5, fim=20.2, texto="E faz dezesseis anos que ninguém pode saber.")]
ESPIRRO = 5.0
CEU1 = dict(alto="#16243c", baixo="#5f7f8c", nuvem="#6a7c8c", nuvem_sombra="#26344a", quanto=.95, esc=.9)
CEU2 = dict(alto="#2f8fe0", baixo="#d6eef6", nuvem="#ffffff", nuvem_sombra="#b7cdea", quanto=.30, esc=1.)
S0 = V(-1., 27., 0.)  # onde a serpente sai da água

def monta():
    global eu, mar, bar, marca, vara, cobra, voltas, chuva, raio, ceu_, bate, grito, atchim, brilho, gotas
    novo("pintado", sol=(-.55, -.35, .75), cor_sol="#fff2dc"); ceu_ = ceu_abre(CEU1, CEU2); nevoa("#8fb0b8", 40, 330, .55)
    mar = Mar(); bar = Barco(); marca = E3.Bandeira(); vara = Vara(); cobra = Serpente()
    colinas(150, c="#3f6a5a", longe="#48627c", sem=3)
    voltas = [Peca(E3.malha_tecido(40, 22)[0], tinta("#1f7a72", brilho=.35, tons=True), 1.2) for _ in range(3)]
    eu = Personagem("palito", pele="#ffe6d4", cabelo="franja", cor_cabelo="#e6c878", iris="#2c6a9a", iris2="#8fe0f0", corado=True, roupa="#e9dcc0", calca="#6a4a34", sapato="#5a3a28", sola="#33221c", avental="#8a5230", pedra="#9aa0aa",
                    largo=.84, grosso=.80, corpo="heroi", forma=(.52, .50, .54), bochecha=1., rosto=dict(cx=.465, w=.215, h=.215, by=-.24, pr=(.170, .188), my=-.72, sz=.17, oz=-.36, bw=.20))
    chuva = Chuva(); raio = Raio((.35, 2.1, 3.6), ((-75, 170), (60, 190), (-20, 150))); bate = Impacto((.12, -.55, 1.28), ESPIRRO, .85); atchim = Grito("ATCHIM", .42, .52, ESPIRRO, .75, .17, "#ffe14a", "#fffdf2", "#22304a", .12)
    grito = Lascas((0, 0, .8), ESPIRRO, 1.6, 90, 2.2, ("#ffffff", "#dff4fa", "#a8dcea"), tam=.07, forca=6.); brilho = Estrela((0, 0, 0), 7.0, .9, 24.); brilho.h.fac(np.r_[np.zeros(32), .45])

def quadro(t):
    e = t - ESPIRRO; k = max(0., e); calmo = 0. if e < 0 else 2.5 + 48 * k ** 1.7; forca = 1.25; abre = 0. if e < .12 else .22 + .95 * (k - .12) ** 1.9
    # câmera
    if t < 2.7: q = suave(t, 0, 2.7); camera((-1.2 + 1.6 * q, -13.5 + 2.2 * q, 1.7), (-.6, 14, 8.2 - .6 * q), 24, giro=.03, tremor=.03, t=t)
    elif t < 3.9: q = (t - 2.7) / 1.2; camera((.5, -4.0 + .25 * q, 1.75), (.12, 0, 1.45), 42, giro=-.03)
    elif t < 4.55: q = (t - 3.9) / .65; camera((2.6, -5.6, .9), (-.5, 9, 6.6 - .8 * q), 22, giro=-.08, tremor=.05, t=t)
    elif t < ESPIRRO + .55: camera((.35, -3.3, 1.7), (.10, 0, 1.55), 40, tremor=.16 * math.exp(-k * 5) * (e > 0), t=t)
    elif t < 8.0: q = suave(t, ESPIRRO + .55, 7.6); camera((-1., -12.5, 1.7), (-.4 - 3. * q, 14, 8.6 + 4.2 * q), 22, tremor=.10 * math.exp(-(k - .55) * 3), t=t)
    elif t < 10.: q = suave(t, 8., 10.); camera((.9, -6.4 - .5 * q, 1.55), (.2, 0, 1.25), 32)
    elif t < 12.4: q = suave(t, 10., 12.4); camera((-.3, -3.9 + .3 * q, 1.75), (-.05, 0, 1.55), 44)
    elif t < 16.4: q = suave(t, 12.4, 16.4); camera((-4. + 1.5 * q, -15., 3.2 + 1.2 * q), (0, 8, 3.6), 24)
    else: q = suave(t, 16.4, 21.); camera((.25, -2.9 - 9. * q ** 2, 1.9 + 1.5 * q), (0, .3, 1.55 + .6 * q), 44 - 14 * q)
    # céu e mar
    ceu_(d_estrela, abre, raio.anima(t) if e < 0 else 0.)
    hb = mar.altura(0, 0, t, forca, calmo); som = lim(1 - k * 2.5)
    mar.anima(t, forca, calmo, [(S0[0], S0[1], 4.6, 1.1 * som), (-13, 34, 4.6, 1. * som), (-22, 40, 4., .7 * som), (13, 37, 4.6, 1. * som)])
    # serpente: ergue o pescoço, desce de boca aberta e, no espirro, sai voando
    desce = suave(t, 3.3, 4.9); bal = math.sin(t * 1.1); topo = V(-2.2 + bal * 1.2, 21 - 13 * desce, 19.5 - 9.6 * desce); C = np.array([S0 - V(0, 0, 4), S0 + V(.4, 1.5, 4), S0 + V(2.4 + bal, 4.5, 11), S0 + V(1.4, 2.5, 18 - 3 * desce), topo + V(.6, 4.5, 1.6 + 1.5 * desce), topo + V(0, 1.6, .5)])
    C = curva_lisa(C, 60); frente = V(.10, -1, -.42 - .35 * desce); boca_ = .35 + .10 * math.sin(t * 3) + .75 * suave(t, 3.2, 3.9)
    if e > 0:  # o corpo todo segue a cabeça, esticado, até virar um pontinho
        d = d_estrela; s = 42 * (k / .6) ** 2.2; i = np.linspace(1, 0, 60)[:, None]; voo = topo + d * s - d * i * 58 - V(0, 0, 13) * i ** 1.6 + V(1, 0, .35) * np.sin(i * 8 - k * 14) * 6. * i ** .7; m = suave(k, 0, .30); voo[:, 1] = np.maximum(voo[:, 1], 9.); C = C * (1 - m) + voo * m;  # o corpo nunca passa entre a câmera e o barco
        topo = topo + d * s; frente = V(.15 + .5 * math.sin(k * 9), -1, .2); boca_ = 1.0
    cobra.mostra(e < 2.02); cobra.corpo(C, 3.1 - .7 * lim(k * 3), rabo=lim(k * 4)); cobra.cabeca(topo, frente, boca_, 4.6, rola=(k * 5 if e > .2 else .06 * bal))
    for p, (x, y, r, w) in zip(voltas, ((-13, 34, 5.2, 0.), (-22, 40, 3.6, 1.), (13, 37, 4.6, 2.))):
        a = np.linspace(-.25, math.pi + .25, 14); sobe = math.sin(t * .9 + w) * .7 - 14 * suave(k, .02, .35); p.muda(E3.tecido(np.stack([x + r * np.cos(a), y + 1.5 * np.sin(a * 2), r * 1.05 * np.sin(a) - .6 + sobe], -1), lambda q, a_: 1.9 + 0 * a_, 40, 22)); p.mostra(e < .5)
    # barco e garoto
    tom = .05 * math.sin(t * 1.3) * (1 - lim(calmo / 3)); bar.mexe((0, 0, hb + .05), .10, tom); vento = 1. if e < 0 else max(.18, 1.6 - 1.2 * k); marca.mexe((-1.38, -.12, hb + .40), t * (1 if e < 0 else .75), vento, .12)
    nariz = suave(t, 4.55, 4.95); eu.pose(t, -.05, .26, hb - .16, ang=.25 if t < 8 else .05, senta=True, fala=1. if 0 <= e < .30 else (0. if t < 8.45 or t > 9.3 else .5 + .5 * math.sin(t * 22)), olhar=(0., .25 * nariz if e < 0 else (.30 if 6 < t < 8 else 0.)),
            emo=[(0, "tedio"), (4.55, "medo"), (ESPIRRO, "feliz_fechado"), (ESPIRRO + .5, "choque"), (8.0, "medo"), (10., "neutro"), (16.4, "tristeza")], mao=[(0, "pesca"), (8.1, "medo"), (10., "pesca")], incl=.35 * (0 <= e < .35))
    mao = eu.mao_em["d"]; boia = V(1.75, -1.35, hb * .5 + .05); vara.mexe(mao, (1.55, -1.05, hb + 1.95 + .05 * math.sin(t * 5)), boia)
    chuva.anima(t, 1. if e < 0 else lim(1 - k * 4)); bate.anima(t); grito.anima(t); atchim.anima(t); brilho.pos = _camera_longe(d_estrela, 420.) if t > 7 else V(0, 0, 0); brilho.anima(t)

d_estrela = unit(V(-.26, .76, .60))
def _camera_longe(d, dist): return V(-1., -12.5, 1.7) + d * dist
def curva_lisa(P, n):
    """Curva que passa por todos os pontos (Catmull-Rom)."""
    P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); m = len(P) - 3; u = np.linspace(0, m - 1e-6, n); i = u.astype(int); f = (u - i)[:, None]; a, b, c, d = P[i], P[i + 1], P[i + 2], P[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
