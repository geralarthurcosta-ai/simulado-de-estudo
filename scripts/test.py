"""Testa a página no celular e no computador: python3 test.py <index.html> [pasta_de_prints]
Voz trocada por uma falsa que grava o que seria falado."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

URL = Path(sys.argv[1]).resolve().as_uri()
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "prints"); OUT.mkdir(exist_ok=True)
FAKE = """window.__said=[];window.SpeechSynthesisUtterance=class{constructor(t){this.text=t}};
Object.defineProperty(window,'speechSynthesis',{value:{speak(u){__said.push(u.text);u.onstart&&u.onstart()},cancel(){},getVoices(){return[{lang:'pt-BR'}]},addEventListener(){}}});"""
said = lambda pg: pg.evaluate("window.__said")

async def run(b, w, tag):
    pg = await b.new_page(viewport={"width": w, "height": 860}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.add_init_script(FAKE); await pg.goto(URL); await pg.wait_for_timeout(300)
    await pg.screenshot(path=OUT / f"{tag}-menu.png", full_page=True)
    print(tag, await pg.text_content("#cnt"))
    await pg.click('[data-n="0"]'); await pg.click("#start"); await pg.wait_for_timeout(150)
    for _ in range(60):  # procura uma questão com figura antes da resposta
        if await pg.locator("#fig1 img").count(): break
        if not await pg.is_visible("#play"): await pg.click("#again"); break
        await pg.evaluate("document.querySelector('#qo .opt').click();document.querySelector('#next').click()")
    await pg.click("#ttsQ"); print(tag, "lê a questão:", (await said(pg))[-3:])
    await pg.screenshot(path=OUT / f"{tag}-questao.png", full_page=True)
    await pg.click("#qo .opt >> nth=1"); await pg.click("#ttsF"); print(tag, "lê a correção:", (await said(pg))[-2:])
    await pg.screenshot(path=OUT / f"{tag}-resposta.png", full_page=True)
    while await pg.evaluate("!document.querySelector('#play').hidden"):
        await pg.evaluate("(()=>{const o=document.querySelector('#qo .opt:not(:disabled)');o&&o.click();document.querySelector('#next').click()})()")
    await pg.wait_for_timeout(150); await pg.screenshot(path=OUT / f"{tag}-resultado.png", full_page=True)
    print(tag, "resultado visível:", await pg.is_visible("#end"))
    if await pg.locator('#tabs a[href="#podcast"]').count():
        await pg.click('#tabs a[href="#podcast"]'); await pg.wait_for_timeout(150)
        audio = await pg.evaluate("document.querySelector('#podVoz').closest('label').hidden"); n0 = len(await said(pg)); await pg.click("#fpPlay"); await pg.wait_for_timeout(1500 if audio else 100)
        quem = f"áudio em {await pg.evaluate('podAu.currentTime'):.1f} s" if audio else (await said(pg))[n0:n0 + 1]
        print(tag, "podcast:", await pg.locator("#podL .trecho").count(), "trechos |", quem, "| player:", await pg.inner_text("#fpTit"), "| frase destacada:", await pg.locator("#podL .falando").count())
        f = pg.locator('#podL .trecho[data-k="1"] .fr[data-u="2"]'); await f.scroll_into_view_if_needed()
        r = await f.evaluate("e=>{const r=e.getClientRects()[0];return{x:r.x+r.width*.6,y:r.y+r.height/2}}"); await pg.mouse.click(r["x"], r["y"]); await pg.wait_for_timeout(400)
        if audio: print(tag, "toque na palavra: destaque no trecho", await pg.evaluate("document.querySelector('#podL .falando')?.closest('.trecho').dataset.k"), "frase", await pg.evaluate("document.querySelector('#podL .falando')?.dataset.u"), f"| áudio em {await pg.evaluate('podAu.currentTime'):.1f} s")
        else: print(tag, "toque na palavra lê a partir de:", repr((await said(pg))[-1][:40]), "| frase:", repr((await f.inner_text())[:40]))
        await pg.click("#fpPlay"); await pg.fill("#podQ", (await pg.inner_text("#podL .trecho h3")).split()[-1]); await pg.wait_for_timeout(100)
        print(tag, "busca:", await pg.inner_text("#podCnt"), "marcas:", await pg.locator("#podL mark").count())
        await pg.fill("#podQ", ""); await pg.screenshot(path=OUT / f"{tag}-podcast.png", full_page=True)
    if await pg.locator('#tabs a[href="#treino"]').count():
        await pg.click('#tabs a[href="#treino"]'); await pg.wait_for_timeout(150)
        print(tag, "treino:", await pg.inner_text("#tRev"))
        await pg.screenshot(path=OUT / f"{tag}-treino.png", full_page=True)
        await pg.click("#tLivre"); vistos = set()
        while await pg.is_visible("#jogo"):
            g = await pg.get_attribute("#jogo", "data-g")
            if g not in vistos: vistos.add(g); await pg.screenshot(path=OUT / f"{tag}-jogo-{len(vistos)}.png", full_page=True)
            for _ in range(80):  # um toque por vez: as animações travam a tela por alguns milissegundos
                if await pg.is_visible("#jDock"): break
                await pg.evaluate("""()=>{const A=document.querySelector('#jA'),q=s=>A.querySelector(s);
                  if(q('[data-poe]'))q('[data-poe]').click();else if(q('#jConf'))q('#jConf').click();else if(q('[data-cat]'))q('[data-cat]').click();
                  else if(q('[data-pode]'))q('[data-pode]').click();else{const l=q('[data-l]:not([disabled])');if(!l)return;const k=l.dataset.l;l.click();q(`[data-r="${k}"]`).click()}}""")
                await pg.wait_for_timeout(120)
            if g not in [v + "*" for v in vistos]: vistos.add(g + "*"); await pg.screenshot(path=OUT / f"{tag}-jogo-{len(vistos)}-resp.png", full_page=True)
            await pg.click("#jNext"); await pg.wait_for_timeout(30)
        await pg.wait_for_timeout(1800); await pg.screenshot(path=OUT / f"{tag}-treino-fim.png", full_page=True)
        print(tag, "fim do treino:", await pg.inner_text("#tSc"), "|", await pg.inner_text("#tMsg"), "| jogos vistos:", sorted(v for v in vistos if not v.endswith("*")))
        await pg.click("#tVolta"); await pg.wait_for_timeout(100)
        print(tag, "agendados no FSRS:", await pg.evaluate("Object.keys(JSON.parse(Object.entries(localStorage).find(([k])=>k.endsWith('-fsrs'))[1])).length"), "|", await pg.inner_text("#tRev"))
    if await pg.locator('#tabs [data-h="colecao"]').count():
        # caixa e coleção: XP do treino, abre uma caixa, guarda, abre a carta e gira
        await pg.evaluate("localStorage.setItem('cartas-cx', JSON.stringify(Math.max(1, JSON.parse(localStorage.getItem('cartas-cx') || '0'))))")
        await pg.click('#tabs [data-h="colecao"]'); await pg.wait_for_timeout(200)
        print(tag, "coleção:", await pg.inner_text("#cCnt"), "|", (await pg.inner_text("#cMed .medTop")).replace("\n", " "))
        await pg.click("#cMed [data-abre]"); await pg.wait_for_timeout(1700); await pg.screenshot(path=OUT / f"{tag}-caixa.png")
        # não dá para pular: segurar a tela deixa no dobro da velocidade
        await pg.mouse.move(10, 10); await pg.mouse.down(); await pg.wait_for_timeout(300); print(tag, "segurando em 2x:", await pg.is_visible("#cxVel"))
        await pg.wait_for_function("document.querySelector('#cxRar').textContent.length > 0", timeout=15000); await pg.mouse.up()
        await pg.wait_for_timeout(300); await pg.screenshot(path=OUT / f"{tag}-caixa-carta.png")
        print(tag, "caixa:", (await pg.inner_text("#cxRar")).replace("\n", " "), "|", await pg.inner_text("#cxAct .gold, #cxFecha"))
        await pg.click("#cxFecha"); await pg.wait_for_timeout(300)
        await pg.click(".slot >> nth=0"); await pg.wait_for_timeout(900)
        g = pg.locator("#czCarta .giro"); r = await g.bounding_box(); x, y = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2
        await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x - 120, y, steps=8); await pg.screenshot(path=OUT / f"{tag}-carta-giro.png")
        await pg.mouse.up(); await pg.click("#czVira"); await pg.wait_for_timeout(1600); await pg.screenshot(path=OUT / f"{tag}-carta-verso.png")
        print(tag, "carta girada:", await g.evaluate("e=>e.style.transform"))
        await pg.go_back(); await pg.wait_for_timeout(200)
        print(tag, "voltar fecha a carta:", await pg.is_hidden("#cz"), "| tela:", await pg.evaluate("location.hash"))
        await pg.screenshot(path=OUT / f"{tag}-colecao.png", full_page=True)
    print(tag, "largura", await pg.evaluate("document.documentElement.scrollWidth"), "de", w, "| erros:", errs or "nenhum")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, tag in ((375, "celular"), (1280, "computador")): await run(b, w, tag)
        await b.close()

asyncio.run(main())
