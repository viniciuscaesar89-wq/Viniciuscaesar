# Projeto editável do reel (HyperFrames)

Esta pasta contém o projeto que gerou `reel-precatorio-v3.mp4`.

- `index.html`: linha do tempo principal, com o vídeo, o áudio, as aproximações de câmera e as cenas.
- `compositions/`: uma cena por arquivo (gancho, relógio, calendário, regra geral, lista, comparativo, cartão final) e as legendas.
- `gerar_composicao.py`: script que gera todas as cenas. Os textos, os tempos e as cores ficam nele.
- O Instagram e o WhatsApp do cartão final são variáveis editáveis (`instagram` e `whatsapp`).

Os dois arquivos de mídia pesados não foram incluídos por causa do tamanho: `assets/clean.mp4` (vídeo cortado e com cor tratada) e `assets/mix.wav` (voz tratada com efeitos sonoros). Para renderizar de novo, coloque esses dois arquivos em `assets/` e rode `npx hyperframes render`.

`legendas.srt` traz a legenda por frase, com os mesmos tempos do vídeo, para importar no CapCut ou no Premiere.

Paleta: creme #F7F0E3 e #FBF5EA, dourado #F5B700 e #A97400, texto escuro #2A2216.
