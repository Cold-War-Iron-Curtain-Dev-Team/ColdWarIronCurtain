"""Run with Playwright and Edge. Uses an ephemeral browser profile."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel=os.environ.get('HC_BROWSER','msedge'))
    page = browser.new_page(viewport={'width':1440,'height':900})
    page.set_default_timeout(3500)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(Path(__file__).with_name('index.html').resolve().as_uri())
    def app(name):
        page.click('#icons [data-app='+name+']')
    def control(name):
        return page.locator('[data-id='+name+']')
    def press(name):
        control(name).click()
    for system in ['mac8','system7','mac9','win95']:
        page.select_option('#profile',system)
        for i in [13,8,15,9,14]:
            press('key'+str(i))
        assert control('display').inner_text()=='3'
    page.click('#debug')
    page.fill('#line',str(page.input_value('#code').splitlines().index('  CALL number("7")')+1))
    page.click('#toggle')
    press('key0')
    assert 'Paused' in page.inner_text('#state')
    page.click('#into')
    assert 'number' in page.inner_text('#state')
    page.click('#go')
    assert control('display').inner_text()=='7'
    page.click('#debug')
    page.click('#design')
    button=control('key1').bounding_box()
    page.mouse.move(button['x']+5,button['y']+5)
    page.mouse.down();page.mouse.move(button['x']+8,button['y']+6);page.mouse.up()
    assert 'BUTTON key1 77 71' in page.input_value('#code')
    page.click('#undo')
    assert 'BUTTON key1 74 70' in page.input_value('#code')
    page.get_by_role("button",name="Shared").click()
    page.locator('#inspector input').first.fill('81')
    page.locator('#inspector input').first.press('Tab')
    assert 'OVERRIDE win95 key1 x 81' in page.input_value('#code')
    page.get_by_role("button",name="Override · win95").click()
    page.locator('#inspector input').nth(2).fill('56')
    page.locator('#inspector input').nth(2).press('Tab')
    assert control('key1').evaluate('n=>n.offsetLeft')==81
    page.select_option('#profile','system7')
    assert control('key1').evaluate('n=>[n.offsetLeft,n.offsetWidth]')==[74,56]
    page.select_option('#profile','win95')
    assert control('display').inner_text()=='7'
    page.click('#design')
    app('editor')
    control('path').fill('/Notes/Test.txt')
    control('body').fill('Portable note')
    press('save')
    assert control('status').inner_text()=='Saved'
    page.reload()
    page.select_option('#profile','system7')
    app('manager')
    page.get_by_text('▣  Notes',exact=True).dblclick()
    page.get_by_text('▤  Test.txt',exact=True).dblclick()
    assert control('body').input_value()=='Portable note'
    app('manager')
    page.get_by_text('▤  Test.txt',exact=True).click()
    control('name').fill('Copy.txt')
    press('b5')
    page.get_by_text('▤  Copy.txt',exact=True).dblclick()
    control('body').fill('Separate copy')
    press('save')
    app('manager')
    page.get_by_text('▤  Test.txt',exact=True).dblclick()
    assert control('body').input_value()=='Portable note'
    control('body').click()
    page.click('#keyboard')
    page.locator('#keys').get_by_text('Z',exact=True).click()
    assert 'Z' in control('body').input_value()
    page.click('#keyboard')
    app('factbook');control('query').fill('Canada');press('find')
    assert control('articles').inner_text()
    press('atlas')
    control('world').get_by_role('button',name='Canada',exact=True).first.click()
    press('read')
    assert 'Canada' in control('article').inner_text()
    app('control');press('pine')
    app('media');press('f0')
    page.wait_for_function("document.querySelector('video').currentTime>0")
    page.locator('.front .title button').last.click()
    assert not page.locator('video').count()
    assert not errors,errors
    print('Verified four desktop profiles, seven apps, breakpoint, drag, undo, saved note, article link and film playback.')
    browser.close()
