"""Monta o simulado: python3 build.py <pasta_do_curso>  ->  <pasta>/dist/index.html
A pasta tem curso.json, banco.js e, se houver, imagens.json, podcast.json, podaudio.json e treino.json."""
import base64, html, json, sys
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "assets"
d = Path(sys.argv[1])
cfg = {"titulo": "Simulado", "curso": "", "lede": "", "nota": "", "prefixo": "sim", "atalhos": [], "pratica": None,
       "rotuloAula": "Só as questões da aula", "tagAula": "Da aula", "contaAula": "da aula", "say": [], "siglasLidas": []}
cfg |= json.loads((d / "curso.json").read_text())
opt = lambda n, v: (d / n).read_text() if (d / n).exists() else v
b64 = lambda f: base64.b64encode((A / f).read_bytes()).decode()

t = (A / "molde.html").read_text()
for k in ("titulo", "curso", "lede", "nota", "rotuloAula"):
    t = t.replace("{{%s}}" % k, html.escape(cfg[k]))
for k, v in {"/*FONT400*/": b64("atkinson-hyperlegible-latin-400-normal.woff2"),
             "/*FONT700*/": b64("atkinson-hyperlegible-latin-700-normal.woff2"), "/*FONTTIT*/": b64("bebas-neue-latin-400-normal.woff2"), "/*BANK*/": (d / "banco.js").read_text(),
             "/*IMGS*/": opt("imagens.json", '{"map":{},"data":{}}'), "/*POD*/": opt("podcast.json", "[]"),
             "/*TRE*/": opt("treino.json", "{}"), "/*FSRSJS*/": (A / "ts-fsrs.umd.js").read_text() if (d / "treino.json").exists() else "",
             "/*LIBS*/": "\n".join((A / f).read_text() for f in ("anime.umd.min.js", "confetti.browser.js", "zzfx.micro.min.js")) if (d / "treino.json").exists() else "",
             "/*PODAUD*/": opt("podaudio.json", "null"),
             "/*CARTAS*/": (A / "cartas.json").read_text() if (d / "treino.json").exists() else "[]",
             "/*CFG*/": json.dumps(cfg, ensure_ascii=False)}.items():
    t = t.replace(k, v)

out = d / "dist" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(t)
left = [m for m in ("{{", "/*BANK*/", "/*POD*/", "/*PODAUD*/", "/*TRE*/", "/*FSRSJS*/", "/*LIBS*/", "/*CFG*/", "/*FONTTIT*/", "/*CARTAS*/") if m in t]
print(f"{out}  {len(t)//1024} KB  travessões: {t.count('—')}  sobras: {left or 'nenhuma'}")
