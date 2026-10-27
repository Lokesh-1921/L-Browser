// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {builtInPreset,matchesBuiltInPreset} from '../assets/start/built_in_presets.ts';
import {contrast,resolveAccent} from '../assets/start/appearance_color.ts';
import {appearanceDefaults,parseAppearance} from '../assets/start/appearance_schema.ts';
let cases=0;const check=(fn:()=>void)=>{fn();++cases;};
for(const name of ['crimson','midnight','porcelain','focus','essential','workspace','personal']){
  const patch=builtInPreset(name)!;
  const state=parseAppearance(JSON.stringify({...appearanceDefaults,...patch}));
  check(()=>assert.equal(matchesBuiltInPreset(name,state),true));
  check(()=>assert.equal(Object.hasOwn(patch,'note'),false));
  check(()=>assert.equal(Object.hasOwn(patch,'source'),false));
}
for(const name of ['constructor','toString','__proto__','unknown','']){check(()=>assert.equal(builtInPreset(name),null));}
const dark=builtInPreset('midnight')!,light=builtInPreset('porcelain')!;
check(()=>assert.equal(dark.colorScheme,2));check(()=>assert.equal(light.colorScheme,1));
for(const patch of [dark,light]){check(()=>assert.equal(patch.sceneQuality,0));check(()=>assert.equal(patch.reduceMotion,true));}
const personal=builtInPreset('personal')!;personal.toolbarActions!.push('print');
check(()=>assert.deepEqual(builtInPreset('personal')!.toolbarActions,['downloads','copy-url']));
const changed={...appearanceDefaults,...dark,accentColor:'#e53950'};
check(()=>assert.equal(matchesBuiltInPreset('midnight',changed),false));
for(const patch of [dark,light]){const c=resolveAccent(patch.accentColor!,patch.colorScheme===2,false);check(()=>assert.ok(contrast(c.rgb,c.background)>=4.5));check(()=>assert.ok(contrast(c.rgb,c.onAccent==='#000000'?[0,0,0]:[255,255,255])>=4.5));}
console.log(`PASS: ${cases} built-in preset schema, matching, private-data and isolation checks`);
