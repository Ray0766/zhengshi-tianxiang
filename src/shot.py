import asyncio,sys,http.server,threading,functools,os
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT+'/docs')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),Q); threading.Thread(target=srv.serve_forever,daemon=True).start()
AE=open(ROOT+'/external/npm/package/astronomy.browser.min.js').read()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--no-sandbox'])
        for w,h,tag in((390,844,'m'),(1200,850,'d')):
            pg=await b.new_page(viewport=dict(width=w,height=h),device_scale_factor=1.5 if w<500 else 1)
            async def rt(r):
                u=r.request.url
                if 'astronomy' in u: await r.fulfill(body=AE,content_type='application/javascript')
                elif '127.0.0.1' in u: await r.continue_()
                else: await r.abort()
            await pg.route('**/*',rt); er=[]; pg.on('pageerror',lambda e:er.append(str(e))); pg.on('console',lambda m:er.append(m.text) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
            await pg.goto('http://127.0.0.1:8765/index.html'+(sys.argv[1] if len(sys.argv)>1 else '')); await pg.wait_for_timeout(3500)
            await pg.screenshot(path=ROOT+f'/work/shot_{tag}.png'); 
            sw=await pg.evaluate('document.documentElement.scrollWidth'); print(tag,'scrollWidth',sw,w,er[:5])
            if len(sys.argv)>2:
                import json
                for rid in json.loads(sys.argv[2]):
                    await pg.evaluate(f"location.hash='#r{rid}'"); await pg.wait_for_timeout(1200); await pg.locator('#stage').screenshot(path=ROOT+f'/work/st_{tag}_{rid}.png')
                    if await pg.locator('#which button[data-w="1"]').is_visible():
                        await pg.locator('#which button[data-w="1"]').click(); await pg.wait_for_timeout(500); await pg.locator('#stage').screenshot(path=ROOT+f'/work/alt_{tag}_{rid}.png')
            if w<500 and len(sys.argv)<=1: await pg.screenshot(path=ROOT+'/work/shot_full.png',full_page=True); await pg.locator('#tl').screenshot(path=ROOT+'/work/tl.png'); await pg.locator('.two').screenshot(path=ROOT+'/work/two.png')
        await b.close()
asyncio.run(main())
