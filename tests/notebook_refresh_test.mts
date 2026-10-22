// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {NotebookRefresh} from '../assets/start/notebook_refresh.ts';
function pending(){let resolve!:(n:number)=>void,reject!:(e:unknown)=>void;const promise=new Promise<number>((a,b)=>{resolve=a;reject=b;});return {promise,resolve,reject};}
const gate=new NotebookRefresh(),accepted:number[]=[],errors:unknown[]=[];
const run=(p:ReturnType<typeof pending>)=>gate.run(()=>p.promise,n=>accepted.push(n),e=>errors.push(e));
let cases=0;
function check(f:()=>void){f();++cases;}
const old=pending(),newer=pending(),a=run(old),b=run(newer);
newer.resolve(2);await b;old.resolve(1);await a;
check(()=>assert.deepEqual(accepted,[2],'late old read cannot overwrite newer widget data'));
const retired=pending(),c=run(retired);gate.invalidate();retired.resolve(3);await c;
check(()=>assert.deepEqual(accepted,[2],'visibility retirement or save invalidates earlier read'));
const failed=pending(),d=run(failed);gate.invalidate();failed.reject(Error('stale'));await d;
check(()=>assert.deepEqual(errors,[],'retired errors cannot replace a valid newer status'));
const active=pending(),e=run(active);active.reject(Error('storage unavailable'));await e;
check(()=>assert.equal((errors[0] as Error).message,'storage unavailable'));
const resumed=pending(),f=run(resumed);resumed.resolve(4);await f;
check(()=>assert.deepEqual(accepted,[2,4],'a resumed visible widget accepts a fresh read'));
console.log(`PASS: ${cases} production notebook-refresh ordering/retirement regressions`);
