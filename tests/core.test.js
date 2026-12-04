import test from 'node:test';import assert from 'node:assert/strict';import {wav,pcm,resample,base64,formatTime,safeName} from '../public/core.js';import {onRequest,validate,reserve,ASR,TEXT} from '../functions/api/ai.js';
const audio=base64(wav([new Int16Array(16000)]));
const env={ENABLE_CLOUD:'true',QUOTA_SALT:'test',DB:{prepare:()=>({bind:()=>({run:async()=>({meta:{changes:1}})})})},AI:{run:async(model)=>model===ASR?{text:'hello'}:{choices:[{message:{content:'summary'}}]}}};
function req(body,origin='https://meet.example'){return new Request('https://meet.example/api/ai',{method:'POST',headers:{Origin:origin,'Content-Type':'application/json','CF-Connecting-IP':'127.0.0.1'},body:JSON.stringify(body)});}
test('WAV header and length',()=>{const a=wav([new Int16Array([0,-1,1])]);assert.equal(a.length,50);assert.equal(new DataView(a.buffer).getUint32(24,true),16000);});
test('resampling duration and PCM clipping',()=>{assert.equal(resample(new Float32Array(48000),48000).length,16000);assert.deepEqual([...pcm([-2,0,2])],[-32767,0,32767]);});
test('formatting and filename',()=>{assert.equal(formatTime(3661),'01:01:01');assert.equal(safeName('a/b'),'a-b');});
test('valid audio',()=>assert.equal(validate({op:'transcribe',audio}).cost,40));
test('invalid WAV rejected',()=>assert.throws(()=>validate({op:'transcribe',audio:'A'.repeat(100)})));
test('oversized audio rejected',()=>assert.throws(()=>validate({op:'transcribe',audio:base64(wav([new Int16Array(480001)]))})));
test('invalid ask rejected',()=>assert.throws(()=>validate({op:'ask',text:'hello',question:''})));
test('oversized transcript rejected',()=>assert.throws(()=>validate({op:'notes',text:'x'.repeat(30001),question:''})));
test('cloud disabled',async()=>assert.equal((await onRequest({request:req({op:'transcribe',audio}),env:{}})).status,503));
test('origin blocked',async()=>assert.equal((await onRequest({request:req({op:'transcribe',audio},'https://other.example'),env})).status,403));
test('valid transcription mocked',async()=>{const r=await onRequest({request:req({op:'transcribe',audio}),env});assert.equal(r.status,200);assert.equal((await r.json()).text,'hello');});
test('Gemma response mocked',async()=>{const r=await onRequest({request:req({op:'notes',text:'hello',question:''}),env});assert.equal((await r.json()).text,'summary');});
test('quota blocked',async()=>{const r=await onRequest({request:req({op:'transcribe',audio}),env:{...env,DB:{prepare:()=>({bind:()=>({run:async()=>({meta:{changes:0}})})})}}});assert.equal(r.status,429);});
test('quota failure blocks AI',async()=>{const r=await onRequest({request:req({op:'transcribe',audio}),env:{...env,DB:{prepare:()=>{throw Error('down')}},AI:{run:()=>assert.fail('should not call AI')}}});assert.equal(r.status,503);});
test('provider failure handled',async()=>{const r=await onRequest({request:req({op:'transcribe',audio}),env:{...env,AI:{run:()=>{throw Error('down')}}}});assert.equal(r.status,503);});

test('speech language validation and defaults',()=>{for(const language of ['auto','en','hi','mr'])assert.equal(validate({op:'transcribe',audio,language}).language,language);assert.equal(validate({op:'transcribe',audio}).language,'auto');assert.throws(()=>validate({op:'transcribe',audio,language:'fr'}));});
test('notes language validation and defaults',()=>{for(const language of ['en','hi','mr'])assert.equal(validate({op:'notes',text:'hello',question:'',language}).language,language);assert.equal(validate({op:'notes',text:'hello',question:''}).language,'en');assert.throws(()=>validate({op:'notes',text:'hello',question:'',language:'auto'}));});
test('Whisper language forwarded and auto omitted',async()=>{for(const language of ['auto','en','hi','mr']){let input;const r=await onRequest({request:req({op:'transcribe',audio,language}),env:{...env,AI:{run:async(model,data)=>{assert.equal(model,ASR);input=data;return {text:'sample'};}}}});assert.equal(r.status,200);assert.equal(input.task,'transcribe');assert.equal(input.language,language==='auto'?undefined:language);}});
test('Gemma notes and Q&A use selected language',async()=>{for(const [language,name] of [['en','English'],['hi','Hindi (Devanagari)'],['mr','Marathi (Devanagari)']])for(const op of ['notes','ask']){let input;const r=await onRequest({request:req({op,text:'hello',question:op==='ask'?'why?':'',language}),env:{...env,AI:{run:async(model,data)=>{assert.equal(model,TEXT);input=data;return {choices:[{message:{content:'sample'}}]};}}}});assert.equal(r.status,200);assert.ok(input.messages[0].content.includes('headings in '+name));}});
