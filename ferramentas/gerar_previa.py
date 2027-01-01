"""Gera a imagem do link compartilhado (1200x630): boneco num passo, título e pictogramas.
Uso: python ferramentas/gerar_previa.py saida.jpg passo:fração[:giro[:aproximação]] ...  (grava saida1.jpg, saida2.jpg...)
A do site: tesoura-passando:.81:22:.3. Com saida.png, monta uma folha para comparar poses. Precisa de playwright e pillow."""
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
async def um(b,sem,slug,f,az,dy):
  async with sem:
    g=await b.new_page(viewport={"width":1200,"height":630})
    await g.goto(f"file://{P}/{PG}#passo-{slug}"); await g.wait_for_function("window.irParaTempo&&window.__s&&__s.principal.dur",timeout=60000); await g.wait_for_timeout(1000)
    await g.evaluate("""([f,az,dy])=>{const s=__s,p=s.principal; p.mostrar('esqueleto',false); irParaTempo(p.dur*f);p.atualizar(0,false);
      const ics=['tesoura','ferrolho','saci-perere','dobradica','girassol'].map(i=>{const p=CATALOGO.find(x=>x.id===i);return p?(window.__ico(p)):''}).join('');
      const c=document.querySelector('canvas'); document.body.replaceChildren(c); document.body.style.cssText='display:block;margin:0;overflow:hidden;background:linear-gradient(#3FB8E0,#CDEFF3 48%)';
      c.style.cssText='position:fixed;inset:0;width:1200px;height:630px'; 
      const d=document.createElement('div'); d.innerHTML='<h1>Frevo<small>passo a passo</small></h1><p>Quantos passos você conhece?</p><div class="i">'+ics+'</div>';
      const e=document.createElement('style'); e.textContent='.pv{position:fixed;left:56px;top:58px;color:#12324a}.pv h1{font:900 236px/.84 "Big Shoulders Display";margin:0}.pv h1 small{display:block;font-size:122px;line-height:.9;margin-top:8px}.pv p{font:600 40px Literata;margin:22px 0 22px}.pv .i{display:flex;gap:14px}.pv .i svg{box-sizing:border-box;width:88px;height:88px;padding:13px;border-radius:14px;background:#9EDDD0}'; document.head.append(e); d.className='pv'; document.body.append(d);
      s.renderer.setSize(1200,630,false); s.camera.aspect=1200/630; s.camera.setViewOffset(1200,630,-285,0,1200,630); s.controles.minDistance=.1;
      window.__cam=()=>{const a=p.mundo('Hips');s.controles.target.set(a.x-.04,1.06,a.z);s.camera.position.set(a.x+(3.43-dy)*Math.sin(az*Math.PI/180),1.28,a.z+(3.43-dy)*Math.cos(az*Math.PI/180));s.camera.updateProjectionMatrix()}}""",[f,az,dy])
    await g.wait_for_timeout(1500); im=Image.open(io.BytesIO(await g.screenshot())).convert("RGB"); await g.close(); return im
async def main():
    sem=asyncio.Semaphore(6)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        try: return await asyncio.gather(*[um(b,sem,*x) for x in FR])
        finally: await b.close(); os.remove(P+"/"+PG)
FR=[]
for x in sys.argv[2:]:
    q=x.split(":"); FR.append((q[0],float(q[1]),float(q[2]) if len(q)>2 else 0,float(q[3]) if len(q)>3 else 0))
ims=asyncio.run(main())
from PIL import ImageDraw
if sys.argv[1].endswith(".jpg"):
    for i,m in enumerate(ims): m.save(sys.argv[1].replace(".jpg",f"{i+1}.jpg"),quality=88)
else:
    C=6; W=330; o=Image.new("RGB",(W*C,W*((len(ims)+C-1)//C)))
    for i,m in enumerate(ims):
        t=m.crop((570,0,1200,630)).resize((W,W)); ImageDraw.Draw(t).text((6,6),sys.argv[2+i],fill="black"); o.paste(t,(W*(i%C),W*(i//C)))
    o.save(sys.argv[1])
