// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {parseAppearance,appearanceDefaults} from '../assets/start/appearance_schema.ts';
const notebookKeys=['showNotebook','notebookX','notebookY','notebookWidth','notebookHeight'];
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
for(const change of [{version:6},{version:'2'},{colorScheme:3},{colorScheme:'1'},
 {sidebarWidth:223},{sidebarWidth:401},{sidebarWidth:288.5},{accentColor:'#abcd'},
 {accentColor:'javascript:test'},{showClock:'true'},{showShortcuts:0},{history:[]},
 {password:'test-only'},{sidebarWidth:{}},{density:2},{density:'0'},
 {toolbarActions:['unknown']},{toolbarActions:['find','find']},{toolbarActions:[{}]},
 {toolbarActions:'print'},{toolbarActions:[null]},{toolbarActions:['Find']},
 {contentRadius:16},{contentRadius:'8'},{backgroundStyle:2},{toolbarLabels:1},
 {reduceMotion:'true'},{showBookmarksBar:null},{sidebarCollapsed:[]},{showGreeting:1}]) { reject({...valid,...change}); }
for(const text of ['null','[]','{}','{',
 JSON.stringify(valid).replace('"version":5','"version":5,"version":5'),
 JSON.stringify(valid).replace('"version":5','"version":5,"ver\\u0073ion":3'),
 ' '.repeat(65537),'{"__proto__":{}}']) { reject(text); }
assert.deepEqual(parseAppearance(JSON.stringify(legacy)),{...appearanceDefaults,toolbarActions:[]}); ++cases;
const preserved={...valid,density:1,contentRadius:12,toolbarLabels:true};
const migrated=parseAppearance(JSON.stringify({...legacy,colorScheme:2}),preserved);
assert.deepEqual(migrated,{...preserved,...legacy,version:5,colorScheme:2}); ++cases;
migrated.toolbarActions.push('find'); assert.equal(preserved.toolbarActions.includes('find'),false); ++cases;
reject({...legacy,toolbarActions:[]});
reject(JSON.stringify(legacy).replace('"version":1','"version":1,"ver\\u0073ion":1'));
assert.deepEqual(parseAppearance(' \n'+JSON.stringify({...valid,accentColor:'#Aa10Ff'})+'\n'),{...valid,accentColor:'#Aa10Ff'}); ++cases;
assert.equal(Object.prototype.hasOwnProperty.call(appearanceDefaults,'history'),false);
console.log(`PASS: ${cases} appearance/layout validation and migration cases`);

const v2=Object.fromEntries(Object.entries(valid).filter(([key])=>!['visualStyle','sceneMode','sceneQuality','showTimer','timerX','timerY','clockX','clockY','clockWidth','clockHeight','timerWidth','timerHeight','widgetLayoutLocked',...notebookKeys].includes(key)));
v2.version=2;
const flow={...valid,visualStyle:1,sceneMode:1,sceneQuality:2,showTimer:true,timerX:800,timerY:600};
assert.deepEqual(parseAppearance(JSON.stringify(v2),flow),{...flow,...v2,version:5});++cases;
for(const change of [{visualStyle:2},{visualStyle:'1'},{sceneMode:2},{sceneQuality:3},{sceneQuality:-1},{showTimer:1},{timerX:-1},{timerX:1001},{timerY:.5},{timerY:'100'}, {notes:'private'}, {wallpaperPath:'/private/test'}, {timerState:{deadline:1}}]) {reject({...flow,...change});}
for(const x of [0,1000]) {assert.equal(parseAppearance(JSON.stringify({...flow,timerX:x})).timerX,x);++cases;}
console.log(`PASS: ${cases} total appearance/migration/private-export cases`);

const widgetKeys=['clockX','clockY','clockWidth','clockHeight','timerWidth','timerHeight','widgetLayoutLocked'];
const v3=Object.fromEntries(Object.entries(valid).filter(([k])=>!widgetKeys.includes(k)&&!notebookKeys.includes(k)));v3.version=3;
const sizes={...valid,clockWidth:408,timerHeight:360,widgetLayoutLocked:true};
assert.deepEqual(parseAppearance(JSON.stringify(v3),sizes),{...sizes,...v3,version:5});++cases;
for(const change of [{clockX:-1},{clockY:1001},{clockWidth:263},{clockWidth:481},{timerWidth:1},{clockHeight:239},{timerHeight:287},{timerHeight:457},{widgetLayoutLocked:'true'},{videoBlob:'private'}]){reject({...valid,...change});}
console.log(`PASS: ${cases} total v4 appearance/migration/private-export checks`);

const v4=Object.fromEntries(Object.entries(valid).filter(([k])=>!notebookKeys.includes(k)));v4.version=4;
const notebook={...valid,showNotebook:true,notebookWidth:408,notebookHeight:360,notebookX:123,notebookY:890};
assert.deepEqual(parseAppearance(JSON.stringify(v4),notebook),{...notebook,...v4,version:5});++cases;
for(const change of [{notebookX:-1},{notebookX:1001},{notebookY:.5},{notebookWidth:263},{notebookWidth:481},{notebookHeight:263},{notebookHeight:457},{showNotebook:1},{note:'private'},{tasks:[]},{history:[]}]){reject({...notebook,...change});}
assert.equal(Object.keys(parseAppearance(JSON.stringify(notebook))).length,33);++cases;
console.log(`PASS: ${cases} total v5 appearance/migration/private-export checks`);
