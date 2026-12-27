"""Browser QA only for RecallRoute's original local files. No network or account."""
from pathlib import Path
import json, hashlib
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / 'qa'
out.mkdir(exist_ok=True)
uri = (root / 'index.html').as_uri()
proof = {}
files = []
def shot(page, name):
    path=out/(name+'.png')
    page.screenshot(path=str(path), scale='css', animations='disabled')
    files.append({'name':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
def fit(page):
    return page.evaluate('({viewport:innerWidth,bodyWidth:document.documentElement.scrollWidth})')
with sync_playwright() as p:
    executable=Path(p.chromium.executable_path)
    if not executable.is_file(): raise RuntimeError('Installed Chromium executable absent; no download')
    browser=p.chromium.launch(headless=True,args=['--disable-background-networking','--renderer-process-limit=1','--num-raster-threads=1'])
    context=browser.new_context(viewport={'width':1380,'height':1030},device_scale_factor=1,accept_downloads=True,locale='en-US')
    def local_only(route):
        if route.request.url.startswith('file:') or route.request.url.startswith('blob:'):
            route.continue_()
        else: route.abort()
    context.route('**/*',local_only)
    page=context.new_page()
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.goto(uri, wait_until='load')
    page.locator('#modelMetrics strong').nth(0).wait_for()
    proof['metrics']=page.locator('#modelMetrics strong').all_text_contents()
    assert proof['metrics']==['80','90%','97%'],proof
    proof['desktop']=fit(page)
    shot(page,'empty')
    page.get_by_role('button',name='Try sample notes').click()
    assert '6 notes' in page.locator('#counter').inner_text()
    shot(page,'notes')
    page.get_by_role('button',name='Generate recall cards').click()
    cards=page.locator('.card')
    assert cards.count()==6
    proof['before']=cards.locator('.badge').all_text_contents()
    proof['beforeScores']=cards.locator('.conf').all_text_contents()
    proof['stats']=page.locator('#stats').inner_text()
    shot(page,'cards')
    page.locator('.workspace').scroll_into_view_if_needed()
    cards.nth(2).locator('select').select_option('contrast')
    cards.nth(2).get_by_role('button',name='Reveal source').click()
    proof['after']=cards.locator('.badge').all_text_contents()
    proof['thirdManual']=cards.nth(2).locator('.conf').inner_text()
    proof['thirdSource']=cards.nth(2).locator('.note').inner_text()
    assert proof['thirdManual']=='Edited by learner'
    assert proof['thirdSource']=='A map shows a location, whereas a route shows how to reach it.'
    assert cards.nth(2).locator('.note').is_visible()
    cards.nth(2).scroll_into_view_if_needed()
    shot(page,'corrected')
    cards.nth(5).scroll_into_view_if_needed()
    proof['unknown']=cards.nth(5).locator('.badge').inner_text()
    assert proof['unknown'].lower()=='review'
    shot(page,'review')
    with page.expect_download() as download:
        page.get_by_role('button',name='Export JSON').click()
    downloaded=out/'actual-deck.json'
    download.value.save_as(downloaded)
    deck=json.loads(downloaded.read_text(encoding='utf-8'))
    assert len(deck)==6 and deck[2]['label']=='contrast' and deck[2]['manual'] is True and deck[5]['label']=='review'
    assert deck[2]['note']==proof['thirdSource']
    proof['exported']=len(deck)
    page.locator('.model-panel').scroll_into_view_if_needed()
    shot(page,'model')
    page.set_viewport_size({'width':460,'height':880})
    page.goto(uri,wait_until='load')
    page.get_by_role('button',name='Try sample notes').click()
    page.get_by_role('button',name='Generate recall cards').click()
    proof['mobile']=fit(page)
    assert proof['mobile']['bodyWidth']<=proof['mobile']['viewport']
    page.locator('.input-panel').scroll_into_view_if_needed()
    shot(page,'mobile')
    assert errors==[],errors
    proof['errors']=errors
    browser.close()
proof['screenshots']=files
(out/'actual-ui-qa.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(proof,ensure_ascii=True))
