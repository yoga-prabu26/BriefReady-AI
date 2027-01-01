import test from 'node:test'
import assert from 'node:assert/strict'
import {api} from '../src/api.js'
test('access code goes only to live endpoints, not URL, body or public demo', async t=>{
 const calls=[]
 const original=globalThis.fetch
 globalThis.fetch=async (url, options)=>{calls.push({url,options});return new Response('{}',{headers:{'Content-Type':'application/json'}})}
 t.after(()=>{globalThis.fetch=original})
 for(const path of ['analyze','reply','demo','reset']) await api(path,{source:'sample'},'test-code')
 for(const [i,call] of calls.entries()){
  assert.ok(!call.url.includes('test-code'))
  assert.ok(!call.options.body.includes('test-code'))
  assert.equal(call.options.headers['X-BriefReady-Access'],i<2?'test-code':undefined)
 }
})
