// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {contrast,resolveAccent} from '../assets/start/appearance_color.ts';
assert.equal(contrast([0,0,0],[255,255,255]),21);
assert.equal(contrast([0,0,0],[0,0,0]),1);
let cases=2;
for(const dark of [false,true]){for(const crimson of [false,true]){
 for(const r of [0,51,102,153,204,255]){for(const g of [0,51,102,153,204,255]){for(const b of [0,51,102,153,204,255]){
  const hex='#'+[r,g,b].map(v=>v.toString(16).padStart(2,'0')).join('');const c=resolveAccent(hex,dark,crimson);
  assert.ok(contrast(c.rgb,c.background)>=4.5,hex);assert.ok(contrast(c.rgb,c.onAccent==='#000000'?[0,0,0]:[255,255,255])>=4.5,hex);++cases;
 }}}
}}
assert.deepEqual(resolveAccent('url(file:///test)',false,false),resolveAccent('',false,false));++cases;
console.log(`PASS: ${cases} accent/surface and filled-action contrast cases (OS/VoiceOver qualification separate)`);
