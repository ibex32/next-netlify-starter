import {flag} from '../flag.js';import assert from 'node:assert';
let t=0;const m={},store={getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=v},f=flag('test',{store,now:()=>t});
f.played('old');t=10000;f.played('gate-shut-1',{metres:12.4});t=11500;f.played('crow-1');t=12000;const e=f.broke();
assert.deepEqual(e.heard.map(h=>h.id),['crow-1','gate-shut-1']);assert.equal(e.heard[1].ago,2);assert.match(f.text(),/gate-shut-1 at 12 m, 2 s before/);assert.equal(flag('test',{store}).all().length,1);
assert.equal(flag('x',{store:{getItem(){throw 1},setItem(){throw 1}}}).broke().heard.length,0);console.log('flag: all good');
