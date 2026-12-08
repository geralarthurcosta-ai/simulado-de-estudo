# simulado-de-estudo

Skill para o Claude que transforma o material de um curso (PDFs de aula, slides, apostilas, exercícios, export de grupo de WhatsApp) num único arquivo HTML que funciona offline no celular, com quatro partes:

- **Simulado**: questões de múltipla escolha por tema, com correção na hora, explicação, fonte, prioridade para as que você errou e leitura em voz alta.
- **Podcast**: resumo do conteúdo para ouvir, com voz neural (Piper), player flutuante, busca por tema ou palavra e toque na palavra para a leitura pular até ela.
- **Treino**: minijogos da parte prática (Ordene, Classifique, Ligue os pares, Pode ou não pode) com revisão espaçada FSRS, som, música e animação.
- **Coleção**: o XP do estudo enche uma barra que dá caixas de transporte; cada caixa abre numa cena 3D com visual de PS1 e solta uma carta colecionável de um bichinho fantasiado, com raridade, holográfico e giro em 3D.

## Instalar

No Claude (app ou site): compacte a pasta `simulado-de-estudo` em `.zip` e envie na área de Skills das configurações.

No Claude Code: copie a pasta para `~/.claude/skills/simulado-de-estudo`.

Depois é só mandar o material do curso e pedir um simulado. O `SKILL.md` diz ao Claude como ler o material, escrever o banco, o podcast e o treino, montar e testar.

## Como a montagem funciona

Cada matéria vira uma pasta com `curso.json`, `banco.js` e, se houver, `podcast.json`, `treino.json` e `imagens.tsv`. Os scripts fazem o resto:

```
python3 scripts/imagens.py  <pasta>          # imagens.tsv -> imagens.json (WebP embutido)
python3 scripts/podaudio.py <pasta> faber    # áudio do podcast com Piper (Opus embutido)
node    scripts/check.js    <pasta>          # confere banco, podcast, treino e cartas
python3 scripts/build.py    <pasta>          # gera <pasta>/dist/index.html
python3 scripts/test.py     <pasta>/dist/index.html   # Playwright em 375 e 1280 px
```

Precisa de Python 3, Node, ImageMagick (imagens), `pip install piper-tts soundfile` e ffmpeg com libopus (podcast), Playwright com Chromium (testes) e, para ler PDFs, poppler-utils.

## Estrutura

```
SKILL.md          instruções da skill
referencias.md    pesquisa por trás da mecânica (aprendizagem, game feel, sons, visual retrô)
CREDITOS.md       licenças de bibliotecas, fontes e fotos
assets/           molde.html, fontes, bibliotecas e cartas.json
scripts/          build, check, imagens, podaudio e test
```

## Licença

Código e textos próprios sob a licença MIT (`LICENSE`). Bibliotecas, fontes e fotos de terceiros seguem as licenças listadas em `CREDITOS.md`; algumas fotos das cartas não permitem uso comercial.
