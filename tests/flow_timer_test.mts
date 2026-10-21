// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {parseTimer,timerDefaults} from '../assets/start/flow_widgets.ts';
const now=1_000_000_000;
assert.deepEqual(parseTimer(JSON.stringify(timerDefaults),now),timerDefaults);
let cases=1;
for(const change of [{minutes:0},{minutes:91},{minutes:1.2},{minutes:'25'},
 {version:2},{remaining:-1},{remaining:5_400_001},{remaining:null},
 {deadline:now+5_400_001},{deadline:-1},{deadline:'0'},{notes:'private'}]) {
 assert.throws(()=>parseTimer(JSON.stringify({...timerDefaults,...change}),now));++cases;
}
for(const minutes of [1,25,90]) {
 const state={...timerDefaults,minutes,remaining:minutes*60000,deadline:now+minutes*60000};
 assert.deepEqual(parseTimer(JSON.stringify(state),now),state);++cases;
}
for(const text of ['null','[]','{}','{',' '.repeat(1025)]) {assert.throws(()=>parseTimer(text,now));++cases;}
console.log(`PASS: ${cases} local timer validation cases`);
