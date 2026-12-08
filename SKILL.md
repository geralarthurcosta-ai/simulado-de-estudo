---
name: simulado-de-estudo
description: Monta simulado teórico, podcast do conteúdo e treino prático em minijogos com revisão espaçada, a partir do material do curso, com menu de temas, leitura em voz alta, imagens de referência e versão offline para o celular.
---

# Simulado de estudo

Use quando o usuário mandar material de uma disciplina (PDFs de aula, slides .pptx, apostilas, exercícios .docx, export de grupo de WhatsApp) e pedir um quiz, simulado ou material para ouvir. Ele estuda pelo celular Android, então tudo precisa funcionar bem no celular e sem internet.

Partes no mesmo arquivo: **Simulado** (teoria), **Podcast** (resumo para ouvir), **Treino** (parte prática em minijogos) e **Coleção** (cartas de bichinhos que o estudo destrava). Quando a prática é um sistema que se comporta no tempo (CLP, Ladder, circuito), ela ganha um simulador dedicado em página própria (item 9).

## Kit pronto (usar sempre)

A página já existe como molde testado. O trabalho de cada matéria é ler o material e escrever o conteúdo; a montagem é por script.

```
assets/molde.html        página completa: menu de temas, quiz, voz, podcast, visual
assets/*.woff2           Atkinson Hyperlegible 400 e 700 (corpo) e Bebas Neue (títulos), embutidas no build
assets/ts-fsrs.umd.js    agenda das revisões do Treino (FSRS, MIT), embutida só quando há treino.json
assets/anime.umd.min.js, confetti.browser.js, zzfx.micro.min.js
                         animação (Anime.js, MIT), confete (canvas-confetti, ISC) e sons (ZzFX, MIT) do Treino
assets/cartas.json       31 cartas da Coleção (foto CC do iNaturalist, recorte e figurinos), embutidas quando há treino.json
scripts/check.js         confere banco, podcast, treino e cartas (ids, campos, viés de tamanho, travessão)
scripts/imagens.py       gera imagens.json (WebP embutido) a partir de imagens.tsv
scripts/podaudio.py      gera o áudio do podcast com voz neural Piper (podaudio.json, Opus embutido)
scripts/build.py         junta tudo em <pasta>/dist/index.html
scripts/test.py          Playwright em 375 e 1280 px, com voz falsa; joga uma rodada de cada parte
referencias.md           pesquisa e código aberto por trás da mecânica dos jogos
```

Pasta de cada matéria:

```
curso.json     textos da página e configuração (modelo abaixo)
banco.js       const P1=[...]  questões
podcast.json   [{tm,t,p:[...]}]  resumo para ouvir (opcional, mas fazer sempre)
treino.json    {ordene,classifique,pares,pode}  parte prática (opcional, mas fazer sempre)
imagens.tsv    id<TAB>arquivo<TAB>b|a<TAB>alt<TAB>fonte  (opcional)
```

Fluxo, sempre nesta ordem:

```bash
S=<pasta da skill>/scripts
python3 $S/imagens.py <pasta>        # se houver imagens.tsv
python3 $S/podaudio.py <pasta>       # depois de fechar o podcast.json; refazer sempre que ele mudar
node $S/check.js <pasta>             # corrigir até dar OK
python3 $S/build.py <pasta>
python3 $S/test.py <pasta>/dist/index.html <pasta>/prints
```

`curso.json`:

```json
{
  "titulo": "Simulado Nome da Matéria",
  "curso": "Instituição, disciplina ou turma",
  "lede": "Uma frase do que a página cobre.",
  "nota": "De onde vêm as questões e o que significa cada marca.",
  "prefixo": "sigla-curta-unica",
  "atalhos": [["Nome do atalho", ["Tema A", "Tema B"]]],
  "pratica": {"rotulo": "Prática", "href": "https://..."},
  "rotuloAula": "Só as questões da aula",
  "tagAula": "Da aula",
  "contaAula": "da aula",
  "say": [["(\\d)\\s?mA\\b", "g", "$1 miliampères"]],
  "siglasLidas": ["CLP"]
}
```

- `lede` e `nota` ficam guardadas no botão (i) ao lado do título, fechado por padrão.
- `prefixo` separa o localStorage de cada matéria; nunca repetir entre cursos.
- `pratica` é `null` quando não há página prática.
- `say` são trocas extras antes de falar (unidades e siglas da área). Siglas de 2 a 5 maiúsculas já são soletradas; `siglasLidas` lista as que se leem como palavra.

## 1. Ler tudo antes de escrever

- Leia todo o material. Em PDF, use `pdftotext -layout` e depois procure páginas com pouco texto e imagem grande: renderize com `pdftoppm -r 50` e monte uma folha de contato com `montage` para ver tabelas, figuras e gráficos que o texto não pegou.
- Export de WhatsApp: separe as mensagens por regex de cabeçalho (`dd/mm/aaaa hh:mm - Nome: texto`), descarte mídia, mensagens apagadas e conversa curta, e guarde o que o professor escreveu. Dicas como "cai na prova" viram questão.
- Procure os slides em que o professor já marcou a resposta (normalmente em amarelo), as questões que ele usou em aula e as listas de perguntas para os alunos. Elas mostram o estilo da prova: copie o formato (número de alternativas, questão de caso, conta) e marque essas questões com `qz:1`.
- Procure no material o que cai em cada prova (por exemplo, "conteúdo da P2: aulas 6, 7 e 8").
- Não pergunte o que já foi dito: releia a conversa e a memória antes. Pergunte antes de montar só o que muda o resultado: escopo da prova, formato das alternativas, o que fazer com material de referência longo.

## 2. Material do professor primeiro, complemento depois

- O material do professor é a base. A maior parte das questões sai dele, e a resposta certa segue o que ele ensinou.
- Há liberdade para complementar: questões de aprofundamento, exemplos práticos, normas atuais, contas. Marque essas questões com `cp:1` (Complemento), e a página oferece um filtro para tirá-las.
- O complemento nunca atropela o professor. Quando o slide diverge do autor original ou de um dado atual, a questão segue o slide e mostra o aviso `u` (**Atenção**) explicando a diferença. Quando a lei ou a norma mudou depois do material, comece o aviso com "Hoje:".
- Confira nas fontes (busca na web) todo número, norma, data e autor que não vier do próprio material. Não invente.
- Questões são de estudo. Não procure nem use gabaritos vazados da avaliação oficial.

## 3. Banco de questões (`banco.js`)

```js
const FA="Aula de Farmacologia";   // constantes para fontes repetidas
const P1=[
{id:"f1",d:2,qz:1,tm:"Farmacologia",q:"Enunciado auto-suficiente?",
 o:["certa","errada 1","errada 2","errada 3"],
 e:"Por que a certa é certa e o que torna as outras erradas.",
 u:"Aviso opcional de divergência.",s:FA+", item 2"},
];
```

- `o[0]` é a certa; o código embaralha. Use o número de alternativas da prova.
- `d`: 2 normal, 3 difícil. `qz`: questão da aula ou do questionário do professor. `cp`: complemento.
- Cada questão é auto-suficiente: nunca "no mesmo caso da questão anterior".
- Poucos temas largos (6 a 10) funcionam melhor no menu do que muitos temas estreitos.
- Uma ideia, uma questão. Quando duas perguntas cobram o mesmo fato, fique com uma e leve o detalhe da outra para a explicação.
- A alternativa certa tende a sair mais longa e entrega a resposta: o `check.js` acusa quando ela passa de 10% da maior errada. Alongue as erradas ou encurte a certa. Questões copiadas do professor ficam como ele escreveu.

## 4. Podcast do conteúdo (`podcast.json`)

Resumo para ouvir em segundo plano, com os mesmos temas do banco. O áudio é gerado aqui com voz neural (Piper `pt_BR-faber-medium`, a voz padrão; `cadu` é a alternativa) pelo `podaudio.py` e embutido no arquivo: cerca de 4 MB por 20 minutos. Tocando um arquivo de áudio, o podcast continua com a tela apagada e aparece nos controles da tela de bloqueio do Android. Sem `podaudio.json`, a página cai na voz do aparelho (Web Speech), escolhendo a melhor voz em português. Já vem no molde:
- player flutuante embaixo da tela, que continua tocando nas outras abas e para ao entrar numa rodada do simulado ou do treino;
- frase lida destacada, acompanhando o tempo do áudio;
- tocar numa palavra faz a leitura saltar para ela, para trás ou para frente (no áudio, o ponto é proporcional dentro da frase);
- ao fim dos temas marcados, segue sozinho para o próximo tema e anuncia ("Próximo tema: ...");
- busca por palavra ou trecho sem depender de acento e filtro por tema.

Sempre que o `podcast.json` mudar, rode o `podaudio.py` de novo: o `check.js` acusa áudio que não bate com o texto.

```json
[{"tm":"Farmacologia","t":"Título curto do trecho","p":["Parágrafo falado.","Outro parágrafo."]}]
```

- Escreva para o ouvido: frases curtas, uma ideia por frase, termos técnicos com o nome popular junto, números escritos como se falam quando ajuda.
- 3 a 7 trechos por tema, 2 a 4 parágrafos por trecho, cobrindo tudo o que o banco cobra. As dicas de prova do professor entram com destaque.
- Só fatos do material ou conferidos; o que vier do complemento diz de onde veio.

## 5. Treino prático (`treino.json`)

A parte prática do curso vira minijogos curtos, de 1 a 3 minutos, com o mesmo visual e a mesma voz. Saem de procedimentos, sequências, classificações, associações e condutas do material (aulas práticas, roteiros de laboratório, fotos e vídeos da aula). Vídeo sem áudio transcrito serve só para saber o que foi praticado; o conteúdo do desafio vem do que está escrito.

```json
{
 "ordene":      [{"id":"o1","tm":"Tema","t":"Título","i":["passo 1","passo 2","passo 3"],"e":"Por quê","s":"Fonte"}],
 "classifique": [{"id":"k1","tm":"Tema","t":"Pergunta","c":["Categoria A","Categoria B"],"i":[["item",0],["item",1]],"e":"","s":""}],
 "pares":       [{"id":"r1","tm":"Tema","t":"Título","p":[["termo","par"],["termo","par"],["termo","par"]],"e":"","s":""}],
 "pode":        [{"id":"d1","tm":"Tema","q":"Conduta","r":false,"e":"","s":""}]
}
```

- **Ordene**: sequências que a prova cobra na ordem certa (3 a 8 passos). Só use ordem que o material dá como ordem.
- **Classifique**: 2 a 4 categorias, 4 a 8 itens.
- **Pares**: 3 a 6 pares, com o lado direito curto.
- **Pode ou não pode**: condutas que o material manda fazer ou proíbe; a explicação diz o porquê em uma linha.
- `cp:1` marca complemento, como no banco. `tm` pode ter temas próprios da prática.
- Mecânica (já no molde): tocar para posicionar, sem arrastar (no Pode ou não pode também dá para arrastar o cartão para o lado); temas misturados com filtro; cronômetro opcional; revisão espaçada com FSRS (sem erro = Bom, um erro = Difícil, mais = Errei), até 10 desafios novos por dia mais os vencidos; voz em cada desafio.
- Jogo com graça, não formulário: cada tipo de jogo tem cor própria e letreiro de abertura; cada acerto toca um som, dá "+10" flutuando e um pulo no bloco; erro treme e vibra o celular; desafio sem erro dá bônus, confete e combo; no fim, estrelas, contagem de pontos e recorde. Música de fundo gerada por código (Web Audio) e efeitos sonoros com botões de liga e desliga. Blocos de escolha com 14 px ou mais de espaço entre si. Tudo isso some com `prefers-reduced-motion`. O porquê de cada escolha está em `referencias.md`.

### Recompensa: cartas colecionáveis (já no molde)

- XP: os pontos de cada rodada do Treino e 40 por acerto no Simulado enchem a barra "Próxima caixa", que aparece no fim do treino, no resultado do simulado e na Coleção. A primeira caixa custa 250 XP e cada uma seguinte 75 a mais, até 1000.
- A caixa fica sempre à vista numa vitrine 3D embaixo da barra de XP (fim do treino, resultado do simulado e Coleção). Sem caixa para abrir, ela dorme cinza e de olhos fechados; com caixa, ganha cor, brilha por dentro e sacode de tempos em tempos para criar expectativa. Tocar nela ou no botão abre; arrastar gira a caixa 360 graus (com inércia e um toque de vibração a cada 30 graus), e arrastar não abre.
- Ao abrir, ela cai numa sala de clínica em tela cheia e sacode três vezes, cada vez mais forte, com chacoalhar, pulo, vibração e o brilho de dentro subindo de cor até a raridade; a última sacudida dura mais. Cada sacudida tem um tilintar de sinos mais agudo que o anterior. Antes de abrir, a caixa volta a ficar de frente, um som sobe e um clarão lento na cor da raridade enche a tela enquanto a grade abre; no auge do clarão o bicho solta a voz dele (latido, miado, mugido, rugido, assobio de boto...) e a carta aparece girando. No resultado toca um sino: na Comum só ele; Incomum, dois sinos; Rara, arpejo e sino; Épica, arpejo, acorde e brilho; Lendária, tímpano, fanfarra, acorde longo e chuva de sinos; Brilhante soma uma escala cintilante. Vibração acompanha queda, sacudidas, clarão e resultado. Todos os sons são sintetizados na hora (Web Audio) e respeitam o botão de efeitos sonoros. A abertura dura cerca de 8 segundos e não pode ser pulada; segurar o dedo na tela (ou Espaço e Enter no teclado) passa para 2x, com um selo "2×" no canto, e soltar volta ao normal. A linha do tempo usa um relógio próprio, e o `engine.speed` do Anime.js acompanha a mesma velocidade. A sequência da caixa roda mesmo com `prefers-reduced-motion` (pedido do usuário); só o confete e o balanço da carta somem.
- Visual misto de console antigo: a cena 3D imita o PS1 (render em cerca de 220 px no lado menor e ampliado sem suavizar, vértice preso à grade de pixels, textura sem correção de perspectiva, cor de 15 bits com pontilhado Bayer, texturas de 128 px desenhadas por código) e os brilhos imitam o PS2 (névoa ao fundo, luz somada saindo da caixa, raios na cor da raridade). WebGL puro no molde, sem biblioteca, com um só canvas que passa da vitrine para a tela cheia. Sem WebGL a caixa vira desenho plano (SVG) com as mesmas sacudidas. Limpe o depth buffer com `depthMask(true)` antes do `clear`, senão a cena some depois do primeiro quadro em alguns aparelhos.
- Raridades Comum, Incomum, Rara, Épica e Lendária (pesos 55, 25, 13, 5 e 2). Depois de 9 caixas sem Rara ou melhor, a próxima garante uma. 70% de chance de vir carta que ainda falta. 5% de vir Brilhante (cores trocadas e holográfico total).
- A carta tem só visual: apelido, espécie, nome científico, raridade e número. Sem golpe, atributo ou texto de curiosidade. Efeitos: reflexo que segue o giro, reverse holo (moldura) a partir da Incomum, holo sobre a foto na Épica, Lendária e Brilhante.
- Coleção: catálogo com as 31 por número; as que faltam aparecem como vaga na cor da raridade. Tocar numa carta abre em 3D: arrastar gira, tocar vira, e o verso tem o crédito da foto.
- A coleção é uma só para todos os simulados (chaves `cartas-*` no localStorage).
- Carta nova em `cartas.json`: foto com licença livre e sem pessoas (iNaturalist, `api.inaturalist.org/v1/taxa`), WebP 480x360; `v` é o início do recorte quadrado (0 a 120); figurinos `[tipo, x, y, escala, giro, espelhar]` em coordenadas da foto, com os tipos do objeto `FIG` do molde. Posicione com uma grade sobre a foto, renderize e olhe antes de fechar.

## 6. Imagens de referência nas questões

Quando uma figura ajuda a entender ou responder (um sensor, um diagrama, um gráfico, uma tabela, um esquema elétrico, um animal), coloque a imagem na questão por `imagens.tsv`.

- **Do material do curso:** extraia com `pdfimages -p -png` (o número da página vem no nome) ou recorte com `pdftoppm` e `convert -crop`. Indique a origem na coluna de fonte.
- **Da internet:** só de fontes com licença livre, de preferência o Wikimedia Commons, com o crédito do autor e a licença na fonte. Sem fotos de pessoas reais.
- A imagem não pode entregar a resposta. Nesses casos use `a` (só na correção); `b` mostra antes de responder.
- O texto alternativo descreve a figura, porque o leitor de voz lê esse texto. O `imagens.py` converte para WebP de até 600 px.

## 7. O que a página entrega (já está no molde)

- Menu de temas com contagem, atalhos do `curso.json`, quantidade por rodada e filtros: só as difíceis, só as da aula, sem complemento, primeiro as que errei. A escolha fica salva.
- Sorteio e embaralhamento, prioridade para as erradas, correção na hora com a certa destacada, explicação, aviso e fonte, resultado por tema e refazer só as erradas.
- Botão de seguir ao alcance do polegar e rota por `#hash`, para o voltar do Android retornar ao menu. Abas no topo: Simulado, Podcast, Treino, Coleção e Prática (quando houver).
- Voz (Web Speech API, pt-BR): Ouvir questão, Ouvir correção, Parar, Ler sozinho, velocidade de 0,8× a 1,5× compartilhada com o podcast, contorno no trecho lido, uma fala por frase, leitura do `alt` das imagens, aviso quando falta voz em português, teclado (números respondem, L lê, Esc para).
- Visual: fundo escuro com manchas de cor desfocadas, painéis de vidro, botões com sombra colorida e alvo de 44 px ou mais, títulos (h1, h2 e placar) em Bebas Neue, fonte grossa só de maiúsculas, e corpo e subtítulos em Atkinson Hyperlegible branca; na tela de questão o enunciado é o maior texto, animações desligadas com `prefers-reduced-motion`.
- Opções (filtros, cronômetro, música, voz, seguir tema) ficam num painel "Opções" recolhido, fechado por padrão, em cada aba.
- Tela limpa: na página fica só o que serve para estudar. Origem do conteúdo, a turma, contagens gerais e instruções de uso vão para o (i) ou saem; nada de frase do tipo "toque aqui para" quando o botão já diz o que faz. O texto do podcast e das questões fala do conteúdo, não de onde ele veio (a fonte fica no campo `s` e na legenda da figura).
- Sem travessão (—) em nenhum texto.

Ao mexer no molde, mantenha tudo isso e rode o teste de novo.

## 8. Verificar antes de entregar

1. `check.js` dá OK.
2. `test.py`: zero erro de página, largura igual à tela nos dois tamanhos, falas da questão, da correção e do podcast conferidas, busca do podcast com resultado e realce, uma rodada de Treino até o fim com os quatro jogos e revisões agendadas, a vitrine com a caixa desenhada, uma caixa aberta, a carta guardada, girada e fechada pelo voltar, e a vitrine de novo desenhada depois de fechar. Olhe os prints do menu, de uma questão com imagem, da resposta, do resultado, do podcast, de cada jogo antes e depois de responder, da caixa, da carta e da Coleção.
3. Detector do unslop-anything (clone `github.com/erkamyaman/unslop-anything` em pasta própria e rode `node skills/unslop-anything/scripts/detect.js <pasta>/dist --platform web`). O detector pula arquivo acima de 1 MB; nesse caso rode numa montagem de teste sem `imagens.json` e com as fotos das cartas trocadas por texto vazio, que tem o mesmo código e visual. As sombras coloridas dos botões são pedido do usuário e ficam; o arco-íris do holográfico e do selo Brilhante é o próprio efeito pedido e fica.

## 9. Simulador prático dedicado

Quando a prática é um sistema que se comporta no tempo (planta com CLP, circuito), além do Treino faça uma página separada com o simulador do exercício da aula e ligue as duas pelo campo `pratica`:

- reproduza o exercício como simulador (por exemplo, planta e programa Ladder rodando ao vivo), com um programa de referência escrito a partir do enunciado;
- desafios **Prever** (o que acontece a seguir?) e **Caça ao bug** (uma parte trocada por versão com defeito; ele acha qual);
- rode cada cenário no Node antes de publicar e confira que o resultado bate com a alternativa certa;
- liste as decisões tomadas onde o enunciado é ambíguo e diga que é um programa de referência, não o gabarito do professor;
- mesmo visual e mesma leitura em voz alta do quiz teórico.

## 10. Entregar

- Publique `dist/index.html` como artifact (ou atualize o que já existe, mantendo o link).
- Envie também o `.html` para baixar no celular, com nome só de letras, números e espaços (ex.: `Simulado Gestao de Equipes.html`).
- Resposta curta: o que tem, como usar, os avisos de divergência mais importantes e que o arquivo funciona offline no Chrome ou no Samsung Internet.
