// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {appearanceDefaults} from '../assets/start/appearance_schema.ts';
import {emptyLookLibrary,lookName,validateLooks,validateLookLibrary,nextLookLibrary,rollbackLookLibrary,LookLibraryConflict} from '../assets/start/preset_library.ts';
let cases=0;const check=(fn:()=>void)=>{fn();++cases;};
const item={id:'aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee',name:'My quiet look',appearance:structuredClone(appearanceDefaults)};
check(()=>assert.deepEqual(validateLookLibrary(undefined),emptyLookLibrary()));
check(()=>assert.equal(lookName('  Porcelain  '),'Porcelain'));
check(()=>assert.equal(lookName('e\u0301'),'é'));
for(const name of ['', ' '.repeat(3),'x'.repeat(49),'hidden\u202e','zero\u200b','line\nname']) {check(()=>assert.throws(()=>lookName(name)));}
for(const value of [null,{},[...new Array(17).fill(item)],[item,item],[{...item,id:'bad'}],[{...item,name:' Leading'}],[{...item,notes:'private'}],[{...item,appearance:{...appearanceDefaults,history:[]}}],[{...item,appearance:{...appearanceDefaults,accentColor:'url(x)'}}]]) {check(()=>assert.throws(()=>validateLooks(value)));}
check(()=>assert.throws(()=>validateLooks([item,{...item,id:'bbbbbbbb-bbbb-cccc-dddd-eeeeeeeeeeee',name:'MY QUIET LOOK'}])));
let record=nextLookLibrary(undefined,0,[item]);
check(()=>assert.equal(record.revision,1));
check(()=>assert.deepEqual(record.previous,[[]]));
check(()=>{const copy=validateLookLibrary(record);copy.items[0]!.appearance.toolbarActions.push('copy-url');assert.equal(record.items[0]!.appearance.toolbarActions.length,0);});
check(()=>assert.throws(()=>nextLookLibrary(record,0,[]),e=>e instanceof LookLibraryConflict&&e.latest.items[0]!.name===item.name));
const prior=structuredClone(record);const deleted=nextLookLibrary(record,1,[]);
check(()=>assert.deepEqual(deleted.previous[0],[item]));
check(()=>assert.deepEqual(record,prior));
const recovered=nextLookLibrary(deleted,2,deleted.previous[0]!);
check(()=>assert.deepEqual(recovered.items,[item]));
const rollback=rollbackLookLibrary(recovered,3,prior);
check(()=>assert.equal(rollback.revision,4));
check(()=>assert.deepEqual(rollback.items,prior.items));
check(()=>assert.deepEqual(rollback.previous,prior.previous));
check(()=>assert.throws(()=>rollbackLookLibrary(rollback,3,prior),LookLibraryConflict));
for(let i=0;i<10;i++) {record=nextLookLibrary(record,record.revision,[{...item,name:'Look '+i}]);}
check(()=>assert.equal(record.previous.length,4));
for(const value of [null,[],{}, {...record,version:2},{...record,revision:-1},{...record,revision:NaN},{...record,revision:1.5},{...record,path:'/private/file'}, {...record,previous:new Array(5).fill([])},{...record,previous:[[{...item,appearance:{...appearanceDefaults,media:'/Users/file'}}]]}, {...record,items:[{...item,name:'x'.repeat(262145)}]}]) {check(()=>assert.throws(()=>validateLookLibrary(value)));}
check(()=>assert.throws(()=>nextLookLibrary({...record,revision:Number.MAX_SAFE_INTEGER},Number.MAX_SAFE_INTEGER,[])));
check(()=>assert.throws(()=>rollbackLookLibrary({...record,revision:Number.MAX_SAFE_INTEGER},Number.MAX_SAFE_INTEGER,prior)));
check(()=>{const bad={...record,version:9};const copy=structuredClone(bad);assert.throws(()=>nextLookLibrary(bad,record.revision,[]));assert.deepEqual(bad,copy);});
check(()=>{const legacy={version:1,colorScheme:1,accentColor:'#123456',sidebarWidth:288,showClock:false,showShortcuts:true};assert.equal(validateLooks([{...item,appearance:legacy}])[0]!.appearance.version,5);});
check(()=>{const text=JSON.stringify(record);assert.ok(!text.includes('wallpaperKey'));assert.ok(!text.includes('notebook.note'));assert.ok(!text.includes('cookie'));});
console.log(`PASS: ${cases} saved-look validation, bounds, recovery and conflict checks; IndexedDB/native UI remain separate runtime gates`);
