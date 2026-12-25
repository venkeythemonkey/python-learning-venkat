"""End-to-end test on a real Chromium instance in an isolated profile."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
@contextmanager
def server():
    with TemporaryDirectory() as folder:
        subpath='python-learning-venkat'
        (Path(folder)/subpath).symlink_to(ROOT/'site',target_is_directory=True)
        handler=partial(SimpleHTTPRequestHandler,directory=folder)
        with ThreadingHTTPServer(('127.0.0.1',0),handler) as http:
            thread=Thread(target=http.serve_forever,daemon=True)
            thread.start()
            try:
                yield f'http://127.0.0.1:{http.server_port}/{subpath}/'
            finally:
                http.shutdown()
                thread.join()

def check(page,url):
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('console',lambda msg:print(msg.text) if msg.type=='error' else None)
    page.route('**/*',lambda route: route.continue_() if route.request.url.startswith(url) else route.abort())
    page.set_default_timeout(30000)
    page.goto(url)
    page.locator('.hero').wait_for()
    assert page.title()=='Python Learning'
    page.screenshot(path='dashboard.png',full_page=True)
    assert page.locator('#sidebar a:not(.brand)').count()==16
    for i in range(16):
        nav=page.locator('#sidebar a:not(.brand)').nth(i)
        nav.click()
        page.wait_for_function("n=>document.querySelector('#sidebar .active')?.textContent.trim()===n",arg=nav.inner_text().strip())
        assert page.locator('main').inner_text().strip()
    page.goto(url+'#lessons/l0101')
    page.locator('#note').fill('My first lesson')
    page.locator('[data-action=saveNote]').click()
    page.locator('[data-action=mark]').click()
    page.locator('[data-action=complete]').click()
    page.reload()
    page.locator('#note').wait_for()
    assert page.locator('#note').input_value()=='My first lesson'
    assert 'Saved' in page.locator('[data-action=mark]').inner_text()
    page.goto(url+'#assessments/l0101-q0')
    page.locator('.choice').nth(page.evaluate("question('l0101-q0').answer")).click()
    page.locator('#feedback .good').wait_for()
    page.goto(url+'#practice/l0101-0')
    page.locator('.CodeMirror').wait_for()
    page.screenshot(path='exercise.png',full_page=True)
    def program(source):
        page.evaluate("s=>cm.setValue(s)",source)
    def submit(source,expected):
        program(source)
        page.locator('#submit').click()
        page.locator('#console').get_by_text(expected,exact=False).first.wait_for(timeout=60000)
    submit("print('x')",'0 / 3 passed')
    submit('print(data)','3 / 3 passed')
    program('while True: pass')
    page.locator('#run').click()
    page.locator('#console').get_by_text('Running…').wait_for()
    page.locator('#stop').click()
    page.locator('#console').get_by_text('Execution stopped.').wait_for()
    page.locator('#run').click()
    page.locator('#console').get_by_text('Time limit reached.',exact=False).wait_for(timeout=60000)
    page.goto(url+'#settings')
    with page.expect_download() as out:
        page.locator('[data-action=backup]').click()
    page.once('dialog',lambda d:d.accept('RESET'))
    page.locator('[data-action=wipe]').click()
    page.locator('.hero').wait_for()
    page.goto(url+'#settings')
    page.locator('#backup').set_input_files(out.value.path())
    page.once('dialog',lambda d:d.accept())
    page.locator('[data-action=restore]').click()
    page.wait_for_function("()=>P.notes.l0101==='My first lesson' && statistics().solved.size===1")
    assert page.evaluate("()=>P.lessons.l0101==='done' && statistics().accuracy===100")
    page.set_viewport_size({'width':390,'height':844})
    page.goto(url+'#home')
    page.locator('.hero').wait_for()
    page.screenshot(path='mobile.png',full_page=True)
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    assert not errors,errors

if __name__=='__main__':
    with server() as url,sync_playwright() as engine:
        browser=engine.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':960})
        try:
            check(page,url)
        except Exception:
            page.screenshot(path='failure.png',full_page=True)
            print(page.locator('main').inner_text()[-1500:])
            raise
        finally:
            browser.close()
