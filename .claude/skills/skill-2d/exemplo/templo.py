"""Exemplo na linha do vídeo de referência: templo enorme, luz entrando, plano aberto, closes, grito e explosão."""
import kit
from kit import *
from elenco import *
from cenario import *
from efeitos import *

D = 1.5; BUM = 8.6 + D; DURACAO = 11.6; IMPACTO = [(BUM, BUM + .1)]
P = lambda ini, *ps: [(p, D + ini + q) for p, q in ps]  # tempos que a ferramenta de voz devolve, somados ao início da fala
FALAS = [
    dict(quem="ele", ini=D + .35, fim=D + 3.5, palavras=P(.1, ("Quem", .27), ("foi", .40), ("o", .53), ("arrombado", .64), ("que", 1.44), ("comeu", 1.64), ("a", 1.92), ("porra", 2.12), ("do", 2.40), ("meu", 2.52), ("pudim?!", 2.72))),
    dict(quem="bia", ini=D + 3.6, fim=D + 6.75, palavras=P(3.4, ("Fui", .23), ("eu,", .56), ("caralho.", .88), ("Tava", 1.68), ("uma", 2.04), ("delícia!", 2.36))),
    dict(quem="ele", ini=D + 6.88, fim=BUM - .05, palavras=P(6.75, ("Filha", .16), ("da", .56), ("puta!", .88))),
]

def monta():
    global ele, bia, tochas, boom, linhas, ar, passos
    novo("ameixa", sol=(-.7, -.5, .75), cor_sol="#ffe2a8"); ceu("#3a2a68", "#6a4a80"); nevoa("#8a5a98", 14, 60, .55)
    chao("#d89a80", "piso", "#c08480", esc=2.4)
    parede(0, 14, 40, 12, c="#c07868", padrao="tijolo", esc=5); glifos(0, 13.85, 24, 7, z=2.6, tam=.9); faixa_mosaico(0, 13.8, 40, 1.7)
    for l in (-1, 1): parede(l * 11, 4, 30, 12, -l * 1.5708, c="#b87070", padrao="tijolo", esc=5)
    for i, (x, y) in enumerate(((-4.6, 3), (4.6, 3), (-4.6, 8.5), (4.6, 8.5), (-9, 5.5), (9, 5.5))): coluna_pintada(x, y, 9, sem=i)
    escadaria(0, 9.6, 5.6); tochas = [Tocha(-2.9, 4.6), Tocha(2.9, 4.6), Tocha(-3.2, 9.2), Tocha(3.2, 9.2)]
    anfora(-3.4, 2.2, 1.5); anfora(-2.6, 2.7, 1., "#7a3c58"); anfora(3.5, 2.3, 1.2, "#2f7f88"); entulho((-6, 6, 1, 6), 26); luz_de_janela((-.2, .2, 1.4), vao=2.7)
    ele = principal("ele")
    bia = Personagem("bia", cabelo="longo", cor_cabelo="#c9552a", roupa="#f0e8da", colete="#a83a45", saia="#2f8f86", sapato="#6b3a26", gola="#e8b03c")
    boom = Explosao((.05, 1.9, .6), BUM, 1.4); linhas = Velocidade(D + 6.88, 1.65); ar = Lascas((0, 2, .4), 0, DURACAO, 60, cores=("#ffe6a8", "#ffc870"), modo="ar", tam=.022, area=(9, 7, 5))
    passos = Lascas((-3.2, 0, .05), .1, 1.2, 24, .35, ("#e8c09a", "#c99a88"), tam=.10)

def quadro(t):
    u, k, z = t - D, (1.45 if kit.VERTICAL else 1.), .0
    if u < .3: q = suave(t, 0, 1.8); camera((-1.2 + .8 * q, -10.5 * k + 1.2 * q, 1.5), (-.5, 2, 2.5), 28)
    elif u < 2.15: q = suave(u, .3, 2.15); camera((-.2 - .3 * q, -6.6 * k + .8 * q, 1.5), (-.15 - .2 * q, 0, 1.4), 35)
    elif u < 3.5: camera((-.2, -4.0 * k + .25 * (u - 2.15), 1.25), (-.78, 0, 1.58), 42, giro=-.06)
    elif u < 5.3: q = suave(u, 3.5, 5.3); camera((.3 + .2 * q, -4.0 * k, 1.35), (.84, 0, 1.45), 42, giro=.04)
    elif u < 6.88: camera((.5, -6.3 * k + .3 * (u - 5.3), 1.2), (.05, 0, 1.45), 35)
    elif t < BUM: camera((-.5, -3.6 * k + .5 * suave(u, 6.88, 8.6), 1.15), (-.74, 0, 1.62), 42, giro=.08, tremor=.012, t=t)
    else: camera((0, -7.6 * k - .8 * suave(t, BUM, BUM + .9), 1.4), (0, .5, 1.9), 30, tremor=boom.forca(t, 2.2) * .22, t=t)
    anda = 1 - suave(t, 1.25, 1.55); x = -4.2 + 3.38 * min(1., t / 1.5) if t < 1.5 else -.82
    susto = suave(t, BUM, BUM + .15); pulo = max(0., 1 - ((t - BUM - .28) / .28) ** 2) * .5 if t > BUM else 0.
    ele.pose(t, x - .45 * susto, 0, pulo, ang=1.35 * anda + (.55 if u < 6.88 else .35) * (1 - anda), anda=anda, passo=t * 11, incl=.12 * anda + .10 * suave(u, 6.8, 7) * (1 - susto),
             emo=[(0, "raiva"), (D + 5.25, "choque"), (D + 6.8, "furia"), (BUM, "choque")], mao=[(0, "solto"), (D, "aponta"), (D + 1.7, "abre"), (D + 2.5, "guarda"), (D + 5.25, "solto"), (D + 6.8, "guarda"), (BUM, "alto")], olhar=(.10 * math.sin(t * 2.1), .04 * math.sin(t * 3)))
    bia.pose(t, .86 + .45 * susto, .05, pulo * .9, ang=-.45, emo=[(0, "tedio"), (D + 3.4, "deboche"), (D + 5., "feliz_fechado"), (D + 6.9, "medo"), (BUM, "choque")],
             mao=[(0, "cintura"), (D + 3.5, "acena"), (D + 4.6, "abre"), (D + 5.5, "cintura"), (D + 6.9, "medo"), (BUM, "alto")], olhar=(-.1 + .1 * math.sin(t * 1.6), .03 * math.sin(t * 2.2)))
    for e in tochas + [boom, linhas, ar, passos]: e.anima(t)
