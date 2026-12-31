"""Gera assets/previa.jpg, a imagem do link compartilhado (1200x630): boneco no Tesoura, título e pictogramas.
Uso: python ferramentas/gerar_previa.py assets/previa.jpg 0.42   (a fração é o ponto do ciclo; precisa de playwright e pillow)"""
import asyncio,io,os,sys
from playwright.async_api import async_playwright
from PIL import Image
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s=open(P+"/index.html").read()
def r(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
r("const segundo = new Boneco();","const segundo = new Boneco();\nwindow.__s={principal,camera,controles,renderer,THREE}; window.__ico=(p)=>iconeSVG(p);")
r("const alvoX = comparar ? 0 : principal.quadril.x;","if (window.__cam) { vooCamera = null; window.__cam(); }\n  const alvoX = window.__cam ? controles.target.x : (comparar ? 0 : principal.quadril.x);")
PG=f"__previa{os.getpid()}.html"; open(P+"/"+PG,"w").write(s)
async def um(b,f):
    g=await b.new_page(viewport={"width":1200,"height":630})
    await g.goto(f"file://{P}/{PG}#passo-tesoura"); await g.wait_for_function("window.irParaTempo&&window.__s&&__s.principal.dur",timeout=60000); await g.wait_for_timeout(1000)
    await g.evaluate("""(f)=>{const s=__s,p=s.principal; p.mostrar('esqueleto',false); irParaTempo(p.dur*f);p.atualizar(0,false);
      const ics=['tesoura','ferrolho','saci-perere','dobradica','girassol'].map(i=>{const p=CATALOGO.find(x=>x.id===i);return p?(window.__ico(p)):''}).join('');
      const c=document.querySelector('canvas'); document.body.replaceChildren(c); document.body.style.cssText='display:block;margin:0;overflow:hidden;background:linear-gradient(#3FB8E0,#CDEFF3 48%)';
      c.style.cssText='position:fixed;inset:0;width:1200px;height:630px'; 
      const d=document.createElement('div'); d.innerHTML='<h1>Passos<br>do frevo</h1><p>Quantos você conhece?</p><div class="i">'+ics+'</div>';
      const e=document.createElement('style'); e.textContent='.pv{position:fixed;left:56px;top:58px;color:#12324a}.pv h1{font:900 196px/.84 "Big Shoulders Display";margin:0}.pv p{font:600 40px Literata;margin:22px 0 22px}.pv .i{display:flex;gap:14px}.pv .i svg{box-sizing:border-box;width:88px;height:88px;padding:13px;border-radius:14px;background:#9EDDD0}'; document.head.append(e); d.className='pv'; document.body.append(d);
      s.renderer.setSize(1200,630,false); s.camera.aspect=1200/630; s.camera.setViewOffset(1200,630,-285,0,1200,630); s.controles.minDistance=.1;
      window.__cam=()=>{const a=p.mundo('Hips');s.controles.target.set(a.x-.04,1.06,a.z);s.camera.position.set(a.x,1.28,a.z+3.43);s.camera.updateProjectionMatrix()}}""",f)
    await g.wait_for_timeout(1500); im=Image.open(io.BytesIO(await g.screenshot())).convert("RGB"); await g.close(); return im
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        try: return await asyncio.gather(*[um(b,f) for f in FR])
        finally: await b.close(); os.remove(P+"/"+PG)
FR=[float(x) for x in sys.argv[2].split(",")]
ims=asyncio.run(main())
if len(ims)==1: ims[0].save(sys.argv[1],quality=88)
else:
    o=Image.new("RGB",(1200,630*((len(ims)+1)//2)//2*1)); 
    for i,m in enumerate(ims): o.paste(m.resize((600,315)),(600*(i%2),315*(i//2)))
    o.save(sys.argv[1])
