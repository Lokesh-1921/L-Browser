// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import assert from 'node:assert/strict';
import {layoutDefaults as d,validLayout,layoutWidgets,changeWidget,LayoutHistory,overlaps} from '../assets/start/widget_layout.ts';
let cases=0;function check(f:()=>void){f();++cases;}
check(()=>assert.equal(validLayout(d),true));
for(const patch of [{timerWidth:Infinity},{clockHeight:NaN},{clockX:-1},{timerY:1001},{timerWidth:500},{timerHeight:287},{clockWidth:'312'},{widgetLayoutLocked:0}]){check(()=>assert.equal(validLayout({...d,...patch} as any),false));}
for(const width of [1,180,264,500,600,800,1180,2400])for(const h of [288,360,456])for(const x of [0,500,1000])for(const y of [0,500,1000]) {
 const v={...d,clockX:x,clockY:y,timerX:1000-x,timerY:1000-y,timerHeight:h};
 const r=layoutWidgets(v,width,360,['clock','timer']);
 check(()=>{const a=r.rects.clock!,b=r.rects.timer!;assert.equal(overlaps(a,b),false);for(const w of [a,b]){assert.ok(w.x>=0&&w.x+w.width<=width+.01);assert.ok(w.y>=0&&w.y+w.height<=r.height+.01);}});
}
check(()=>{const r=layoutWidgets(d,1180,360,['clock']);assert.equal(r.rects.timer,undefined);assert.equal(r.rects.clock!.x,0);});
check(()=>{const r=layoutWidgets(d,220,360,['clock','timer']);assert.equal(r.rects.clock!.width,220);assert.equal(d.clockWidth,312,'responsive fallback preserves saved width');});
check(()=>{const n=changeWidget(d,'timer','resize',10000,10000,1180,360,['clock','timer']);assert.equal(n.timerWidth,480);assert.equal(n.timerHeight,456);assert.ok(validLayout(n));});
check(()=>{const n=changeWidget(d,'timer','resize',-10000,-10000,1180,360,['clock','timer']);assert.equal(n.timerWidth,264);assert.equal(n.timerHeight,288);});
check(()=>assert.deepEqual(changeWidget({...d,widgetLayoutLocked:true},'clock','move',48,48,1180,360,['clock','timer']),{...d,widgetLayoutLocked:true}));
check(()=>assert.deepEqual(changeWidget(d,'clock','move',NaN,24,1180,360,['clock','timer']),d));
const history=new LayoutHistory();history.begin(d);
check(()=>{assert.equal(history.canUndo,false);assert.equal(history.canRedo,false);});
const moved={...d,timerX:750};history.push(moved);
check(()=>{assert.equal(history.canUndo,true);assert.deepEqual(history.undo(),d);assert.equal(history.canRedo,true);assert.deepEqual(history.redo(),moved);});
history.undo();history.push({...d,timerX:500});check(()=>assert.equal(history.canRedo,false,'new edit truncates redo'));
for(let i=0;i<100;i++){history.push({...d,timerX:i});}
let count=0;while(history.canUndo){history.undo();++count;}check(()=>assert.equal(count,50,'editing history bounded at 50 changes'));
history.begin(d);check(()=>assert.equal(history.canUndo,false,'new edit session resets history'));
check(()=>assert.throws(()=>history.push({...d,timerHeight:100000})));
for(const width of [1,180,264,500,800,1180,2400])for(const h of [264,360,456])for(const x of [0,500,1000])for(const y of [0,500,1000]) {
 const v={...d,clockX:x,clockY:y,timerX:1000-x,timerY:1000-y,notebookX:x,notebookY:y,notebookHeight:h};
 const r=layoutWidgets(v,width,360,['clock','timer','notebook']);
 check(()=>{const values=Object.values(r.rects);for(const a of values){assert.ok(a.x>=0&&a.x+a.width<=width+.01);assert.ok(a.y>=0&&a.y+a.height<=r.height+.01);for(const b of values){if(a!==b){assert.equal(overlaps(a,b),false);}}}});
 const edited=changeWidget(v,'notebook','move',48,24,width,r.height,['clock','timer','notebook']);check(()=>assert.ok(validLayout(edited)));
}
console.log(`PASS: ${cases} widget geometry, safety, responsive and editing-history checks`);
