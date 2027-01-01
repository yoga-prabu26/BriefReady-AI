import {test} from 'node:test'
import assert from 'node:assert/strict'
import {SOURCE,REPLY,ORIGINAL,updatedRows,counts,quoteMatches,openRows,makeBrief} from '../src/demo.js'
test('initial status counts',()=>assert.deepEqual(counts(ORIGINAL),{Confirmed:6,Unclear:2,Missing:2,Conflict:1}))
test('all nonempty original quotes match source',()=>assert.ok(ORIGINAL.filter(r=>r.quote).every(r=>quoteMatches(r,false))))
test('missing rows do not claim a source match',()=>assert.ok(ORIGINAL.filter(r=>r.status==='Missing').every(r=>!quoteMatches(r,false))))
test('clarification resolves four decisions and retains performance gap',()=>{const rows=updatedRows(true);assert.deepEqual(counts(rows),{Confirmed:10,Unclear:1,Missing:0,Conflict:0});assert.equal(openRows(rows)[0].id,'speed')})
test('reply evidence is actually present in reply and not validated without reply',()=>{const rows=updatedRows(true).filter(r=>r.source===2);assert.equal(rows.length,4);assert.ok(rows.every(r=>REPLY.includes(r.quote)&&quoteMatches(r,true)&&!quoteMatches(r,false)))})
test('brief omits unresolved dates from confirmed section',()=>{const before=makeBrief(ORIGINAL);assert.ok(!before.split('OPEN DECISIONS')[0].includes('15 January'));assert.ok(makeBrief(updatedRows(true)).includes('The final launch date is 25 January [M2]'))})
test('sample update does not mutate initial data',()=>{updatedRows(true);assert.equal(ORIGINAL.find(r=>r.id==='launch').status,'Conflict')})
