# Referências do treino e do simulado

Base científica e código aberto usados no molde. Consultar antes de mudar a mecânica dos jogos.

## Como se aprende (por que os jogos são assim)

- Dunlosky et al. (2013), *Improving Students' Learning With Effective Learning Techniques*, Psychological Science in the Public Interest. Prática de teste e prática distribuída são as técnicas de maior utilidade; reler e grifar, as de menor.
- Weinstein, Madan e Sumeracki (2018), *Teaching the science of learning*, Cognitive Research: Principles and Implications. https://cognitiveresearchjournal.springeropen.com/articles/10.1186/s41235-017-0087-y
- Agarwal, Nunes e Blunt (2021), *Retrieval practice consistently benefits student learning*, Educational Psychology Review. https://link.springer.com/10.1007/s10648-021-09595-9
- Carpenter, Pan e Butler (2022), *The science of effective learning with spacing and retrieval practice*, Nature Reviews Psychology. https://www.nature.com/articles/s44159-022-00089-1
- Revisão sobre heterogeneidade (2024): espaçamento, recuperação e intercalação nem sempre garantem ganho; a intercalação às vezes some ou se inverte. https://pmc.ncbi.nlm.nih.gov/articles/PMC10950551
- Sailer e Homner (2020), *The Gamification of Learning: a Meta-analysis*, Educational Psychology Review: efeitos pequenos e significativos em resultados cognitivos e motivacionais. https://link.springer.com/article/10.1007/s10648-019-09498-w

Decisões que saem daí:
- todo jogo exige lembrar e montar, não reconhecer;
- desafios de temas diferentes vêm misturados, mas o filtro por tema continua disponível;
- o que foi errado volta antes (FSRS);
- pontos e sequência de acertos, sem fantasia elaborada; cronômetro só quando o usuário liga.

## Graça no jogo (game feel)

- Jonasson e Purho (2012), *Juice it or lose it*: o mesmo jogo fica muito melhor só com camadas de resposta (cor, animação, som, partículas, tremida). https://www.youtube.com/watch?v=Fy0aCDmgnxg
- Contraponto: efeito demais esconde o que importa no jogo. Por isso aqui cada efeito marca acerto, erro ou sequência, e nada pisca sem motivo. https://arxiv.org/abs/2011.09201

## Recompensa (cartas)

- Megabonk: baú que custa mais a cada abertura e raridade anunciada pela cor. Daí a caixa com custo crescente e teto, e o brilho que sobe de cor a cada tremida.
- Visual de PS1 por shader, técnica difundida pela cena de jogos indie retrô (Haunted PS1): vértice arredondado para a grade da tela, UV multiplicada e dividida por w para perder a correção de perspectiva, cor reduzida a 5 bits por canal com matriz de Bayer 4x4, textura com filtro NEAREST e resolução baixa ampliada com `image-rendering: pixelated`. Névoa por profundidade e luz somada (blend ONE, ONE) dão o toque de PS2. Three.js foi descartado: a biblioteca minificada tem centenas de KB para uma cena de vinte caixas.
- Sons da caixa por síntese: sino aditivo com parciais inarmônicos (razões 1; 2,76; 5,4; 8,93, a série clássica de sino), vozes de bicho com oscilador ou ruído passando por filtro passa-faixa que desliza (formante), mais vibrato. Nenhum arquivo de áudio.
- Proteção contra azar (pity), comum em jogos de coleção: depois de uma sequência sem carta rara, a próxima garante uma, para a sorte não desanimar.
- Fotos do iNaturalist com licença CC BY, CC BY-NC, CC BY-SA ou CC BY-NC-SA; o verso de cada carta credita autor e licença e avisa que os figurinos foram desenhados sobre a foto. Uso de estudo pessoal, sem fins comerciais. O Wikimedia Commons recusou o download em lote (erro 429).

## Código aberto

- ts-fsrs 5.4.2 (MIT), Open Spaced Repetition: agenda as revisões com o algoritmo FSRS v6, o mesmo usado no Anki. Arquivo `assets/ts-fsrs.umd.js`, licença em `assets/ts-fsrs.LICENSE`. https://github.com/open-spaced-repetition/ts-fsrs
- Atkinson Hyperlegible e Bebas Neue (OFL-1.1), via @fontsource no npm.
- Anime.js 5.0.1 (MIT): animações dos jogos (entrada em cascata, pulo, tremida, contagem de pontos, letreiro). https://github.com/juliangarnier/anime
- canvas-confetti 1.9.4 (ISC): confete do acerto, do combo e do recorde. https://github.com/catdad/canvas-confetti
- ZzFX 1.4.0 (MIT), versão micro: efeitos sonoros gerados por código, sem arquivo de áudio. https://github.com/KilledByAPixel/ZzFX
- Piper (rhasspy/piper-voices, voz pt_BR faber medium): áudio do podcast, gerado fora da página. https://huggingface.co/rhasspy/piper-voices
- Kokoro 82M (vozes pf_dora, pm_alex, pm_santa) foi testado; soa natural, mas leva cerca de dez vezes mais tempo para gerar no servidor de duas CPUs.
- SortableJS (MIT) foi avaliado e não entrou: arrastar no Chrome do Android já exigiu fork para toques ignorados, e tocar-para-posicionar funciona melhor com uma mão e com leitor de tela. https://github.com/SortableJS/Sortable
