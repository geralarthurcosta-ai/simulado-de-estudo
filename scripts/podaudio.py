"""Gera o áudio do podcast com voz neural (Piper): python3 podaudio.py <pasta_do_curso> [voz]
Saída: <pasta>/podaudio.json, com um Opus por trecho e o início de cada frase em segundos.
Voz padrão pt_BR-faber-medium; outras: cadu, jeff. Precisa de: pip install piper-tts soundfile."""
import base64, json, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path
import numpy as np
from piper import PiperVoice

d, voz = Path(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else "faber")
cache = Path.home() / ".cache" / "piper"; cache.mkdir(parents=True, exist_ok=True)
modelo = cache / f"pt_BR-{voz}-medium.onnx"
for ext in (".onnx", ".onnx.json"):
    alvo = Path(str(modelo).replace(".onnx", ext))
    if not alvo.exists():
        urllib.request.urlretrieve(f"https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/{voz}/medium/pt_BR-{voz}-medium{ext}", alvo)
V = PiperVoice.load(str(modelo))
SR = V.config.sample_rate

cfg = json.loads((d / "curso.json").read_text())
POD = json.loads((d / "podcast.json").read_text())
# mesmas trocas do molde antes de falar (siglas, unidades, símbolos)
REGRAS = [(r" / ", " ou "), ("≥", " maior ou igual a "), ("≤", " menor ou igual a "), ("×", " vezes "), ("→", " para "), ("±", "mais ou menos "), ("°C", " graus Celsius"), ("°", " graus")]
REGRAS += [(p, re.sub(r"\$(\d)", r"\\g<\1>", r)) for p, f, r in cfg.get("say", [])]
lidas = set(cfg.get("siglasLidas", []))
def fala(t):
    for p, r in REGRAS: t = re.sub(p, r, t)
    return re.sub(r"\b([A-Z]{2,5})\b", lambda m: m[1] if m[1] in lidas else " ".join(m[1]), t).replace("_", " ")
# mesma divisão em frases do molde: a unidade de leitura e de destaque
frases = lambda p: re.findall(r'[^.!?]+[.!?]+["”)]*\s*|[^.!?]+$', p) or [p]
voz_de = lambda t: np.concatenate([c.audio_float_array for c in V.synthesize(fala(t))])
calado = lambda s: np.zeros(int(SR * s), dtype=np.float32)

def opus(a):
    with tempfile.TemporaryDirectory() as tmp:
        w, o = Path(tmp) / "a.f32", Path(tmp) / "a.ogg"
        w.write_bytes(a.astype(np.float32).tobytes())
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", w, "-c:a", "libopus", "-b:a", "24k", "-application", "voip", o], check=True)
        return "data:audio/ogg;base64," + base64.b64encode(o.read_bytes()).decode()

secs, total = [], 0
for n, s in enumerate(POD):
    partes, inicio, t = [], [], 0.0
    unid = [(s["t"], 0.5)] + [(f, 0.4 if k == len(frases(p)) - 1 else 0.15) for p in s["p"] for k, f in enumerate(frases(p))]
    for texto, pausa in unid:
        inicio.append(round(t, 2)); a = np.concatenate([voz_de(texto), calado(pausa)])
        partes.append(a); t += len(a) / SR
    secs.append({"t": s["t"], "u": inicio, "d": round(t, 2), "src": opus(np.concatenate(partes))}); total += t
    print(f"{n + 1}/{len(POD)} {s['t'][:50]} ({t:.0f} s)", flush=True)
temas = {tm: opus(np.concatenate([voz_de(f"Próximo tema: {tm}."), calado(0.3)])) for tm in dict.fromkeys(s["tm"] for s in POD)}
out = {"voz": f"Piper pt_BR {voz}", "secs": secs, "temas": temas}
(d / "podaudio.json").write_text(json.dumps(out))
print(f"{total / 60:.1f} min de áudio, {(d / 'podaudio.json').stat().st_size // 1024} KB")
