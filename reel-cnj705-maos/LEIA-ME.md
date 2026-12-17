# Reel: Resolução CNJ 705 com conteúdo nas mãos

Arquivo final: `reel-cnj705-maos.mp4` (1080x1920, 30 qps, 50,5 s, áudio em -14 LUFS).

## O que há de novo neste vídeo
* **Texto atrás de você** ("SEGURO", "705" e "PRECATÓRIO?"): a pessoa foi recortada quadro a quadro com o MediaPipe, e o texto passa por trás da cabeça.
* **Conteúdo preso às mãos** com rastreamento real (MediaPipe Hands, 21 pontos por mão, em todos os quadros):
  * mira dourada no dedo e itens do quadro econômico que saem da mão e voam para o cartão;
  * linha de verificação ligando as duas mãos no trecho "verificação se existe acordo direto vigente";
  * moeda "R$" acompanhando o dedo em "pagamento direto na conta do titular";
  * palavra "CONFIANÇA" esticada entre as duas palmas;
  * balão "RESPONDE AQUI" saindo do dedo.
* **Trocas de estética:** carimbo "EM VIGOR", números rolando até 705, anéis de alcance nacional, assinatura desenhada, checklist, trecho em preto e branco com faixas de cinema e letra serifada, comparação de propostas (ilustrativa, sem valores) e transição circular para o cartão final.
* Som: voz tratada, efeitos sincronizados e trilha original sintetizada, baixa sob a voz.

## Arquivos
* `legendas.srt`: legenda da fala com os tempos do vídeo final.
* `projeto-hyperframes/`: cenas editáveis (textos, tempos e cores ficam em `scripts/gen.py`).
* `scripts/`: o fluxo completo.
  * `base.py`: corte, aproximações e cor.
  * `hands.py` e `maos-rastreadas.json`: rastreamento das mãos.
  * `seg.py` e `bmask.py`: recorte da pessoa e máscara do texto atrás.
  * `gen.py`: gera as cenas.
  * `mix.py`: som.
  * `final.sh`: composição final.

O vídeo base tratado (`assets/base.mp4`) não foi incluído por causa do tamanho. Ele é gerado por `scripts/base.py` a partir do vídeo original.
