// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {parseAppearance} from '../assets/start/appearance_schema.ts';
const valid = {version:1, colorScheme:0, accentColor:'', sidebarWidth:288,
               showClock:false, showShortcuts:true};
let cases = 0;
for (const width of [224,288,400]) {
  const value = {...valid, sidebarWidth:width};
  assert.deepEqual(parseAppearance(JSON.stringify(value)), value); ++cases;
}
for (const change of [{version:2}, {colorScheme:3}, {colorScheme:'1'},
  {sidebarWidth:223}, {sidebarWidth:401}, {sidebarWidth:288.5},
  {accentColor:'#abcd'}, {accentColor:'javascript:test'}, {showClock:'true'},
  {showShortcuts:0}, {history:[]}, {password:'test-only'}, {sidebarWidth:{}}]) {
  assert.throws(() => parseAppearance(JSON.stringify({...valid,...change}))); ++cases;
}
for (const text of ['null','[]','{}','{',
  JSON.stringify(valid).replace('"version":1','"version":1,"version":1'),
  JSON.stringify(valid).replace('"version":1','"version":1,"ver\\u0073ion":1'),
  ' '.repeat(65537), '{"__proto__":{}}']) {
  assert.throws(() => parseAppearance(text)); ++cases;
}
assert.deepEqual(parseAppearance(' \n'+JSON.stringify({...valid,accentColor:'#Aa10Ff'})+'\n'),
                 {...valid,accentColor:'#Aa10Ff'}); ++cases;
assert.equal(Object.prototype.hasOwnProperty.call(valid,'history'), false);
console.log(`PASS: ${cases} appearance import validation cases`);
