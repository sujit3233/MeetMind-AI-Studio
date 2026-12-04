import subprocess,os,time,io,wave,struct,math
from playwright.sync_api import sync_playwright
server=subprocess.Popen(['node','tests/preview.js'],env={**os.environ,'MOCK_AI':'1'},stdout=subprocess.DEVNULL)
try:
 time.sleep(.5)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--disable-dev-shm-usage'])
  context=browser.new_context(viewport={'width':1440,'height':1000},permissions=['microphone'],accept_downloads=True)
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto('http://127.0.0.1:8788/');page.locator('#profile-name').fill('Demo User');page.locator('#profile-pin').fill('123456');page.locator('#profile-submit').click();page.locator('#greeting').wait_for();assert 'Demo' in page.locator('#greeting').inner_text();page.screenshot(path='/mnt/data/MeetMind-Liquid-home.png',full_page=True);page.locator('[data-capture=meet]').first.click();assert page.locator('#source').input_value()=='both';assert 'Google Meet' in page.locator('#source-hint').inner_text();page.locator('[data-nav=home]').click();page.locator('[data-capture=zoom]').first.click();assert 'Zoom' in page.locator('#source-hint').inner_text();page.locator('[data-nav=home]').click()
  page.get_by_role('link',name='Start recording').click();page.locator('#ai-status.ok').wait_for();page.locator('#cloud-consent').check()
  page.locator('#session-name').fill('Browser smoke test')
  buf=io.BytesIO()
  with wave.open(buf,'wb') as w:
   w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b''.join(struct.pack('<h',int(3000*math.sin(i*.1))) for i in range(16000)))
  page.locator('#upload').set_input_files({'name':'test.wav','mimeType':'audio/wav','buffer':buf.getvalue()});page.wait_for_function("document.querySelector('#message').textContent.includes('Audio imported')")
  page.locator('#transcribe').click();page.wait_for_function("document.querySelector('#transcript').value.includes('Mock transcription')")
  page.get_by_role('tab',name='Smart notes').click();page.locator('#generate').click();page.wait_for_function("document.querySelector('#notes').value.includes('Mock AI response')")
  page.get_by_role('tab',name='Study quiz').click();page.locator('#quiz-generate').click();page.locator('#quiz-items input').first.check();page.locator('#quiz-submit').click();assert 'Score: 1 / 1' in page.locator('#quiz-status').inner_text();page.locator('#quiz-reset').click();assert page.locator('#quiz-submit').is_disabled();page.get_by_role('tab',name='Ask MeetMind').click();page.locator('#question').fill('What happened?');page.locator('#ask').click();page.wait_for_function("document.querySelector('#answer').textContent.includes('Mock AI response')")
  page.get_by_role('tab',name='Transcript').click();page.screenshot(path='/mnt/data/MeetMind-studio.png',full_page=True)
  with page.expect_download() as d:page.locator('#export-audio').click()
  assert d.value.suggested_filename.endswith('.wav')
  page.locator('nav a[data-nav=library]').first.click();page.get_by_role('heading',name='Browser smoke test').wait_for();page.get_by_role('button',name='Open',exact=True).click();page.wait_for_function("document.querySelector('#transcript').value.includes('Mock transcription')")
  page.locator('#new-session').click();page.locator('#source').select_option('mic');page.locator('#session-name').fill('Mic test');page.locator('#start').click();page.wait_for_function("document.querySelector('#rec-state').textContent==='RECORDING'");page.wait_for_timeout(1100);page.locator('#bookmark').click();page.locator('#pause').click();page.wait_for_function("document.querySelector('#message').textContent.includes('Paused')");page.locator('#pause').click();page.wait_for_timeout(800);page.locator('#stop').click();page.wait_for_function("document.querySelector('#message').textContent.includes('Recording saved')");assert page.locator('#export-audio').is_enabled()
  page.locator('nav a[data-nav=library]').first.click();page.get_by_role('heading',name='Mic test').wait_for();page.reload();page.get_by_role('heading',name='Mic test').wait_for();page.locator('#logout').click();page.locator('#profile-choice').select_option('new');page.locator('#profile-name').fill('Second User');page.locator('#profile-pin').fill('654321');page.locator('#profile-submit').click();page.locator('nav a[data-nav=library]').first.click();assert page.get_by_role('heading',name='Mic test').count()==0;page.locator('#logout').click();page.locator('#profile-choice').select_option(label='Demo User');page.locator('#profile-pin').fill('123456');page.locator('#profile-submit').click();page.locator('nav a[data-nav=library]').first.click();page.get_by_role('heading',name='Mic test').wait_for();assert not errors,errors
  mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=1);mobile.goto('http://127.0.0.1:8788/');mobile.locator('#profile-name').fill('Mobile');mobile.locator('#profile-pin').fill('1234');mobile.locator('#profile-submit').click();mobile.locator('#greeting').wait_for();assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');mobile.screenshot(path='/mnt/data/MeetMind-mobile.png',full_page=True);mobile.goto('http://127.0.0.1:8788/#studio');assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth');browser.close()
  print('PASS: desktop/mobile layout, file import, mocked transcription/notes/Q&A, export, library reload, synthetic microphone recording/pause/resume/bookmark/stop. No uncaught browser errors.')
finally:
 server.terminate();server.wait()
