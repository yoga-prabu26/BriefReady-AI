import sys,importlib.util,threading,time,socket,tempfile,os
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright
import uvicorn
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
spec=importlib.util.spec_from_file_location('qa',root/'tests/test_api.py')
qa=importlib.util.module_from_spec(spec);spec.loader.exec_module(qa)
patch=pytest.MonkeyPatch();fixture=qa.client.__wrapped__(patch);next(fixture)
with socket.socket() as sock:
 sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
server=uvicorn.Server(uvicorn.Config(qa.server.app,host='127.0.0.1',port=port,log_level='warning'))
thread=threading.Thread(target=server.run,daemon=True);thread.start()
for _ in range(100):
 if server.started:break
 time.sleep(.05)
assert server.started
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote','--single-process'],headless=True)
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce',accept_downloads=True)
 page.set_default_timeout(7000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(f'http://127.0.0.1:{port}/',wait_until='networkidle')
 assert page.locator('.brand-lockup').first.evaluate('(img)=>img.complete&&img.naturalWidth>0')
 
 page.get_by_role('button',name='Analyze a request',exact=True).click()
 page.locator('#request-input').fill('We need to display 8 products.')
 page.get_by_role('button',name='Analyze request',exact=True).click()
 page.get_by_role('button',name='Product display',exact=False).click()
 assert page.locator('mark').inner_text()=='display 8 products'
 page.get_by_role('button',name='Fabricated feature',exact=False).click()
 assert page.get_by_text('No supporting quotation').is_visible()
 
 page.get_by_role('button',name='Clarifications',exact=True).click()
 page.locator('#client-reply').fill('Deliver by 20 January.')
 page.get_by_role('button',name='Review reply & update').click()
 page.get_by_text('1 of 2 resolved').wait_for(state='visible')
 page.get_by_role('button',name='Evidence review',exact=True).click()
 page.get_by_role('button',name='Delivery date',exact=False).click()
 assert page.locator('mark').inner_text()=='Deliver by 20 January.'
 page.get_by_role('button',name='Project brief',exact=True).click()
 assert 'Deliver by 20 January. [M2]' in page.locator('#brief-edit').input_value()
 with page.expect_download() as d:page.get_by_role('button',name='Download PDF').click()
 pdf=Path(d.value.path()).read_bytes();assert pdf.startswith(b'%PDF')
 page.locator('#brief-edit').fill('CUSTOM REVIEW DRAFT')
 with page.expect_download() as d:page.get_by_role('button',name='Download TXT').click()
 assert Path(d.value.path()).read_text()=='CUSTOM REVIEW DRAFT'
 page.get_by_role('button',name='Overview',exact=True).click()
 page.get_by_role('button',name='Project brief',exact=True).click()
 assert page.locator('#brief-edit').input_value()=='CUSTOM REVIEW DRAFT'
 page.get_by_role('button',name='Back to home').click()
 page.get_by_role('button',name='Try guided demo',exact=True).click()
 page.get_by_role('button',name='Product catalogue',exact=False).click()
 assert page.locator('mark').inner_text()=='50 products'
 page.get_by_role('button',name='Clarifications',exact=True).click()
 page.get_by_role('button',name='Load sample reply').click()
 page.get_by_role('button',name='Review reply & update').click()
 assert page.get_by_text('4 of 5 resolved').is_visible()
 page.set_viewport_size({'width':390,'height':844})
 page.get_by_role('button',name='Open menu').click()
 page.get_by_role('button',name='Evidence review',exact=True).click()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close()
 print('PASS browser: logo, live analysis with simulated provider, rejected proof, reply M2, PDF/TXT downloads, retained edit, offline demo, mobile and no JS errors')
server.should_exit=True
thread.join(timeout=5)
patch.undo()
