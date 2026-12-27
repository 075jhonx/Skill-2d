"""Personagens FIXOS: os que o usuário pediu para guardar. Todo o resto do elenco muda a cada vídeo."""
from personagem import *

def principal(nome="principal", **troca):
    """Personagem principal: careca, cavanhaque, moletom verde com "?". Qualquer peça pode ser trocada: principal(roupa="#...")."""
    return Personagem(nome, **{**dict(pele="#ffe9dc", cabelo="careca", cor_cabelo="#1e1416", iris="#0f6a34", iris2="#e6e02a", corado=True, barba="cavanhaque", roupa="#1f7a35", moletom=True, estampa="?",
                                      calca="#222a68", sapato="#f7cc14", sola="#e6d3b4", cadarco="#f3e6c8", largo=1.10, tipo_olho="iris", corpo="heroi", forma=(.52, .50, .54), bochecha=1., grosso=1.0,
                                      rosto=dict(cx=.465, w=.215, h=.215, by=-.24, pr=(.170, .188), my=-.72, sz=.17, oz=-.36, bw=.20)), **troca})

def palito(nome="palito", **troca):
    """Roteiro "filho perdido de Odin": 16 anos, magro, cabelo claro bagunçado, avental de couro grande demais e a pedra no pescoço."""
    return Personagem(nome, **{**dict(pele="#ffe2cc", cabelo="rebelde", cor_cabelo="#f0d58a", cor_sob="#8a5a2a", iris="#1c5f9c", iris2="#7fe0ff", corado=True, roupa="#ece2cc", calca="#5a4438", sapato="#5a3a28", sola="#33221c", cadarco="#c9a878", avental="#8a5230", pedra="#9aa0aa",
                                      corpo="rapaz", largo=.90, grosso=.80, forma=(.50, .49, .56), bochecha=1.25, rosto=dict(cx=.43, w=.225, h=.275, by=-.22, pr=(.190, .250), my=-.78, sz=.075, oz=-.26, bw=.22)), **troca})
