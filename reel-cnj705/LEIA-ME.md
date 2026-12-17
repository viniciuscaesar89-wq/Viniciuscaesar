# Reel: Resolução CNJ 705

Arquivo final: `reel-cnj705.mp4` (1080x1920, 30 qps, 50,5 s, áudio em -14 LUFS).

## O que há neste vídeo
* **Texto atrás de você** ("SEGURO", "705" e "PRECATÓRIO?"): a pessoa foi recortada quadro a quadro com o MediaPipe, e o texto passa por trás da cabeça.
* Visual sóbrio: painéis escuros translúcidos com filete dourado, rótulos espaçados, títulos em peso 800 e detalhes em serifa itálica; entradas suaves, sem tremores nem clarões brancos.
* "ENTROU EM VIGOR", que recolhe para um selo discreto, números rolando até 705 e anéis finos de alcance nacional.
* Quadro econômico com os itens entrando no tempo da fala.
* Assinatura desenhada na tela.
* Checklist do que a resolução traz.
* Trecho em preto e branco com faixas de cinema e letra serifada.
* "MAIS CONFIANÇA" e comparação de propostas (ilustrativa, sem valores).
* Selo "RESPONDE AQUI" e transição circular para o cartão final, sem foto.
* Legendas mais baixas e mais estreitas, na altura do peito, afastadas do rosto.
* Som: voz tratada, trilha original sintetizada baixa sob a voz e efeitos sonoros quase imperceptíveis (10% do volume anterior).

## Arquivos
* `legendas.srt`: legenda da fala com os tempos do vídeo final.
* `projeto-hyperframes/`: cenas editáveis (textos, tempos e cores ficam em `scripts/gen.py`).
* `scripts/`: o fluxo completo.
  * `base.py`: corte, aproximações e cor.
  * `seg.py` e `bmask.py`: recorte da pessoa e máscara do texto atrás.
  * `gen.py`: gera as cenas.
  * `mix.py`: som.
  * `final.sh`: composição final.

O vídeo base tratado (`assets/base.mp4`) não foi incluído por causa do tamanho. Ele é gerado por `scripts/base.py` a partir do vídeo original.

## Capa
* `capa/capa-reel-cnj705.jpg`: capa do Reel (1080x1920), com quadro do próprio vídeo, "705" passando por trás da cabeça e a chamada "VAI ANTECIPAR SEU PRECATÓRIO? Veja o que mudou".
* Os textos ficam dentro do recorte 3:4 que o Instagram mostra na grade do perfil.
* `capa/capa.html`: arquivo de origem da capa (usa o quadro do vídeo e o recorte da pessoa, que não estão no repositório).
