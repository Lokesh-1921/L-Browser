// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Production controller with deterministic events; native pointer checks are separate.
import assert from 'node:assert/strict';
import {layoutDefaults} from '../assets/start/widget_layout.ts';
const g=globalThis as any;const win=new EventTarget();g.window=win;
class El extends EventTarget {
 style:any={};dataset:any={};attributes=new Set<string>();disabled=false;hidden=false;value='';checked=false;textContent='';clientWidth=1000;offsetHeight=288;captures=new Set<number>();options:any[]=[];buttons:El[]=[];
 toggleAttribute(k:string,on:boolean){if(on){this.attributes.add(k);}else{this.attributes.delete(k);}}
 focus(){doc.activeElement=this;}
 setPointerCapture(id:number){this.captures.add(id);}hasPointerCapture(id:number){return this.captures.has(id);}
 releasePointerCapture(id:number){this.captures.delete(id);this.dispatchEvent(event('lostpointercapture',{pointerId:id}));}
 querySelectorAll(){return this.buttons;}
}
class Input extends El{}g.HTMLInputElement=Input;
const names=['widget-canvas','canvas-editor','clock','focus-timer','clock-handle','clock-resize','timer-handle','timer-resize','notebook-widget','notebook-handle','notebook-resize','canvas-widget','canvas-lock','canvas-undo','canvas-redo','canvas-reset','canvas-status','canvas-size'];
const els=new Map(names.map(n=>[n,n==='canvas-lock'?new Input():new El()]));
els.get('canvas-widget')!.options=[{value:'clock',disabled:false},{value:'timer',disabled:false},{value:'notebook',disabled:false}];
const wider=new El();wider.dataset['adjust']='resize:ArrowRight';els.get('canvas-editor')!.buttons=[wider];
const doc=new EventTarget() as any;doc.body=new El();doc.getElementById=(id:string)=>els.get(id);doc.activeElement=null;g.document=doc;
let disconnected=false;g.ResizeObserver=class{constructor(_:()=>void){}observe(){}disconnect(){disconnected=true;}};
function event(name:string,props:any={}){const e=new Event(name,{cancelable:true});Object.assign(e,props);return e;}
let state={...layoutDefaults,showClock:true,showTimer:true,showNotebook:false};let commits=0,cancels=0;
const {WidgetEditor}=await import('../assets/start/widget_editor.ts');
const editor=new WidgetEditor(els.get('widget-canvas')! as any,els.get('canvas-editor')! as any,{
 state:()=>state,draft:v=>{state={...state,...v};},commit:()=>++commits,begin:()=>editor.begin(),cancel:()=>++cancels});
let cases=0;function check(fn:()=>void){fn();++cases;}
editor.begin();check(()=>assert.ok(doc.body.attributes.has('data-widget-editing')));
wider.dispatchEvent(event('click'));check(()=>{assert.equal(state.timerWidth,288);assert.equal(commits,1);assert.equal(els.get('canvas-undo')!.disabled,false);});
els.get('canvas-undo')!.dispatchEvent(event('click'));check(()=>{assert.equal(state.timerWidth,264);assert.equal(els.get('canvas-redo')!.disabled,false);});
els.get('canvas-redo')!.dispatchEvent(event('click'));check(()=>assert.equal(state.timerWidth,288));
const handle=els.get('timer-resize')!;
handle.dispatchEvent(event('pointerdown',{button:0,pointerId:1,clientX:800,clientY:200}));
win.dispatchEvent(event('pointermove',{pointerId:1,clientX:848,clientY:224}));
check(()=>{assert.equal(state.timerWidth,336);assert.equal(state.timerHeight,312);assert.equal(els.get('canvas-undo')!.disabled,true);});
const beforeCommit=commits;win.dispatchEvent(event('blur'));
check(()=>{assert.equal(state.timerWidth,288);assert.equal(state.timerHeight,288);assert.equal(commits,beforeCommit);assert.equal(handle.captures.size,0);assert.equal(els.get('canvas-undo')!.disabled,false);});
handle.dispatchEvent(event('pointerdown',{button:0,pointerId:2,clientX:800,clientY:200}));win.dispatchEvent(event('pointermove',{pointerId:2,clientX:824,clientY:224}));win.dispatchEvent(event('pointerup',{pointerId:2}));
check(()=>{assert.equal(state.timerWidth,312);assert.equal(commits,beforeCommit+1);assert.equal(handle.captures.size,0);});
win.dispatchEvent(event('mouseup'));check(()=>assert.equal(commits,beforeCommit+1,'duplicate completion cannot double commit'));
handle.dispatchEvent(event('pointerdown',{button:0,pointerId:3,clientX:800,clientY:200}));win.dispatchEvent(event('pointermove',{pointerId:3,clientX:848,clientY:224}));win.dispatchEvent(event('pointercancel',{pointerId:3}));
check(()=>assert.equal(state.timerWidth,312,'cancel restores gesture opening state'));
const lock=els.get('canvas-lock')!;lock.checked=true;lock.dispatchEvent(event('change'));const lockedWidth=state.timerWidth;wider.dispatchEvent(event('click'));
check(()=>{assert.equal(state.timerWidth,lockedWidth);assert.equal(handle.disabled,true);});
lock.checked=false;lock.dispatchEvent(event('change'));handle.dispatchEvent(event('keydown',{key:'ArrowDown',shiftKey:false}));
check(()=>assert.equal(state.timerHeight,336,'resize handle has keyboard alternative'));
state.showNotebook=true;els.get('canvas-widget')!.value='notebook';els.get('canvas-widget')!.dispatchEvent(event('change'));
check(()=>assert.equal(els.get('canvas-size')!.textContent,'Notebook: 336 × 312 px'));
els.get('notebook-resize')!.dispatchEvent(event('keydown',{key:'ArrowRight',shiftKey:false}));check(()=>assert.equal(state.notebookWidth,360));
els.get('canvas-undo')!.dispatchEvent(event('click'));check(()=>assert.equal(state.notebookWidth,336));
lock.checked=true;lock.dispatchEvent(event('change'));check(()=>assert.equal(els.get('notebook-resize')!.disabled,true));
lock.checked=false;lock.dispatchEvent(event('change'));
doc.dispatchEvent(event('keydown',{key:'Escape'}));check(()=>assert.equal(cancels,1));
editor.end();check(()=>assert.equal(doc.body.attributes.has('data-widget-editing'),false));
const retire=event('pagehide',{persisted:false});win.dispatchEvent(retire);check(()=>assert.equal(disconnected,true));
console.log(`PASS: ${cases} production widget-controller event and interruption checks`);
