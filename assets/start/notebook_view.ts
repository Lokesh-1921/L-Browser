// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {emptyContent,emptyRecord,NotebookConflict,validateContent} from './notebook_model.js';
import type {NotebookContent,NotebookRecord} from './notebook_model.js';
import {readNotebook,saveNotebook} from './notebook_store.js';
import {NotebookRefresh} from './notebook_refresh.js';
export class NotebookView {
  private record:NotebookRecord=emptyRecord();private draft:NotebookContent=emptyContent();
  private held:NotebookContent|null=null;private conflict:NotebookRecord|null=null;
  private busy=false;private ready=false;private channel:BroadcastChannel|null=null;
  private widgetEnabled=false;private disposed=false;
  private refresh=new NotebookRefresh();private refreshPending=false;
  private root:HTMLDialogElement;private changed:()=>void;
  private el<T extends HTMLElement>(id:string):T{return document.getElementById(id) as T;}
  constructor(root:HTMLDialogElement,changed:()=>void){
    this.root=root;this.changed=changed;
    this.el('notebook-note').addEventListener('input',()=>{this.draft.note=this.el<HTMLTextAreaElement>('notebook-note').value;this.controls();});
    this.el('notebook-source').addEventListener('input',()=>{this.draft.source=this.el<HTMLInputElement>('notebook-source').value;this.controls();});
    this.el('notebook-save').addEventListener('click',()=>void this.save(false));
    this.el('notebook-overwrite').addEventListener('click',()=>void this.save(true));
    this.el('notebook-latest').addEventListener('click',()=>{
      if(!this.conflict){return;}this.held=structuredClone(this.draft);this.record=this.conflict;this.draft=structuredClone(this.record.current.content);this.conflict=null;this.render();this.note('Loaded the newer saved version. Recover this tab’s draft if needed.');
    });
    this.el('notebook-held').addEventListener('click',()=>{if(this.held){this.draft=this.held;this.held=null;this.render();this.note('Recovered this tab’s draft. Save to keep it.');}});
    this.el('notebook-add').addEventListener('submit',e=>{e.preventDefault();
      const input=this.el<HTMLInputElement>('notebook-task'),text=input.value.trim();
      if(!text||this.draft.tasks.length>=32){this.note('Enter a task; at most 32 tasks can be saved.');return;}
      this.draft.tasks.push({id:crypto.randomUUID(),text,done:false});input.value='';this.renderTasks();this.controls();input.focus();
    });
    this.el('notebook-restore').addEventListener('click',()=>{
      const i=Number(this.el<HTMLSelectElement>('notebook-versions').value),item=this.record.history[i];
      if(item){this.held=structuredClone(this.draft);this.draft=structuredClone(item.content);this.render();this.note('Previous version loaded as a draft. Save to restore it; your opening draft can be recovered.');}
    });
    this.el('notebook-clear').addEventListener('click',()=>{this.held=structuredClone(this.draft);this.draft=emptyContent();this.render();this.note('Cleared this draft. Save to keep it; saved versions remain available.');});
    this.el('notebook-close').addEventListener('click',()=>this.close(false));
    this.el('notebook-discard').addEventListener('click',()=>this.close(true));
    root.addEventListener('cancel',e=>{e.preventDefault();this.close(false);});
    root.addEventListener('close',()=>{this.lifecycle();this.changed();});
    window.addEventListener('beforeunload',e=>{if(this.root.open&&this.dirty()){e.preventDefault();e.returnValue='';}});
    document.addEventListener('visibilitychange',()=>this.lifecycle());
    window.addEventListener('pageshow',()=>this.lifecycle());
    window.addEventListener('pagehide',e=>{this.refresh.invalidate();if(!e.persisted){this.disposed=true;}this.channel?.close();this.channel=null;});
  }
  setWidgetEnabled(value:boolean){if(this.widgetEnabled===value){return;}this.widgetEnabled=value;this.lifecycle();}
  private lifecycle(){
    if(this.disposed||document.visibilityState!=='visible'||(!this.root.open&&!this.widgetEnabled)){
      this.refresh.invalidate();this.channel?.close();this.channel=null;return;
    }
    if(!this.channel){this.channel=new BroadcastChannel('l-browser-notebook-v1');this.channel.addEventListener('message',()=>void this.external());void this.external();}
  }
  private renderWidget(){
    this.el('notebook-preview').textContent=this.record.current.content.note.slice(0,220)||'Make room for an idea.';
    const tasks=this.record.current.content.tasks,list=this.el('notebook-task-preview');list.replaceChildren();
    for(const task of tasks.slice(0,3)){const item=document.createElement('li');item.textContent=(task.done?'✓ ':'○ ')+task.text;list.append(item);}
    this.el('notebook-summary').textContent=tasks.length?`${tasks.filter(t=>t.done).length} of ${tasks.length} tasks complete`:'Notes and tasks · saved on this Mac';
  }
  private dirty(){return JSON.stringify(this.draft)!==JSON.stringify(this.record.current.content);}
  private note(text:string){this.el('notebook-status').textContent=text;}
  async open(){
    if(this.root.open){this.el('notebook-note').focus();return;}
    this.refresh.invalidate();this.root.showModal();this.ready=false;this.busy=true;this.conflict=null;this.held=null;this.controls();this.changed();
    try{this.record=await readNotebook();this.draft=structuredClone(this.record.current.content);this.ready=true;this.render();this.note('Local to this profile. Source links are saved only when you choose Save.');}
    catch(e){this.note(e instanceof Error?e.message:'Could not load notebook.');}
    finally{this.busy=false;this.controls();if(this.ready&&this.root.open&&document.hasFocus()){this.el('notebook-note').focus();}}
    this.lifecycle();this.flushRefresh();
  }
  private flushRefresh(){if(this.refreshPending){this.refreshPending=false;void this.external();}}
  private async external(){
    if(this.disposed||document.visibilityState!=='visible'||(!this.root.open&&!this.widgetEnabled)){return;}
    if(this.busy){this.refreshPending=true;return;}
    await this.refresh.run(readNotebook,record=>{if(record.current.revision===this.record.current.revision){this.renderWidget();return;}
      if(this.root.open&&this.dirty()){this.conflict=record;this.controls();this.note('Another tab saved. Your draft is unchanged; review the saved text below.');}
      else{this.record=record;this.draft=structuredClone(record.current.content);if(this.root.open){this.render();this.note('Updated from another tab.');}else{this.renderWidget();}}
    },e=>{this.note(e instanceof Error?e.message:'Could not refresh notebook.');this.el('notebook-summary').textContent='Notebook unavailable. Open it to inspect the problem.';});
  }
  private async save(replace:boolean){
    if(this.busy||!this.ready||(!replace&&this.conflict)){return;}
    this.refresh.invalidate();this.busy=true;this.controls();
    try{const content=validateContent(this.draft);const base=replace?this.conflict!.current.revision:this.record.current.revision;
      this.record=await saveNotebook(base,content);this.draft=structuredClone(this.record.current.content);this.conflict=null;this.held=null;
      this.channel?.postMessage(this.record.current.revision);this.render();this.note('Saved on this Mac. Earlier saved versions remain below.');
    }catch(e){if(e instanceof NotebookConflict){this.conflict=e.record;}this.note(e instanceof Error?e.message:'Could not save notebook.');}
    finally{this.busy=false;this.controls();this.flushRefresh();}
  }
  private close(discard:boolean){
    if(this.busy){return;}
    if(!discard&&this.dirty()){this.note('Unsaved changes. Save them, keep editing, or choose Close without saving.');this.el('notebook-discard').hidden=false;return;}
    this.root.close();this.el(this.el('open-notebook').hidden?'customize':'open-notebook').focus();
  }
  private render(){
    this.el<HTMLTextAreaElement>('notebook-note').value=this.draft.note;
    this.el<HTMLInputElement>('notebook-source').value=this.draft.source;this.renderSource();this.renderTasks();
    const select=this.el<HTMLSelectElement>('notebook-versions');select.replaceChildren();
    this.record.history.forEach((item,i)=>{const o=document.createElement('option');o.value=String(i);o.textContent=`Version ${item.revision} · ${new Date(item.savedAt).toLocaleString()}`;select.append(o);});
    this.controls();this.renderWidget();
  }
  private renderSource(){
    const link=this.el<HTMLAnchorElement>('notebook-open-source');
    const source=this.record.current.content.source;
    link.hidden=!source;link.removeAttribute('href');
    if(source){link.href=source;link.textContent=`Open saved source · ${new URL(source).origin}`;}
  }
  private renderTasks(){
    const list=this.el('notebook-tasks');list.replaceChildren();
    this.draft.tasks.forEach((task,index)=>{
      const row=document.createElement('li'),done=document.createElement('input'),text=document.createElement('input');
      done.type='checkbox';done.checked=task.done;done.setAttribute('aria-label',`Complete task ${index+1}`);
      done.addEventListener('change',()=>{task.done=done.checked;this.controls();});
      text.type='text';text.value=task.text;text.maxLength=256;text.setAttribute('aria-label',`Task ${index+1}`);
      text.addEventListener('input',()=>{task.text=text.value;this.controls();});row.append(done,text);
      for(const [label,delta] of [['Move up',-1],['Move down',1],['Remove',0]] as const){
        const button=document.createElement('button');button.type='button';button.textContent=delta<0?'↑':delta>0?'↓':'×';button.setAttribute('aria-label',`${label} task ${index+1}`);
        button.disabled=delta!==0&&(index+delta<0||index+delta>=this.draft.tasks.length);
        button.addEventListener('click',()=>{if(delta===0){this.held=structuredClone(this.draft);this.draft.tasks.splice(index,1);}else{const other=this.draft.tasks[index+delta]!;this.draft.tasks[index+delta]=task;this.draft.tasks[index]=other;}this.renderTasks();this.controls();this.el<HTMLButtonElement>('notebook-save').focus();});row.append(button);
      }
      list.append(row);
    });
    this.el('notebook-empty').hidden=this.draft.tasks.length!==0;
  }
  private controls(){
    const disabled=this.busy||!this.ready;
    this.el<HTMLTextAreaElement>('notebook-note').disabled=disabled;
    this.el<HTMLInputElement>('notebook-source').disabled=disabled;
    this.el<HTMLFieldSetElement>('notebook-fields').disabled=disabled;
    this.el<HTMLButtonElement>('notebook-save').disabled=disabled||!this.dirty()||!!this.conflict;
    this.el<HTMLButtonElement>('notebook-clear').disabled=disabled;
    this.el<HTMLButtonElement>('notebook-close').disabled=this.busy;
    this.el<HTMLButtonElement>('notebook-restore').disabled=disabled||!this.record.history.length;
    this.el<HTMLSelectElement>('notebook-versions').disabled=disabled||!this.record.history.length;
    this.el('notebook-held').hidden=!this.held;this.el('notebook-discard').hidden=!this.dirty();
    this.el('notebook-conflict').hidden=!this.conflict;
    this.el<HTMLButtonElement>('notebook-overwrite').disabled=disabled;
    this.el<HTMLButtonElement>('notebook-latest').disabled=disabled;
    this.el<HTMLButtonElement>('notebook-held').disabled=disabled;
    const other=this.conflict?.current.content;
    this.el('notebook-saved-preview').textContent=other?other.note+(other.source?'\nSource: '+other.source:'')+'\n\n'+other.tasks.map(t=>(t.done?'☑ ':'☐ ')+t.text).join('\n'):'';
    this.el('notebook-count').textContent=`${this.draft.note.length.toLocaleString()} / 8,192 characters · ${this.draft.tasks.length} / 32 tasks${this.dirty()?' · Unsaved':''}`;
  }
}
