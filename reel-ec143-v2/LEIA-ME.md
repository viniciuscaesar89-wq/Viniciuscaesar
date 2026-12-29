# Reel EC 143, versão 2: janela e fio dourado

Arquivo final: `reel-ec143-v2.mp4` (1080x1920, 30 qps, 98 s). Mesma cor de imagem e mesmo som de voz da versão em `reel-ec143/`.

## Linguagem visual
* Cenário editorial em papel creme, com tipografia da família da logo.
* A imagem do apresentador é uma janela que muda de lugar e tamanho: tela cheia, embaixo, em cima, à esquerda, à direita e em arco.
* Cortes secos de enquadramento no ritmo das frases e fio dourado nas passagens.
* Cenas: previsão de pagamento que se apaga, duas figuras na mesma mesa, documento com marca-texto e carimbo, câmera percorrendo a fila, moeda entre gerações, mergulho pelo número 143, documento em revisão, repasse interrompido, régua sem fim, calendários, mapa OAB e STF, chave que liga a tela dourada, salvar e enviar, proposta com desconto, Direct.
* Fechamento com a logo assinada; a janela se transforma no arco do cartão.

## Refazer os motions
`python3 scripts/gen3.py projeto-hyperframes scripts/cortes.json scripts/words.json scripts/logo.json scripts/fechamento.html`
(o vídeo de base, gerado por `base.py`, não está no repositório)
