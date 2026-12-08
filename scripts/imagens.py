"""Gera imagens.json a partir de <pasta>/imagens.tsv: python3 imagens.py <pasta_do_curso>
Cada linha: id_da_questao<TAB>arquivo<TAB>b|a<TAB>texto alternativo<TAB>fonte
b mostra antes de responder; a só na correção (quando a figura entrega a resposta)."""
import base64, json, subprocess, sys, tempfile
from pathlib import Path

d = Path(sys.argv[1])
M, D = {}, {}
for ln in (d / "imagens.tsv").read_text().splitlines():
    if not ln.strip() or ln.startswith("#"):
        continue
    q, f, w, alt, sl = ln.split("\t")
    n = Path(f).stem
    with tempfile.NamedTemporaryFile(suffix=".webp") as o:
        subprocess.run(["convert", f + "[0]", "-background", "white", "-alpha", "remove", "-resize", "600x450>", "-quality", "70", o.name], check=True)
        D[n] = "data:image/webp;base64," + base64.b64encode(Path(o.name).read_bytes()).decode()
    M[q] = {"f": n, "w": w, "alt": alt, "sl": sl}
(d / "imagens.json").write_text(json.dumps({"map": M, "data": D}, ensure_ascii=False))
print(len(M), "imagens,", sum(len(v) for v in D.values()) // 1024, "KB")
