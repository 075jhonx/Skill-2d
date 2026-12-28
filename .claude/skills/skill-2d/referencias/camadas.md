# Três vídeos de referência, por camada

Medido nos vídeos inteiros (15 a 17 min cada, 1920x1080, 30 qps), plano por plano. Copie a técnica. Personagem, história, fala e áudio deles não entram nos nossos vídeos (só no modo fan-art, e com as regras dele).

- **V1 "academia"**: português, narrado, frente em 3D com linha fina sobre fundo pintado. Estilo `pintado`.
- **V2 "castelo"**: inglês, tudo em 3D, cor forte, contorno grosso de pincel. Estilo `ameixa`.
- **V3 "templo"**: inglês, tudo em 3D, luz quente contra sombra roxa. Estilo `ameixa`.

## 1. Montagem

| | V1 | V2 | V3 |
|---|---|---|---|
| Planos | 598 | 565 | 535 |
| Duração mediana do plano | 1,4 s | 1,6 s | 1,7 s |
| Nove em cada dez planos duram até | 2,6 s | 2,8 s | 3,2 s |
| Planos com menos de 1 s | 26% | 23% | 18% |
| Planos com mais de 5 s | quase nenhum | 1% | 2% |
| Cortes por minuto | 28 a 58 | 31 a 44 | 20 a 44 |

- Corte seco quase sempre. Transição é exceção: clarão claro (V1), tela preta de um instante (V2).
- O ritmo acelera na luta (58 cortes por minuto no auge do V1) e respira na conversa íntima (cerca de 30).
- Sequência que se repete: plano aberto que situa, close em quem fala, detalhe (pé, mão, objeto), reação de quem ouviu.
- Reação de grupo entre dois closes: três a cinco figurantes na mesma emoção.
- Inserto resolve informação sem fala: caderno, celular, relógio, placa, calendário.
- Contagem ou repetição vira série de planos de menos de 1 s com o mesmo enquadramento (V2 aos 83 s e aos 844 s).

## 2. Câmera

| | V1 | V2 | V3 |
|---|---|---|---|
| Câmera parada | 87% | 8% | 2% |
| Aproxima | 4% | 49% | 56% |
| Afasta | 6% | 37% | 39% |
| Gira mais de 2 graus | 2% | 35% | 63% |
| Velocidade do zoom | 2,7%/s | 5,9%/s | 10,2%/s |

Percentual dos planos em que deu para medir (96%, 61% e 42%): os de ação forte do V2 e V3 ficaram de fora, então neles a câmera mexe ainda mais.

- **Escolha um modo por vídeo.** Modo V1: câmera parada, a troca de plano faz o movimento. Modo V2/V3: nunca parada, sempre um avanço ou recuo lento mais um giro leve.
- Altura do olho do personagem ou abaixo dela. Vista de cima só para mostrar tamanho ou solidão.
- Close: cabeça ocupa de metade a dois terços da altura. Conversa a dois: os dois da cintura para cima, um pouco virados um para o outro.
- Por cima do ombro, com a nuca desfocada ou cortada na borda (V1 aos 401 s, V3 aos 912 s).
- Olho de peixe leve em câmera subjetiva: guidão, celular, pés (V2).

## 3. Personagem

| Parte da altura total | V1 | V2 e V3 |
|---|---|---|
| Cabeça | 29% | 36% |
| Tronco | 30% | 32% |
| Perna | 40% | 32% |

Medido com régua em quadros de corpo inteiro. No V2 o adulto tem quase a mesma divisão da criança: muda a altura total e a roupa.

- Está em `CORPOS`, no `motor/personagem.py`. O personagem principal do usuário usa `chibi` (cabeça 50%), medido na folha dele.
- Braço tem tamanho fixo e dobra no cotovelo. Parado, a mão para no alto da coxa.
- V1: cabeça bola lisa, olho alto com íris quase sem branco, dois brilhos, vinco fino na pálpebra, risquinhos no rubor, nariz mínimo, boca pequena.
- V2/V3: branco do olho em meia-lua, pupila oval preta cortada pela pálpebra reta, sobrancelha em arco solta da cabeça. Pálpebra a meio é o neutro do herói.
- Cabelo: V1 em gomos com faixa de brilho em zigue-zague; V2 em massa única com poucas pontas.
- Cada um tem uma cor dominante e um objeto (cachecol, óculos, coroa, laço). Dá para reconhecer só pela silhueta.
- Figurante: mesmo uniforme, muda pele e cabelo. A multidão repete os mesmos modelos.

## 4. Atuação

- **V1 é pose, não animação.** 54% dos quadros são idênticos ao anterior: a pose troca em 2 a 4 quadros e fica dura, só a boca alterna. É barato e funciona, porque o corte vem antes de cansar. O estilo `pintado` faz isso sozinho (`segura`).
- V2 e V3 se mexem quase sempre (15% e 8% de quadros parados): respiração, cabelo, roupa, peso.
- Emoção por símbolo: gota de suor, lágrima presa no olho, boca em zigue-zague, riscos de tensão na testa, rosto que escurece ou azula de cima para baixo, olho em estrela.
- Mudança forte: olho cresce e pupila encolhe, segura, e só então vem a fala.
- O herói reage pouco e os outros exageram. A graça sai desse contraste.
- Uma ação de corpo por plano: ajoelhar, amarrar a bota, segurar o rosto.

## 5. Cenário

- V1: **pintura parada** com foco suave, e só a frente em 3D (mesa, mureta, trono, cama). O chão pintado tem reflexo falso embaixo dos pés. Use `Fundo` e `SombraChao`. Pouco mais de dez lugares sustentam os 15 minutos, com recorte, hora do dia e brilho diferentes.
- V2 e V3: tudo em 3D e grande. Porta passa da cabeça, coluna tem três vezes a altura do herói.
- Paleta por lugar, para o espectador saber onde está sem fala. V1: academia verde, céu dos deuses rosa e dourado, quarto marrom, cosmos roxo. V2: pátio azul e verde, sala amarela, salão verde com xadrez roxo, rua do vilão cinza. V3: templo rosa e roxo, tesouro dourado, água azul.
- O fundo perde contraste e detalhe perto do rosto. Primeiro plano escuro na borda dá profundidade.
- O lugar conta a história: placa, retrato, relógio, sala vazia no fim.

## 6. Luz e cor

- Sombra nunca é preta: roxa ou azulada. Luz creme.
- V1: sombra em meia-lua fina na cabeça, do lado oposto ao sol, e luz de borda clara. V2/V3: sombra dura e grande, com a forma de coisas de fora do quadro.
- Hora do dia marca o ato: manhã azul, tarde laranja, noite azul, conflito vermelho.
- Cor como poder: o cinza se espalha e uma única cor sobra (V2, dos 684 aos 708 s); o quadro todo fica vermelho na raiva do V1 (708 s). Use `DRAMA`.
- Tela quase preta com uma luz só no personagem para solidão (V1 aos 635 s).

## 7. Efeitos

| Efeito | Como é | No motor |
|---|---|---|
| Palavra na tela | entra em 3 quadros passando do ponto, raios por 0,3 s, segura 0,9 s, some subindo | `Grito` |
| Número de poder | cresce até encher a tela, círculo em volta | `Grito` em série |
| Explosão | bolas de fumaça com volume, cacos coloridos, anel baixo no chão | `Explosao` |
| Magia | lascas alongadas que saem do corpo e sobem, anel no chão | `Lascas`, `Coluna` |
| Pisada | cilindro de luz, pedras subindo, rachadura clara | `Coluna` e `Explosao` pequena |
| Brilho de estalo | estrela de 4 a 6 pontas que lava o quadro por 2 ou 3 quadros | `Estrela` |
| Susto | linhas de velocidade nas bordas, olho enorme | `Velocidade` |
| Impacto | anel duplo que abre em 0,3 s, pedrinhas, quadro sem cor | `Impacto` e `IMPACTO` |
| Chuva de projéteis | centenas de riscos claros, reação do grupo embaixo | `Lascas` modo `cai` |
| Virar pedra | mancha clara sobe pelo corpo e atrás dela fica cinza | falta fazer |
| Água | mar em 3 tons com veios claros, espuma em bolas, gotas em disco | falta fazer |
| Entrar no desenho da parede | o personagem vira 2D chapado dentro do mural | falta fazer |

- O efeito sempre pinta a cena e sempre tem reação logo depois.
- Antes do estouro grande há meio segundo de quietude.

## 8. Som

| | V1 | V2 | V3 |
|---|---|---|---|
| Palavras por minuto de vídeo | 88 | 177 | 150 |
| Volume médio (LUFS) | -14,0 | -15,4 | -14,0 |
| Variação de volume (LU) | 4,4 | 3,4 | 3,1 |
| Subidas bruscas de volume por minuto | 35 | 58 | 66 |
| Silêncios com mais de 0,3 s | 26 | 51 | 105 |

- Mire em **-14 LUFS, pico até -1 dB**.
- V1 respira: frase de 4 palavras, 1,2 s, pausa de meio segundo. V2 quase não para de falar. V3 usa frase curta com muito silêncio pequeno.
- No V2 e no V3 o volume sobe mais perto do corte do que em outro ponto: som de passagem ou pancada costuma colar na troca de plano. No V1 quase não há diferença.
- No V3 metade dos cortes cai junto do começo de uma fala; no V1, um terço, com o corte um pouco antes da voz.
- Meio segundo a um segundo de silêncio antes da revelação ou logo depois da pancada (V1 aos 500 s).
- Som de cada efeito não foi separado: só a voz foi transcrita e o volume medido. Não invente nome de som que não foi ouvido.

## 9. Roteiro

Os três seguem a mesma receita:

1. **Narrador fala com "você"**, no presente. O espectador é o herói. As falas dos personagens entram cortando a narração.
2. **Começa no meio da ação**, sem apresentação: em até 10 s já há perigo ou poder absurdo.
3. **Mal-entendido ou segredo** que move tudo, dito em menos de 1 min: o deus que ninguém reconhece, o entregador confundido com o vilão, o treino escondido do pai.
4. **Herói seco, mundo exagerado.** Frase banal para coisa enorme.
5. **Objeto bobo que volta** quatro ou mais vezes e muda de sentido: a bota desamarrada, a caixa de pizza, o nó. No fim ele resolve a história.
6. **Regra dita cedo e cobrada no fim.** Uma frase de treino, repetida na hora decisiva.
7. **Uma pessoa que diz a verdade** e desmonta o herói. É daí que vem a emoção.
8. **Queda perto dos 3/4 do vídeo**: perda real, silêncio, cor que some. Depois a virada, vencida pelo laço e não pela força.
9. **Fecho repetindo uma frase do começo** com outro peso. V2 e V3 terminam com uma escolha para o comentário (ficar ou sair, prender ou soltar).

Para short: use 2, 4, 5 e 9. Uma piada, um objeto, uma volta.
