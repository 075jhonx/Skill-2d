"""Exemplo: vila em festa, o personagem principal e uma ruiva, seis cortes. DURACAO, FALAS, monta() e quadro(t) são o contrato com o render.py."""
import kit
from kit import *
from elenco import *
from cenario import *
from efeitos import *

DURACAO = 10
P = lambda ini, *ps: [(p, ini + q) for p, q in ps]  # tempos que a ferramenta de voz devolve, somados ao início da fala
FALAS = [
    dict(quem="ele", ini=.35, fim=3.5, palavras=P(.1, ("Quem", .27), ("foi", .40), ("o", .53), ("arrombado", .64), ("que", 1.44), ("comeu", 1.64), ("a", 1.92), ("porra", 2.12), ("do", 2.40), ("meu", 2.52), ("pudim?!", 2.72))),
    dict(quem="bia", ini=3.6, fim=6.75, palavras=P(3.4, ("Fui", .23), ("eu,", .56), ("caralho.", .88), ("Tava", 1.68), ("uma", 2.04), ("delícia!", 2.36))),
    dict(quem="ele", ini=6.88, fim=8.55, palavras=P(6.75, ("Filha", .16), ("da", .56), ("puta!", .88))),
]
BUM = 8.6

def monta():
    global ele, bia, povo, boom, linhas, ar
    novo("pintado", sol=(-.7, -.75, .6)); ceu("#1f7fe0", "#cdeaf8", "#ffffff", "#a9b8de", .62); nevoa("#bfe0f4", 25, 110, .75)
    chao("#e6cfa6", "tijolo", esc=2.2); colinas(55)
    casa(-7.6, 7, 1.0, telha="#d8502e"); casa(-7.4, 19, .8, telha="#2f9a96"); casa(7.6, 7.5, -1.0, telha="#e8a02c"); casa(7.2, 20, -.8, telha="#2f9a96")
    poste(-3.3, 3.5); poste(3.4, 4.); bandeirinhas((-3.3, 3.5, 6.9), (3.4, 4., 6.9), 1.); bandeirinhas((-5.5, 9, 7.6), (3.4, 4., 6.9), 1.2); bandeirinhas((-3.3, 3.5, 6.9), (6, 10, 7.6), 1.1)
    barril(-3.5, 1.7); vaso(-2.7, 1.3); caixote(3.6, 1.8); caixote(3.55, 1.8, 1.2, .8, .95, .2); moita(4.8, 3.6, 1.1); arvore(3., 26); arvore(-2.6, 30, 8.); colinas(70, sem=3)
    ele = principal("ele")
    bia = Personagem("bia", cabelo="longo", cor_cabelo="#c9552a", roupa="#f0e8da", colete="#a83a45", saia="#2f8f86", sapato="#6b3a26", tam=.94)
    povo = multidao(10, (-3., 3.2, 6.5, 10))
    boom = Explosao((.05, 1.7, .5), BUM, 1.25); linhas = Velocidade(6.88, 1.65); ar = Lascas((0, 1, .3), 0, DURACAO, 40, cores=("#fff6d8", "#ffd98a"), modo="ar", tam=.02)

def quadro(t):
    k = 1. if kit.VERTICAL else .62  # no horizontal a câmera chega mais perto
    if t < 2.15: q = suave(t, 0, 2.15); camera((-.2 - .3 * q, -9.2 * k + 1.5 * q, 1.6), (-.1 - .3 * q, 0, 1.45), 35)
    elif t < 3.5: camera((-.1, -5.7 * k + .25 * (t - 2.15), 1.45), (-.78, 0, 1.62), 48, giro=-.05)
    elif t < 5.3: q = suave(t, 3.5, 5.3); camera((.35 + .15 * q, -5.6 * k, 1.35), (.84, 0, 1.45), 48, giro=.04)
    elif t < 6.88: camera((.5, -8.4 * k + .3 * (t - 5.3), 1.3), (.05, 0, 1.4), 35)
    elif t < BUM: camera((-.55, -4.9 * k + .5 * suave(t, 6.88, BUM), 1.3), (-.76, 0, 1.68), 48, giro=.07, tremor=.012, t=t)
    else: camera((0, -9.6 * k - .6 * suave(t, BUM, 9.4), 1.5), (0, 0, 1.6), 35, tremor=boom.forca(t, 2.2) * .22, t=t)
    susto = suave(t, BUM, BUM + .15); pulo = max(0., 1 - ((t - BUM - .28) / .28) ** 2) * .45 if t > BUM else 0.
    ele.pose(t, -.82 - .35 * susto, 0, pulo, ang=.55 if t < 6.88 else .35, emo=[(0, "raiva"), (5.25, "choque"), (6.8, "furia"), (BUM, "choque")], mao=[(0, "aponta"), (1.7, "abre"), (2.5, "guarda"), (5.25, "solto"), (6.8, "guarda"), (BUM, "alto")], olhar=(.12 * math.sin(t * 2.1), .04 * math.sin(t * 3)), incl=.10 * suave(t, 6.8, 7) * (1 - susto))
    bia.pose(t, .86 + .35 * susto, .05, pulo * .9, ang=-.45, emo=[(0, "tedio"), (3.4, "deboche"), (5.0, "feliz_fechado"), (6.9, "medo"), (BUM, "choque")], mao=[(0, "cintura"), (3.5, "acena"), (4.6, "abre"), (5.5, "cintura"), (6.9, "medo"), (BUM, "alto")], olhar=(-.1 + .1 * math.sin(t * 1.6), .03 * math.sin(t * 2.2)))
    for i, g in enumerate(povo): g.anima(t, z=max(0., math.sin((t - BUM) * 9 - i * .4)) * .22 * susto, mao=[(0, "solto"), (BUM + .05 * i, "alto")], emo=[(0, "neutro"), (BUM, "choque")])
    boom.anima(t); linhas.anima(t); ar.anima(t)
