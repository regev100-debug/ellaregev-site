import asyncio, re, os
from playwright.async_api import async_playwright
D="/home/claude/build/dist"
pages=[f for f in os.listdir(D) if f.endswith(".html")]
axe=open("/home/claude/build/node_modules/axe-core/axe.min.js").read()
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":1366,"height":900})
        bad=set()
        for f in sorted(pages):
            await pg.goto("http://localhost:8765/"+f)
            await pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('is-in'))"); await pg.wait_for_timeout(900); await pg.add_script_tag(content=axe)
            r=await pg.evaluate("async()=>{const r=await axe.run(document,{runOnly:['wcag2a','wcag2aa']});return r.violations.map(v=>v.id+':'+v.nodes.length)}")
            links=await pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href')).filter(h=>!/^(https?:|tel:|mailto:|#)/.test(h))")
            for l in links:
                if not os.path.exists(os.path.join(D,l.split('#')[0].split('?')[0].lstrip('/'))): bad.add((f,l))
            print(f, r)
        print("broken links:", bad)
        await b.close()
asyncio.run(m())
