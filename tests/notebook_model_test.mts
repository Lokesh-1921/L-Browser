// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {emptyRecord,emptyContent,validateContent,validateRecord,nextRecord,NotebookConflict} from '../assets/start/notebook_model.ts';
let cases=0;const check=(fn:()=>void)=>{fn();++cases;};
const id='aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee';
const task={id,text:'Test-only task',done:false};
check(()=>assert.deepEqual(validateRecord(undefined),emptyRecord()));
check(()=>assert.deepEqual(validateContent({note:'<script>untrusted text</script>',tasks:[task]}),{note:'<script>untrusted text</script>',tasks:[task]}));
for(const v of [null,[],{}, {note:'x',tasks:[],path:'/etc/passwd'}, {note:1,tasks:[]}, {note:'x'.repeat(8193),tasks:[]}, {note:'x',tasks:new Array(33).fill(task)}, {note:'',tasks:[{...task,done:'true'}]}, {note:'',tasks:[{...task,text:''}]}, {note:'',tasks:[{...task,text:'x'.repeat(257)}]}, {note:'',tasks:[{...task,id:'x'}]}, {note:'',tasks:[task,task]}, {note:'',tasks:[{...task,html:'<b>'}]}]){check(()=>assert.throws(()=>validateContent(v)));}
const boundary={note:'😀'.repeat(4096),tasks:Array.from({length:32},(_,i)=>({...task,id:('00000000-0000-0000-0000-'+String(i).padStart(12,'0'))}))};
check(()=>assert.deepEqual(validateContent(boundary),boundary));
let saved=nextRecord(undefined,0,{note:'first',tasks:[task]},100);
check(()=>assert.equal(saved.current.revision,1));
check(()=>assert.equal(saved.history.length,0));
const copy=validateRecord(saved);copy.current.content.tasks[0]!.text='changed copy';
check(()=>assert.equal(saved.current.content.tasks[0]!.text,task.text));
const stale=structuredClone(saved);
saved=nextRecord(saved,1,{note:'second',tasks:[{...task,done:true}]},101);
check(()=>assert.equal(saved.history[0]!.content.note,'first'));
check(()=>assert.equal(saved.current.content.tasks[0]!.done,true));
check(()=>assert.throws(()=>nextRecord(saved,stale.current.revision,{note:'stale draft',tasks:[]},102),e=>e instanceof NotebookConflict&&e.record.current.content.note==='second'));
check(()=>assert.equal(stale.current.content.note,'first'));
const same=nextRecord(saved,2,saved.current.content,103);
check(()=>assert.deepEqual(same,saved));
for(let i=0;i<15;++i){saved=nextRecord(saved,saved.current.revision,{note:'version '+i,tasks:[]},104+i);}
check(()=>assert.equal(saved.history.length,8));
check(()=>assert.equal(saved.history[0]!.revision,saved.current.revision-1));
check(()=>assert.equal(saved.history[7]!.revision,saved.current.revision-8));
const prior=structuredClone(saved);
const cleared=nextRecord(saved,saved.current.revision,emptyContent(),200);
check(()=>assert.deepEqual(cleared.current.content,emptyContent()));
check(()=>assert.deepEqual(cleared.history[0]!.content,saved.current.content));
const restored=nextRecord(cleared,cleared.current.revision,cleared.history[0]!.content,201);
check(()=>assert.deepEqual(restored.current.content,saved.current.content));
check(()=>assert.deepEqual(saved,prior));
for(const v of [null,[],{}, {...saved,version:2}, {...saved,history:new Array(9).fill(saved.current)}, {...saved,extra:'x'}, {...saved,current:{...saved.current,revision:-1}}, {...saved,current:{...saved.current,savedAt:NaN}}, {...saved,history:[saved.current]}, {...saved,history:[saved.history[1],saved.history[0]]}, {...saved,current:{...saved.current,content:{...saved.current.content,note:'x'.repeat(8193)}}}]){check(()=>assert.throws(()=>validateRecord(v)));}
for(const time of [-1,NaN,Infinity,0,8640000000000001]){check(()=>assert.throws(()=>nextRecord(saved,saved.current.revision,emptyContent(),time)));}
check(()=>assert.throws(()=>nextRecord({...saved,current:{...saved.current,revision:Number.MAX_SAFE_INTEGER}},Number.MAX_SAFE_INTEGER,emptyContent(),500)));
check(()=>assert.throws(()=>nextRecord({...saved,version:2},saved.current.revision,emptyContent(),500)));
check(()=>assert.deepEqual(saved,prior));
console.log(`PASS: ${cases} notebook validation, recovery, history and conflict checks (actual storage/UI require runtime)`);
