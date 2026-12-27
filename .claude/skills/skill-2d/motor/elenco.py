"""Personagens FIXOS: os que o usuário pediu para guardar. Todo o resto do elenco muda a cada vídeo."""
from personagem import *

def principal(nome="principal", **troca):
    """Personagem principal: careca, cavanhaque, moletom verde com "?". Qualquer peça pode ser trocada: principal(roupa="#...")."""
    return Personagem(nome, **{**dict(pele="#ffe9dc", cabelo="careca", cor_cabelo="#1e1416", iris="#0f6a34", iris2="#e6e02a", corado=True, barba="cavanhaque", roupa="#1f7a35", moletom=True, estampa="?",
                                      calca="#222a68", sapato="#f7cc14", sola="#e6d3b4", cadarco="#f3e6c8", largo=1.10, tipo_olho="iris", corpo="heroi", forma=(.52, .50, .54), bochecha=1., grosso=1.0,
                                      rosto=dict(cx=.465, w=.215, h=.215, by=-.24, pr=(.170, .188), my=-.72, sz=.17, oz=-.36, bw=.20)), **troca})
