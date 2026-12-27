"""Personagens FIXOS: os que o usuário pediu para guardar. Todo o resto do elenco muda a cada vídeo."""
from personagem import *

def principal(nome="principal", **troca):
    """Personagem principal: careca, cavanhaque, moletom verde com "?". Qualquer peça pode ser trocada: principal(roupa="#...")."""
    return Personagem(nome, **{**dict(pele="#fbdcc8", cabelo="careca", cor_cabelo="#2c1c1e", iris="#1f7d33", iris2="#d9dc2a", corado=True, barba="cavanhaque", roupa="#1f7a35", moletom=True, estampa="?",
                                      calca="#222a68", sapato="#f7cc14", sola="#e6d3b4", cadarco="#f3e6c8", largo=1.12, olho=1.0, tipo_olho="iris", corpo="chibi", forma=(.535, .51, .555), grosso=1.08), **troca})
