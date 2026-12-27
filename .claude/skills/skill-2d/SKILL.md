---
name: skill-2d
description: Cria animação com cara de desenho 2D, feita em 3D no Blender com contorno e sombra de desenho, para shorts (1080x1920) e vídeos longos (1920x1080), com efeitos 3D (explosão, fumaça, magia, impacto), emoções exageradas, palavrão liberado e estilo copiado das referências que o usuário mandar. Tem modo fan-art para personagens famosos. Use quando o usuário digitar /skill-2d, pedir desenho animado, animação 2D, cartoon, fan-art animada, vídeo "igual a esse" em 2D, ou mandar imagem ou vídeo de referência de um estilo 2D para guardar ou imitar.
---

# Skill 2D

Regra da casa: **parece desenho, mas é 3D pintado**. As referências do usuário são assim: sombra dura em 2 tons, contorno por fora, rosto desenhado chapado, câmera andando dentro do cenário.

Antes de roteirizar ou animar, leia `referencias/camadas.md`: corte, câmera, corpo, luz, efeito, som e roteiro, medidos em três vídeos que o usuário mandou.

O personagem principal dele é `principal()`, em `motor/elenco.py`, com o corpo `heroi`. O usuário aprovou seguir com ele e pode pedir ajuste. `corpo="chibi"` segue a folha original, mais baixinha.

Escolha pelo pedido:

- Mandou imagem ou vídeo de referência: parte 1.
- Pediu um vídeo: parte 2 (use a parte 1 antes, se vier referência nova).
- Pediu personagem famoso: parte 2 com as regras do modo fan-art.

## 1. Aprender o estilo de uma referência

O alvo é ficar quase igual no estilo, então meça em vez de descrever de memória.

1. Vídeo: tire quadros e cortes, e olhe-os.
   ```bash
   ffmpeg -i REF -vf "fps=2,scale=480:-1,tile=5x4" folha_%02d.png
   ffmpeg -i REF -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o "pts_time:[0-9.]*"
   ```
   Num movimento importante, tire todos os quadros daquele segundo: é ali que se vê se anima em 1, 2 ou 3 quadros, onde estica e quanto antecipa.
2. Imagem: amplie rosto, mão e contorno. Pegue as cores do arquivo, não no olho.
3. Grave `estilos/<nome>.md` com:
   - **Traço**: espessura (em relação à cabeça), cor, irregularidade.
   - **Corpo**: cabeças de altura, formas, mãos, olhos, boca, cabelo.
   - **Cor**: hex de pele, roupa, céu, chão; tipo de sombra.
   - **Emoções**: como cada uma aparece no rosto e no corpo.
   - **Movimento**: quadros por pose, estica e achata, tremor, piscada.
   - **Câmera e ritmo**: segundos por corte, zoom, quando treme.
   - **Efeitos**: quais, tamanho, duração.
   - **Texto e som**: legenda, tom da fala, música, silêncio.
   - **Não fazer**: o que quebra o estilo.
4. Desenhe um personagem parado e ponha lado a lado com a referência numa imagem só. Ajuste até a diferença ficar pequena e mostre ao usuário.

Estilos prontos em `motor/kit.py` (`ESTILOS`): `ameixa` (contorno grosso escuro, sombra roxa), `roxo` (contorno e rosto roxos) e `pintado` (linha fina, íris brilhante, sombra lilás). Estilo e cenário são independentes: qualquer um combina com qualquer outro.

## 2. Fazer o vídeo

1. **Roteiro.** Fala, ação, emoção e tempo de cada cena. Mostre ao usuário antes de gastar crédito com voz.
   - Short: o problema aparece até 2 s, uma virada a cada 3 a 5 s, 15 a 60 s no total, final que emenda no começo.
   - Longo: gancho nos primeiros 15 s, blocos de 1 a 2 min, cada um com sua virada. Não estique um short.
2. **Cena.** Copie um arquivo de `exemplo/` para a pasta do vídeo e reescreva. Longo: um arquivo por bloco.
   - O cenário nasce do tema do roteiro: monte com as peças de `motor/cenario.py` e crie as que faltarem. Respeite a escala escrita no topo desse arquivo: cenário pequeno estraga o estilo.
   - O elenco muda a cada vídeo. Fixos são só os de `motor/elenco.py`, que o usuário pediu para guardar; `principal()` é o personagem principal dele.
3. **Voz.** Uma voz por personagem, na ferramenta de voz disponível, com o palavrão inteiro. Junte num arquivo só, nos tempos de `CENA.falas`. Transcreva o resultado para conferir se nada foi suavizado e para preencher `palavras: [{p, ini}]` na legenda.
4. **Foto antes de filme.** Confira um quadro de cada corte, de cada emoção e o auge de cada efeito.
   ```bash
   python motor/render.py CENA.py foto.png --foto 2.5 --rapido
   ```
5. **Render.** Precisa de `pip install bpy` e de `ffmpeg`.
   ```bash
   python motor/render.py CENA.py saida.mp4 --audio mix.wav --voz voz.wav            # short
   python motor/render.py CENA.py saida.mp4 --longo --audio mix.wav --voz voz.wav    # longo
   ```
   `--audio` vai para o vídeo; `--voz` só move a boca. `--rapido` sai em metade do tamanho, para aprovar antes. `--de` e `--ate` rendem um trecho. Em 4 núcleos, um quadro inteiro leva uns 5 s: 10 s de vídeo dão perto de meia hora. Vídeo longo pede GPU: `--gpu` usa todas as placas NVIDIA (um processo por placa), por exemplo no Kaggle.
6. **Confira** uma folha de quadros do arquivo final: boca, legenda e efeito no tempo certo, nada cobrindo rosto na hora da fala. O script já confere tamanho e número de quadros.

### O que o motor tem

- `personagem.py`: `Personagem(...)`, `EMOCOES`, `POSES` e `multidao(...)`. `pose(t, emo=[(instante, nome)], mao=[(instante, nome)], anda, passo, ...)`.
- `cenario.py`: casa, muro de pedra, árvore, coluna, arco, tocha, escadaria, barraca, bandeirinhas, luz de janela etc.
- `mar.py`: `Mar` (tempestade que vira espelho), `Barco`, `Vara`, `Serpente`, `Chuva`, `Raio`. Em `kit.py`, `ceu_abre` faz um buraco crescer num céu e mostrar outro. Tudo junto em `exemplo/odin_cena1.py`; o som sintetizado dela está em `exemplo/odin_cena1_som.py`.
- `efeitos.py`: `Explosao`, `Impacto`, `Coluna` (magia), `Estrela`, `Velocidade`, `Lascas`. Crie em `monta()`; em `quadro(t)`, chame `.anima(t)` depois de `camera(...)`.
- Na cena, `IMPACTO=[(ini, fim)]` deixa o quadro preto e branco; `DRAMA=[(ini, fim)]` deixa azul e preto, só com o vermelho.
- Tudo depende só de `t`. Use `sorte(n)` em vez de `random`, senão o vídeo pisca.

### Linguagem e emoção

- Palavrão solto, como se fala na rua, na voz, na legenda e na tela. Sem bipe nem asterisco, salvo se o usuário pedir.
- Guarde o mais pesado para a virada; em toda frase ele perde a graça.
- Emoção é exagerada e muda de estalo: antecipa, estoura, segura. O corpo reage junto com o rosto.
- Briga, sangue de desenho e humor negro valem.
- O xingamento mira o personagem ou a situação, não raça, religião, orientação, gênero ou deficiência. Sem conteúdo sexual visual.
- Lembre uma vez que palavrão pesado pode limitar alcance e monetização.

### Quanto copiar

**Modo normal.** Copie traço, paleta, ritmo, câmera, tipo de piada e jeito de animar. Personagem, roteiro e falas são novos, e áudio e quadros do outro criador não entram no vídeo.

**Modo fan-art.** O personagem famoso pode sair fiel: rosto, roupa, cores, pose e golpes conhecidos.
- Redesenhe em código; não cole quadro, música nem áudio da obra.
- Conte uma cena nova, em vez de refazer uma cena inteira da obra.
- Use voz própria no espírito do personagem, sem clonar a do dublador.
- Ponha "fan-art, não oficial" na descrição, sem logo que faça parecer oficial.
- Avise uma vez que o dono da obra pode derrubar ou desmonetizar, mesmo com o aviso.
- Vale para personagem de ficção. Pessoa real não entra em situação humilhante, sexual ou que passe por fato.
