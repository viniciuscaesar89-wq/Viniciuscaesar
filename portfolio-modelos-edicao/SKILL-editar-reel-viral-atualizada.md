---
name: "editar-reel-viral"
description: "Use quando o usuário enviar um vídeo (bruto ou já editado) para transformar em Reel vertical no estilo dos modelos de referência: motion graphics, legendas dinâmicas, cards de apoio e headlines cinéticas."
---

# Editar Reel viral (estilo motion graphics)

Alvo de qualidade: os cinco vídeos de referência do usuário (dailton_rolim, tiagolemoxx x2, oandrenuneu e o anúncio de fillrocha, modelo 05). Cada vídeo novo deve ser tratado mirando esse padrão. O impacto vem de tres camadas: captacao cinematografica, tipografia/graficos em motion e legenda dinamica.

## Regra inegociavel de fidelidade
- Nunca inventar dado, fala, jurisprudencia, numero, prazo, print ou depoimento.
- Transcrever e legendar SOMENTE o que estiver nitido no audio; trecho inaudivel vira card grafico ou pede-se a transcricao ao usuario.
- Usar apenas provas e materiais reais fornecidos pelo usuario. Antes de finalizar, confirmar a transcricao dos trechos nitidos e os dados reais exibiveis.
- Nao usar travessoes em textos de tela nem nas mensagens.

## Fluxo a cada video
1. Inspecionar o arquivo (ffprobe) e extrair frames para entender enquadramento, movimento de camera e conteudo.
2. Transcrever a fala para sincronizar elementos. HuggingFace, CDN da OpenAI e alphacephei estao bloqueados pelo proxy; usar sherpa-onnx (PyPI) com modelo Whisper baixado de releases do GitHub (k2-fsa/sherpa-onnx, assets asr-models), que e host permitido. Modelos tiny/base/small/medium/large-v3; o large-v3 e mais preciso mas lento em CPU. Audio de estudio transcreve bem; audio de campo distante costuma sair incoerente, entao legendar so o que for consistente entre modelos.
3. Quebrar a fala em blocos de 1 ideia por frase, com tempos.
4. Para cada bloco, escolher a camada visual que o ilustra (headline, card, HUD, mockup, numero, lista).
5. Montar em tres zonas para nunca cobrir o rosto: TOPO (headline, acima da cabeca), MEIO (apresentador + graficos sobre area limpa como o peito), BASE (legenda).
6. Nunca deixar a tela parada: a cada 1 a 2 s algo entra, muda ou reage a fala.
7. Revisar frames renderizados antes de entregar.

## Especificacao de estilo (mirando as referencias)

### Captacao (quando orientar o usuario a gravar)
Luz key suave no rosto + 1 ou 2 luzes coloridas de fundo/recorte (neon). Fundo controlado com profundidade. Enquadramento centralizado com sobra acima da cabeca e nas laterais. Microfone de lapela/direcional. Falar em blocos curtos, uma ideia por frase, com gestos.

### Ritmo
Gancho nos 2 primeiros segundos (headline grande + promessa/pergunta). Viradas de secao a cada 3 a 6 s. Cortes limpos e microzooms (punch-in) sincronizados a fala. Fechar com CTA real.

### Tipografia cinetica (protagonista)
Headline por frase em dois niveis: palavra-gancho menor em cima + palavra-chave GIGANTE embaixo. Caixa alta, sem serifa pesada (Anton/Montserrat/Poppins Bold), com profundidade, gradiente e brilho na cor de marca. Trocam ao longo de todo o video. Quando possivel, efeito "texto atras" (headline passa atras do apresentador, via mascara/rotoscopia). Easing suave; palavra-chave pode dar scale pop.

### HUD e rastreamento (nivel avancado)
Chips de processo no topo/lateral (01 Transcricao, 02 Cortes, Edicao concluida). Elementos com motion tracking (pontos/caixas no rosto e maos, rotulos que grudam no gesto, mockups que seguem a mao). Waveform reagindo a voz. Troca de fundo/cenario. Camadas 3D/parallax.

### Graficos de apoio
Cards de conceito, comparativos lado a lado (inclusive com miniaturas), checklists com marcacao, numeros grandes, listas que entram item a item, mockups flutuantes (celular, PDF, aula, print). Entrada/saida animadas, longe do rosto.

### Legendas
Palavra por palavra ou blocos de 2 a 4 palavras, sincronizados. Centro-inferior, bold branca com contorno, palavra-chave na cor de marca. Mais discreta quando a headline do topo carrega a cena.

### Transicoes e som
Transicoes limpas (varredura, flash, zoom, whip pan) sempre com whoosh. Pop sutil a cada legenda/elemento. Voz tratada e normalizada (~-14 LUFS). Trilha so se liberada.

### Cor e marca
Grade cinematografica coerente com a luz. Paleta consistente em headlines, cards, HUD e barras. Lower-third com nome/funcao, barra de progresso, selo de seguir, card final animado com CTA e contato reais.

## Modelo 05 (fillrocha): o video como prova do produto
- Cada promessa da fala aparece demonstrada na tela no mesmo segundo (fala "rastreamento do rosto" e o rastreamento surge).
- Trocar de estetica a cada 1,5 a 3 s, nao so de plano: tecnica monoespacada, revista (caixa alta + script italico + "PAR Nº 01"), rabisco manual vermelho, colagem com letras de recorte, cartaz esportivo com faixa diagonal, P&B zen com serifa italica pequena, HUD de rastreamento, neon.
- Imagem neutra (P&B ou dessaturada) e um unico acento de cor por cena nos grafismos.
- Microtipografia tecnica em monoespacada: rotulos e contadores ("+ ELEMENTOS ×41", "VARRENDO 100%", "13 ARTICULACOES"), cantoneiras e miras de canto.
- Sons visiveis: ondas em fita orbitando o corpo com rotulos em pilula (SWISH, VIDRO, IMPACTO).
- Demonstracao de plataforma com o apresentador em circulo (PiP) com aro na cor da marca; cards caindo em cascata ate a grade.
- Respiros sem grafismo depois de blocos densos (plano zen, push-in longo, quebra de objecao so com fala).
- CTA em neon que pisca e acende, posicionado logo acima do botao nativo da plataforma; no acendimento total a imagem vira P&B e o neon troca de cor.
- Sem legenda continua no original; nos nossos videos manter legenda dinamica e usar texto de design so nas palavras-chave.
- Analise completa: portfolio-modelos-edicao/modelo-05-texto-atras-ia/ANALISE.md no repositorio.

## Notas tecnicas de execucao (toolchain deste ambiente)
- Base: ffmpeg + Pillow (cards PNG) + ASS/libass (headlines e legendas) + fontes Poppins em /usr/share/fonts/truetype/google-fonts.
- Cards como PNG transparente (Pillow, rounded_rectangle). Ao sobrepor PNG no ffmpeg, carregar com `-loop 1 -framerate N` senao o `fade` por tempo nao ativa (quadro unico em t=0 fica invisivel).
- Zoom/punch dinamico: usar `zoompan` (nao `crop` com w/h variavel, que quebra com "Error reinitializing filters"). Em zoompan, tempo = in/fps.
- ASS: timecodes obrigatoriamente no formato H:MM:SS.cc. Animar com \fad, \t (scale pop), \move, \pos; vetores com \p1; cor em &HBBGGRR. Caixa automatica em texto usa BorderStyle=3.
- SFX sinteticos: whoosh = ruido rosa com bandpass + envelope; pop = seno curto com decay. Misturar com adelay + amix:normalize=0, abaixo da voz.
- Grade sugerida: eq (contrast ~1.08, saturation ~1.15), colorbalance leve, unsharp, vignette.
- Entregar com SendUserFile; audio final em 48 kHz AAC.

## Niveis de execucao (deixar claro qual foi entregue)
- Nivel 1 (programatico, este ambiente): grade, legenda sincronizada, cards, headlines 2D animadas, som, barra de progresso.
- Nivel 2 (CapCut Pro): + tipografia 3D, rastreio basico, texto atras com mascara.
- Nivel 3 (After Effects / motion designer): + HUD de processo, tracking avancado, troca de fundo, 3D real.
Tipografia 3D real, tracking que segue rosto/maos, troca de fundo e texto-atras com rotoscopia NAO sao reproduziveis no Nivel 1; quando o usuario pedir esse acabamento, entregar o Nivel 1 e tambem o pacote editavel.

## Entrega
MP4 1080x1920. Quando util, pacote editavel (roteiro/copy, legendas .srt/.ass, cards PNG, especificacao de cor/marca, roteiro visual plano a plano) para finalizacao em CapCut/After Effects. Oferecer 1 variacao do gancho e versao com/sem legenda queimada.