// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {changeWidget,layoutDefaults,layoutWidgets,LayoutHistory,pickLayout,widgetIds,widgetElement,widgetName} from './widget_layout.js';
import type {WidgetId,WidgetLayout} from './widget_layout.js';
interface State extends WidgetLayout {showClock:boolean;showTimer:boolean;showNotebook:boolean;}
interface Adapter {state:()=>State;draft:(v:WidgetLayout)=>void;commit:(v:WidgetLayout)=>void;begin:()=>void;cancel:()=>void;}
export class WidgetEditor {
  private canvas:HTMLElement;private panel:HTMLElement;private adapter:Adapter;
  private editing=false;private selected:WidgetId='timer';private history=new LayoutHistory();
  private gesture:{id:WidgetId;kind:'move'|'resize';x:number;y:number;base:WidgetLayout;pointer:number;handle:HTMLElement}|null=null;
  private abort=new AbortController();private observer:ResizeObserver;
  constructor(canvas:HTMLElement,panel:HTMLElement,adapter:Adapter) {
    this.canvas=canvas;this.panel=panel;this.adapter=adapter;const signal=this.abort.signal;
    for(const id of widgetIds) {
      for(const kind of ['move','resize'] as const) {
        const handle=this.el(`${id}-${kind==='move'?'handle':'resize'}`);
        handle.addEventListener('click',()=>{if(!this.editing){this.selected=id;this.adapter.begin();}else{this.selected=id;this.render();}},{signal});
        handle.addEventListener('pointerdown',e=>{
          if(!this.editing||this.adapter.state().widgetLayoutLocked||e.button!==0){return;}
          e.preventDefault();this.selected=id;handle.focus();handle.setPointerCapture(e.pointerId);
          this.gesture={id,kind,x:e.clientX,y:e.clientY,base:pickLayout(this.adapter.state()),pointer:e.pointerId,handle};this.render();
        },{signal});
        handle.addEventListener('lostpointercapture',()=>this.endGesture(false),{signal});
        handle.addEventListener('keydown',e=>{
          if(!this.editing||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){return;}
          e.preventDefault();this.selected=id;this.adjust(kind,e.key,e.shiftKey?3:1);
        },{signal});
      }
    }
    window.addEventListener('pointermove',e=>this.moveGesture(e),{signal,capture:true});
    window.addEventListener('pointerup',()=>this.endGesture(true),{signal,capture:true});
    window.addEventListener('mouseup',()=>this.endGesture(true),{signal,capture:true});
    window.addEventListener('pointercancel',()=>this.endGesture(false),{signal,capture:true});
    // Cancelling an unfinished drag on focus loss is distinct from page visibility.
    // The media/scene lifecycle never treats native address-bar focus as hiding.
    window.addEventListener('blur',()=>this.endGesture(false),{signal});
    this.el<HTMLSelectElement>('canvas-widget').addEventListener('change',()=>{this.selected=this.el<HTMLSelectElement>('canvas-widget').value as WidgetId;this.render();},{signal});
    this.el<HTMLInputElement>('canvas-lock').addEventListener('change',()=>this.apply({...pickLayout(this.adapter.state()),widgetLayoutLocked:this.el<HTMLInputElement>('canvas-lock').checked}),{signal});
    this.el('canvas-undo').addEventListener('click',()=>this.restore(false),{signal});
    this.el('canvas-redo').addEventListener('click',()=>this.restore(true),{signal});
    this.el('canvas-reset').addEventListener('click',()=>this.apply({...layoutDefaults}),{signal});
    for(const button of panel.querySelectorAll<HTMLButtonElement>('[data-adjust]')) {
      button.addEventListener('click',()=>{
        const [kind,key]=button.dataset['adjust']!.split(':');this.adjust(kind as 'move'|'resize',key!,1);
      },{signal});
    }
    document.addEventListener('keydown',e=>{
      if(!this.editing){return;}
      if(e.key==='Escape') {e.preventDefault();if(this.gesture){this.endGesture(false);}else{this.adapter.cancel();}return;}
      if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'&&!(e.target instanceof HTMLInputElement)) {
        e.preventDefault();this.restore(e.shiftKey);
      }
    },{signal});
    this.observer=new ResizeObserver(()=>this.render());this.observer.observe(canvas);
    window.addEventListener('pagehide',e=>{if(!e.persisted){this.abort.abort();this.observer.disconnect();}},{signal});
  }
  private el<T extends HTMLElement>(id:string):T {return document.getElementById(id) as T;}
  private visible():WidgetId[] {const s=this.adapter.state();return [...(s?.showClock?['clock' as const]:[]),...(s?.showTimer?['timer' as const]:[]),...(s?.showNotebook?['notebook' as const]:[])];}
  private baseHeight(){return 360;}
  begin(){this.editing=true;this.history.begin(this.adapter.state());this.render();this.el('canvas-widget').focus();}
  end(){this.endGesture(false);this.editing=false;this.render();}
  private apply(v:WidgetLayout,record=true){
    if(record){this.history.push(v);}this.adapter.draft(v);this.adapter.commit(v);this.render();
  }
  private restore(redo:boolean){if(this.gesture){return;}if(redo?!this.history.canRedo:!this.history.canUndo){return;}
    this.apply(redo?this.history.redo():this.history.undo(),false);this.note('Layout '+(redo?'redone.':'undone.'));}
  private adjust(kind:'move'|'resize',key:string,multiple:number){
    if(this.gesture||this.adapter.state().widgetLayoutLocked){return;}
    const dx=key==='ArrowLeft'?-24*multiple:key==='ArrowRight'?24*multiple:0;
    const dy=key==='ArrowUp'?-24*multiple:key==='ArrowDown'?24*multiple:0;
    this.apply(changeWidget(this.adapter.state(),this.selected,kind,dx,dy,this.canvas.clientWidth,this.baseHeight(),this.visible()));
    this.note(`${widgetName(this.selected)} ${kind==='move'?'position':'size'} updated.`);
  }
  private moveGesture(e:PointerEvent){
    const g=this.gesture;if(!g||g.pointer!==e.pointerId){return;}
    this.adapter.draft(changeWidget(g.base,g.id,g.kind,e.clientX-g.x,e.clientY-g.y,
        this.canvas.clientWidth,this.baseHeight(),this.visible()));this.render();
  }
  private endGesture(commit:boolean){
    const g=this.gesture;if(!g){return;}this.gesture=null;
    if(g.handle.hasPointerCapture(g.pointer)){g.handle.releasePointerCapture(g.pointer);}
    if(commit){this.apply(pickLayout(this.adapter.state()));this.note('Widget layout updated.');}
    else {this.adapter.draft(g.base);this.render();this.note('Drag cancelled.');}
  }
  private note(text:string){this.el('canvas-status').textContent=text;}
  render(){
    const s=this.adapter.state();if(!s){return;}
    const visible=this.visible();if(!visible.includes(this.selected)){this.selected=visible[0]||'timer';}
    const minimums:Partial<Record<WidgetId,number>>={};
    for(const id of visible){const el=this.el(widgetElement(id));
      el.style.width=Math.min(this.canvas.clientWidth,s[`${id}Width`])+'px';
      el.style.minHeight=s[`${id}Height`]+'px';minimums[id]=el.offsetHeight;
    }
    const result=layoutWidgets(s,this.canvas.clientWidth,this.baseHeight(),visible,'clock',minimums);
    const height=Math.ceil(result.height)+'px';if(this.canvas.style.height!==height){this.canvas.style.height=height;}
    for(const id of visible){const el=this.el(widgetElement(id)),r=result.rects[id]!;
      el.style.left=r.x+'px';el.style.top=r.y+'px';
      el.toggleAttribute('data-selected',this.editing&&this.selected===id);
    }
    for(const id of widgetIds){const locked=s.widgetLayoutLocked;
      this.el<HTMLButtonElement>(`${id}-resize`).hidden=!this.editing;
      this.el<HTMLButtonElement>(`${id}-resize`).disabled=locked;
      this.el<HTMLButtonElement>(`${id}-handle`).disabled=this.editing&&locked;
    }
    this.canvas.toggleAttribute('data-editing',this.editing);
    document.body.toggleAttribute('data-widget-editing',this.editing);
    const select=this.el<HTMLSelectElement>('canvas-widget');
    for(const option of select.options){option.disabled=!visible.includes(option.value as WidgetId);}
    select.value=this.selected;select.disabled=visible.length===0;
    this.el<HTMLInputElement>('canvas-lock').checked=s.widgetLayoutLocked;
    this.el<HTMLButtonElement>('canvas-undo').disabled=!this.history.canUndo||!!this.gesture;
    this.el<HTMLButtonElement>('canvas-redo').disabled=!this.history.canRedo||!!this.gesture;
    for(const b of this.panel.querySelectorAll<HTMLButtonElement>('[data-adjust]')) {b.disabled=s.widgetLayoutLocked||visible.length===0||!!this.gesture;}
    this.el('canvas-size').textContent=visible.length?`${widgetName(this.selected)}: ${s[`${this.selected}Width`]} × ${s[`${this.selected}Height`]} px`:'Enable a widget in Customize → Widgets.';
  }
}
