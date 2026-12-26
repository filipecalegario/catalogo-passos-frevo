"""Confere a animação contra o vídeo: o boneco e o quadro do vídeo no mesmo instante.

Uso: .venv/bin/python ferramentas/conferir.py <saida.png> <slug> [<slug> ...]   (precisa também do playwright)

Para cada passo, 8 instantes do ciclo: em cima o vídeo, embaixo o boneco, os dois de frente.
Ajuda a ver perna trocada, pé fora do chão, profundidade errada e sombrinha na mão errada.
"""
import asyncio
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from playwright.async_api import async_playwright

RAIZ = Path(__file__).resolve().parent.parent
N, L, A = 8, 250, 300


def quadro_do_video(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, im = cap.read()
    if not ok:
        return np.zeros((A, L, 3), np.uint8)
    h, w = im.shape[:2]
    m = min(w, int(h * L / A))
    return cv2.resize(im[:, (w - m) // 2:(w + m) // 2], (L, A))


async def bonecos(ctx, slug, ident, tempos):
    pg = await ctx.new_page()
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    html = (RAIZ / "index.html").read_text()
    marca = "renderer.setAnimationLoop("
    html = html.replace(marca, "window.__t = { principal, camera, controles, irPara, parar: () => { tocando = false; } };\n" + marca, 1)

    async def trocar(rota):
        await rota.fulfill(body=html, content_type="text/html")
    await pg.route("**/index.html*", trocar)
    await pg.goto((RAIZ / "index.html").as_uri() + f"#passo-{ident}")
    await pg.wait_for_function(f"window.__t && window.PASSOS['{slug}'] && window.__t.principal.slug === '{slug}'", timeout=40000)
    await pg.add_style_tag(content=".vistas,.modos,.legenda,.letreiro,aside,footer{display:none!important} #palco{position:fixed!important;inset:0!important}")
    await pg.evaluate("() => { __t.parar(); dispatchEvent(new Event('resize')); __t.irPara('frente', true); }")
    await pg.wait_for_timeout(600)
    saida = []
    for t in tempos:
        await pg.evaluate("(t) => { __t.principal.tempo = t; }", t)
        await pg.wait_for_timeout(250)
        im = cv2.imdecode(np.frombuffer(await pg.screenshot(), np.uint8), 1)
        h, w = im.shape[:2]
        saida.append(cv2.resize(im[int(h * .2):, int(w * .1):int(w * .9)], (L, A)))
    await pg.close()
    if erros:
        print(slug, "erros na página:", erros)
    return saida


async def main(destino, slugs):
    catalogo = (RAIZ / "passos" / "catalogo.js").read_text()
    catalogo = json.loads(catalogo[catalogo.index("["):catalogo.rindex("]") + 1])
    linhas = []
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        ctx = await b.new_context(viewport={"width": L * 2, "height": A * 2})
        for slug in slugs:
            d = json.loads((RAIZ / "passos" / f"{slug}.json").read_text())
            ident = next(x["id"] for x in catalogo if x.get("animacao") == slug)
            c = d["ciclo"]
            dur = len(c["quadros"]) / d["fps"]
            tempos = [dur * k / N for k in range(N)]
            t0 = d["fonte"]["inicio_s"] + c["inicio"] / d["fps"]
            cap = cv2.VideoCapture(str(RAIZ / "videos" / f"{d['fonte']['video']}.mp4"))
            cima = [quadro_do_video(cap, t0 + t) for t in tempos]
            baixo = await bonecos(ctx, slug, ident, tempos)
            cv2.putText(cima[0], f"{slug} {t0:.1f}s +{dur:.1f}s", (4, 16), 0, 0.42, (0, 0, 255), 1)
            linhas += [np.hstack(cima), np.hstack(baixo)]
        await b.close()
    cv2.imwrite(destino, np.vstack(linhas))
    print("gravado", destino)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2:]))
