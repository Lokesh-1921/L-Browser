// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Exercise the production scene with browser lifecycle events and a deterministic clock.
import assert from 'node:assert/strict';
const g=globalThis as any;
const frames=new Map<number,(time:number)=>void>();
const timers=new Map<number,()=>void>();let handle=0,draws=0,ticks=0,cases=0,brushes=0;
const doc=new EventTarget() as any;doc.visibilityState='visible';doc.hasFocus=()=>false;
const win=new EventTarget() as any;win.devicePixelRatio=4;
g.document=doc;g.window=win;
g.requestAnimationFrame=(fn:(time:number)=>void)=>{frames.set(++handle,fn);return handle;};
g.cancelAnimationFrame=(id:number)=>frames.delete(id);
win.setTimeout=(fn:()=>void)=>{timers.set(++handle,fn);return handle;};g.clearTimeout=(id:number)=>timers.delete(id);
const media=new Map<string,any>();
g.matchMedia=(query:string)=>{const value=new EventTarget() as any;value.matches=false;media.set(query,value);return value;};
let observer:any;
g.ResizeObserver=class { disconnected=false;callback:()=>void;constructor(callback:()=>void){this.callback=callback;observer=this;}observe(){}disconnect(){this.disconnected=true;}};
g.getComputedStyle=()=>({getPropertyValue:(name:string)=>name==='--flow-primary'?'#e53950':'#ff536a'});
g.Path2D=class {moveTo(){}lineTo(){}};
const context={clearRect(){++draws;},createLinearGradient(){++brushes;return {addColorStop(){}};},stroke(){}};
class Canvas extends EventTarget {width=300;height=150;dataset:any={};bounds={width:1920,height:1080};getContext(){return context;}getBoundingClientRect(){return this.bounds;}}
const canvas=new Canvas();const status={textContent:''};
const {FlowScene}=await import('../assets/start/flow_scene.ts');
const scene=new FlowScene(canvas as any,()=>++ticks,status as any);
function check(fn:()=>void){fn();++cases;}
function raf(time:number){const pending=[...frames.values()];frames.clear();for(const fn of pending){fn(time);}}
function visibility(value:string){doc.visibilityState=value;doc.dispatchEvent(new Event('visibilitychange'));}
function event(name:string,persisted=false){const e=new Event(name);Object.defineProperty(e,'persisted',{value:persisted});win.dispatchEvent(e);}
check(()=>assert.ok(draws>0,'complete static poster before animation'));
scene.update(1,1,false,false);
check(()=>{assert.equal(doc.hasFocus(),false);assert.equal(frames.size,1,'visible Cmd+T page runs while native omnibox owns focus');assert.equal(canvas.dataset.state,'running');});
check(()=>{assert.ok(canvas.width<=960&&canvas.height<=540,'render dimensions remain bounded on a 4x display');});
const initialBrushes=brushes;raf(16);
check(()=>{assert.equal(frames.size,0,'no RAF churn between bounded drawing intervals');assert.equal(timers.size,1,'one cadence wake');});
const cadence=[...timers.values()][0]!;timers.clear();cadence();raf(100);
check(()=>assert.equal(brushes,initialBrushes,'gradient brush reused across frames'));
const wake=[...timers.values()][0]!;timers.clear();wake();
check(()=>assert.ok(draws>1,'production drawing advances'));
const stale=[...frames.values()][0]!;
visibility('hidden');const atHide=draws;
check(()=>{assert.equal(frames.size,0);assert.equal(timers.size,0,'hidden page stops all work');});
stale(300);
check(()=>{assert.equal(draws,atHide);assert.equal(frames.size,0,'cancelled generation cannot restart itself');});
visibility('visible');
check(()=>assert.equal(frames.size,1,'visible again resumes without click or reload'));
for(let i=0;i<30;i++){scene.update(1,1,false,false);visibility('hidden');visibility('visible');assert.equal(frames.size,1);assert.equal(timers.size,0);}
check(()=>assert.equal(frames.size,1,'rapid changes retain exactly one loop'));
scene.update(1,1,true,false);
check(()=>{assert.equal(frames.size,0);assert.equal(timers.size,1);assert.equal(canvas.dataset.state,'still');});
const stillDraws=draws;const beat=[...timers.values()][0]!;timers.clear();beat();
check(()=>{assert.equal(draws,stillDraws,'static timer heartbeat does not redraw');assert.equal(timers.size,1);});
scene.update(1,1,false,true);
check(()=>assert.equal(frames.size,0,'focused/edited widgets pause decorative work'));
scene.update(1,1,false,false);
const reduced=media.get('(prefers-reduced-motion: reduce)');reduced.matches=true;reduced.dispatchEvent(new Event('change'));
check(()=>assert.equal(frames.size,0,'OS reduced motion takes priority'));
reduced.matches=false;reduced.dispatchEvent(new Event('change'));
check(()=>assert.equal(frames.size,1));
const forced=media.get('(forced-colors: active)');forced.matches=true;forced.dispatchEvent(new Event('change'));
check(()=>assert.equal(frames.size,0,'forced colors keep static accessible fallback'));
forced.matches=false;forced.dispatchEvent(new Event('change'));
canvas.bounds={width:0,height:0};observer.callback();
check(()=>assert.equal(frames.size,0,'zero-sized initial canvas waits for real layout'));
canvas.bounds={width:2560,height:1440};scene.update(1,2,false,false);observer.callback();
check(()=>{assert.ok(canvas.width<=1280&&canvas.height<=720);assert.equal(frames.size,1,'resize starts automatically');});
canvas.dispatchEvent(new Event('contextlost'));
check(()=>{assert.equal(frames.size,0);assert.equal(canvas.dataset.state,'fallback');assert.equal(timers.size,1);});
canvas.dispatchEvent(new Event('contextrestored'));
check(()=>{assert.equal(frames.size,1);assert.equal(timers.size,0);});
event('pagehide',true);
check(()=>{assert.equal(frames.size,0);assert.equal(timers.size,0);});
event('pageshow',true);
check(()=>assert.equal(frames.size,1,'restored page resumes'));
doc.dispatchEvent(new Event('freeze'));check(()=>assert.equal(frames.size,0));
doc.dispatchEvent(new Event('resume'));check(()=>assert.equal(frames.size,1));
scene.update(1,0,false,false);check(()=>{assert.equal(frames.size,0);assert.equal(timers.size,1,'performance Still keeps local clock');});
scene.update(1,1,false,false);const retired=[...frames.values()][0]!;event('pagehide',false);
check(()=>{assert.equal(frames.size,0);assert.equal(timers.size,0);assert.equal(observer.disconnected,true);});
retired(500);visibility('hidden');visibility('visible');event('pageshow');scene.update(1,1,false,false);observer.callback();
check(()=>{assert.equal(frames.size,0);assert.equal(timers.size,0,'retired document cannot leak or resurrect work');});
const background=new Canvas();doc.visibilityState='hidden';const before=draws;const second=new FlowScene(background as any,()=>++ticks,status as any);second.update(1,1,false,false);
check(()=>{assert.ok(draws>before,'background creation receives a static poster');assert.equal(frames.size,0);assert.equal(timers.size,0);});
visibility('visible');check(()=>assert.equal(frames.size,1,'background-created tab starts on selection'));
second.dispose();
console.log(`PASS: ${cases} production scene lifecycle regression checks`);
