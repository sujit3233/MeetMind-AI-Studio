import subprocess,os,time,io,wave,struct,math
from playwright.sync_api import sync_playwright
server=subprocess.Popen(['node','tests/preview.js'],env={**os.environ,'MOCK_AI':'1'},stdout=subprocess.DEVNULL)
try:
 time.sleep(.5)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--disable-dev-shm-usage'])
  context=browser.new_context(viewport={'width':1440,'height':1000},permissions=['microphone'],accept_downloads=True)
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8788/');page.locator('#ai-status').wait_for(state='attached');page.screenshot(path='/mnt/data/MeetMind-home.png',full_page=True)
  page.get_by_role('link',name='Start a session').click();page.locator('#ai-status.ok').wait_for();page.locator('#consent').check();page.locator('#cloud-consent').check()
  page.locator('#session-name').fill('Browser smoke test')
  buf=io.BytesIO()
  with wave.open(buf,'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b''.join(struct.pack('<h',int(3000*math.sin(i*.1))) for i in range(16000)))
  page.locator('#upload').set_input_files({'name':'test.wav','mimeType':'audio/wav','buffer':buf.getvalue()});page.wait_for_function("document.querySelector('#message').textContent.includes('Audio imported')")
  page.locator('#transcribe').click();page.wait_for_function("document.querySelector('#transcript').value.includes('Mock transcription')")
  page.get_by_role('tab',name='Smart notes').click();page.locator('#generate').click();page.wait_for_function("document.querySelector('#notes').value.includes('Mock AI response')")
  page.get_by_role('tab',name='Ask MeetMind').click();page.locator('#question').fill('What happened?');page.locator('#ask').click();page.wait_for_function("document.querySelector('#answer').textContent.includes('Mock AI response')")
  page.get_by_role('tab',name='Transcript').click();page.screenshot(path='/mnt/data/MeetMind-studio.png',full_page=True)
  with page.expect_download() as d:page.locator('#export-audio').click()
  assert d.value.suggested_filename.endswith('.wav')
  page.locator('nav a[data-nav=library]').click();page.get_by_role('heading',name='Browser smoke test').wait_for();page.get_by_role('button',name='Open',exact=True).click();page.wait_for_function("document.querySelector('#transcript').value.includes('Mock transcription')")
  page.locator('#new-session').click();page.locator('#session-name').fill('Mic test');page.locator('#start').click();page.wait_for_function("document.querySelector('#rec-state').textContent==='RECORDING'");page.wait_for_timeout(1100);page.locator('#bookmark').click();page.locator('#pause').click();page.wait_for_function("document.querySelector('#message').textContent.includes('Paused')");page.locator('#pause').click();page.wait_for_timeout(800);page.locator('#stop').click();page.wait_for_function("document.querySelector('#message').textContent.includes('Recording saved')");assert page.locator('#export-audio').is_enabled()
  page.locator('nav a[data-nav=library]').click();page.get_by_role('heading',name='Mic test').wait_for();page.reload();page.get_by_role('heading',name='Mic test').wait_for();assert not errors,errors
  mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1);mobile.goto('http://127.0.0.1:8788/');assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');mobile.screenshot(path='/mnt/data/MeetMind-mobile.png',full_page=True);mobile.goto('http://127.0.0.1:8788/#studio');assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');browser.close()
  print('PASS: desktop/mobile layout, file import, mocked transcription/notes/Q&A, export, library reload, synthetic microphone recording/pause/resume/bookmark/stop. No uncaught browser errors.')
finally:
 server.terminate();server.wait()
