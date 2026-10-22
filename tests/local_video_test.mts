// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
const g=globalThis as any;
const doc=new EventTarget() as any;doc.visibilityState='visible';g.document=doc;
const win=new EventTarget() as any;g.window=win;
const queries=new Map<string,any>();g.matchMedia=(q:string)=>{const v=new EventTarget() as any;v.matches=false;queries.set(q,v);return v;};
let created=0,revoked=0;g.URL.createObjectURL=()=>`blob:test-${++created}`;g.URL.revokeObjectURL=()=>++revoked;
const {LocalVideo,videoDefaults,validateVideoSettings,validateVideoHeader,validateVideoMetadata}=await import('../assets/start/local_video.ts');
let cases=0;function check(fn:()=>void){fn();++cases;}
check(()=>assert.deepEqual(validateVideoSettings(videoDefaults),videoDefaults));
for(const v of [null,[],{}, {...videoDefaults,script:'x'},{...videoDefaults,version:2},{...videoDefaults,x:-1},{...videoDefaults,y:101},{...videoDefaults,speed:10},{...videoDefaults,overlay:0},{...videoDefaults,blur:Infinity},{...videoDefaults,brightness:NaN},{...videoDefaults,paused:'false'},{...videoDefaults,fit:'file:///etc/passwd'}]) {check(()=>assert.throws(()=>validateVideoSettings(v)));}
const header=new Uint8Array([0x1a,0x45,0xdf,0xa3,...new TextEncoder().encode('webm')]);
check(()=>validateVideoHeader(header,1024));
for(const [h,size] of [[header,0],[header,33*1024*1024],[new Uint8Array([1,2]),50],[new TextEncoder().encode('webm'),100]] as const){check(()=>assert.throws(()=>validateVideoHeader(h,size)));}
check(()=>validateVideoMetadata(1920,1080,180));check(()=>validateVideoMetadata(1080,1920,2));
for(const m of [[NaN,100,1],[100,Infinity,1],[.5,100,1],[0,10,1],[3840,2160,1],[1920,1920,10],[1920,1080,Infinity],[100,100,181],[100,100,0]]){check(()=>assert.throws(()=>validateVideoMetadata(...m as [number,number,number])));}
class Video extends EventTarget {style:any={};hidden=false;paused=true;src='';muted=false;loop=false;playsInline=false;playbackRate=1;plays=0;pauses=0;loads=0;play(){this.paused=false;++this.plays;return Promise.resolve();}pause(){this.paused=true;++this.pauses;}load(){++this.loads;}removeAttribute(name:string){if(name==='src'){this.src='';}}}
const root:any={hidden:true,dataset:{},style:{setProperty(){}}};const video=new Video();const poster:any={hidden:false,style:{},removeAttribute(){}};
let errors=0;const player=new LocalVideo(root,video as any,poster,()=>++errors,()=>{});
const asset={version:1,blob:new Blob(['fixture'],{type:'video/webm'}),poster:new Blob(['poster'],{type:'image/webp'}),settings:{...videoDefaults}};
player.set(asset);check(()=>{assert.equal(video.paused,false);assert.equal(video.muted,true);assert.equal(root.dataset.playback,'playing');assert.equal(created,2);});
function visibility(v:string){doc.visibilityState=v;doc.dispatchEvent(new Event('visibilitychange'));}
visibility('hidden');check(()=>{assert.equal(video.paused,true);assert.equal(poster.hidden,false);});
visibility('visible');check(()=>assert.equal(video.paused,false));
player.configure({...videoDefaults,paused:true});check(()=>assert.equal(video.paused,true));
player.configure({...videoDefaults});player.enable(false);check(()=>assert.equal(video.paused,true));
player.enable(true);check(()=>assert.equal(video.paused,false));
const reduced=queries.get('(prefers-reduced-motion: reduce)');reduced.matches=true;reduced.dispatchEvent(new Event('change'));check(()=>assert.equal(video.paused,true));
reduced.matches=false;reduced.dispatchEvent(new Event('change'));check(()=>assert.equal(video.paused,false));
const forced=queries.get('(forced-colors: active)');forced.matches=true;forced.dispatchEvent(new Event('change'));check(()=>{assert.equal(video.paused,true);assert.equal(root.hidden,true);});
forced.matches=false;forced.dispatchEvent(new Event('change'));
const hide=new Event('pagehide');Object.defineProperty(hide,'persisted',{value:true});win.dispatchEvent(hide);check(()=>assert.equal(video.paused,true));
win.dispatchEvent(new Event('pageshow'));check(()=>assert.equal(video.paused,false));
doc.dispatchEvent(new Event('freeze'));check(()=>assert.equal(video.paused,true));doc.dispatchEvent(new Event('resume'));check(()=>assert.equal(video.paused,false));
video.dispatchEvent(new Event('error'));check(()=>{assert.equal(video.paused,true);assert.equal(errors,1);assert.equal(poster.hidden,false);});
player.set(asset);check(()=>{assert.equal(revoked,2);assert.equal(video.paused,false);});
player.set(null);check(()=>{assert.equal(revoked,4);assert.equal(root.hidden,true);assert.equal(video.paused,true);});
player.set(asset);player.dispose();const plays=video.plays;visibility('visible');win.dispatchEvent(new Event('pageshow'));player.set(asset);
check(()=>{assert.equal(video.plays,plays);assert.equal(revoked,6);assert.equal(video.paused,true);});
console.log(`PASS: ${cases} local media validation and lifecycle checks (storage/decoding require runtime)`);
