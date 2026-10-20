// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {parseAppearance,appearanceDefaults} from '../assets/start/appearance_schema.ts';
const valid={...appearanceDefaults,toolbarActions:['downloads','bookmarks']};
const legacy={version:1,colorScheme:0,accentColor:'',sidebarWidth:288,showClock:false,showShortcuts:true};
let cases=0;
function reject(value:unknown) { assert.throws(()=>parseAppearance(typeof value==='string'?value:JSON.stringify(value))); ++cases; }
for(const width of [224,288,400]) {
 const value={...valid,sidebarWidth:width}; assert.deepEqual(parseAppearance(JSON.stringify(value)),value); ++cases;
}
for(const actions of [[],['print'],['copy-url','find','history','downloads','bookmarks','print']]) {
 const value={...valid,toolbarActions:actions}; assert.deepEqual(parseAppearance(JSON.stringify(value)),value); ++cases;
}
for(const change of [{version:3},{version:'2'},{colorScheme:3},{colorScheme:'1'},
 {sidebarWidth:223},{sidebarWidth:401},{sidebarWidth:288.5},{accentColor:'#abcd'},
 {accentColor:'javascript:test'},{showClock:'true'},{showShortcuts:0},{history:[]},
 {password:'test-only'},{sidebarWidth:{}},{density:2},{density:'0'},
 {toolbarActions:['unknown']},{toolbarActions:['find','find']},{toolbarActions:[{}]},
 {toolbarActions:'print'},{toolbarActions:[null]},{toolbarActions:['Find']},
 {contentRadius:16},{contentRadius:'8'},{backgroundStyle:2},{toolbarLabels:1},
 {reduceMotion:'true'},{showBookmarksBar:null},{sidebarCollapsed:[]},{showGreeting:1}]) { reject({...valid,...change}); }
for(const text of ['null','[]','{}','{',
 JSON.stringify(valid).replace('"version":2','"version":2,"version":2'),
 JSON.stringify(valid).replace('"version":2','"version":2,"ver\\u0073ion":2'),
 ' '.repeat(65537),'{"__proto__":{}}']) { reject(text); }
assert.deepEqual(parseAppearance(JSON.stringify(legacy)),{...appearanceDefaults,toolbarActions:[]}); ++cases;
const preserved={...valid,density:1,contentRadius:12,toolbarLabels:true};
const migrated=parseAppearance(JSON.stringify({...legacy,colorScheme:2}),preserved);
assert.deepEqual(migrated,{...preserved,...legacy,version:2,colorScheme:2}); ++cases;
migrated.toolbarActions.push('find'); assert.equal(preserved.toolbarActions.includes('find'),false); ++cases;
reject({...legacy,toolbarActions:[]});
reject(JSON.stringify(legacy).replace('"version":1','"version":1,"ver\\u0073ion":1'));
assert.deepEqual(parseAppearance(' \n'+JSON.stringify({...valid,accentColor:'#Aa10Ff'})+'\n'),{...valid,accentColor:'#Aa10Ff'}); ++cases;
assert.equal(Object.prototype.hasOwnProperty.call(appearanceDefaults,'history'),false);
console.log(`PASS: ${cases} appearance/layout validation and migration cases`);
