// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {emptyLookLibrary,lookName,maxSavedLooks,validateLooks} from './preset_library.js';
import type {LookLibrary,SavedLook} from './preset_library.js';
import {readLookLibrary,restoreLookLibrary,saveLookLibrary} from './preset_store.js';
import type {Appearance} from './appearance_schema.js';

export class PresetView {
  private opening:LookLibrary=emptyLookLibrary();private draft:SavedLook[]=[];
  private undo:SavedLook[][]=[];private ready=false;private busy=false;private blocked=false;
  private current:()=>Appearance;private preview:(value:Appearance)=>Promise<boolean>;
  private el<T extends HTMLElement>(id:string):T {return document.getElementById(id) as T;}
  constructor(current:()=>Appearance,preview:(value:Appearance)=>Promise<boolean>) {
    this.current=current;this.preview=preview;
    this.el('look-choice').addEventListener('change',()=>{const item=this.selected();this.el<HTMLInputElement>('look-name').value=item?.name||'';this.controls();});
    this.el('look-new').addEventListener('click',()=>this.edit(()=>this.create(this.current(),this.el<HTMLInputElement>('look-name').value)));
    this.el('look-duplicate').addEventListener('click',()=>this.edit(()=>{
      const item=this.selected();if(!item){return;}
      const base=Array.from(item.name).slice(0,35).join('');let name=base+' copy',number=2;
      while(this.draft.some(p=>p.name.toLowerCase()===name.toLowerCase())) {name=base+' copy '+number++;}
      this.create(item.appearance,name);
    }));
    this.el('look-preview').addEventListener('click',()=>void this.previewSelected());
    this.el('look-update').addEventListener('click',()=>this.edit(()=>{
      const selected=this.selected();if(selected){this.change(this.draft.map(p=>p.id===selected.id?{...p,appearance:this.current()}:p),selected.id);}
    }));
    this.el('look-rename').addEventListener('click',()=>this.edit(()=>{
      const selected=this.selected();if(selected){const name=lookName(this.el<HTMLInputElement>('look-name').value);this.change(this.draft.map(p=>p.id===selected.id?{...p,name}:p),selected.id);}
    }));
    this.el('look-delete').addEventListener('click',()=>this.edit(()=>{
      const selected=this.selected();if(selected){this.change(this.draft.filter(p=>p.id!==selected.id),'');}
    }));
    this.el('look-undo').addEventListener('click',()=>{
      if(this.busy||!this.ready){return;}const previous=this.undo.pop();if(previous){this.draft=previous;this.render('');this.note('Library edit undone. Apply to store it, or Cancel to discard.');}
    });
    this.el('look-restore').addEventListener('click',()=>this.edit(()=>{
      const previous=this.opening.previous[Number(this.el<HTMLSelectElement>('look-previous').value)];if(previous){this.change(previous,'');}
    }));
    this.controls();
  }
  private note(text:string){this.el('look-status').textContent=text;}
  private selected(){return this.draft.find(p=>p.id===this.el<HTMLSelectElement>('look-choice').value);}
  private edit(fn:()=>void){
    if(!this.ready||this.busy||this.blocked){return;}
    try{fn();this.note('Saved-look edits are staged. Apply to store them, or Cancel to discard.');}
    catch(e){this.note(e instanceof Error?e.message:'This saved look could not be changed.');}
  }
  private create(appearance:Appearance,rawName:string){
    if(this.draft.length===maxSavedLooks){throw Error('Save at most 16 looks. Delete one in this draft first.');}
    const item={id:crypto.randomUUID(),name:lookName(rawName),appearance};this.change([...this.draft,item],item.id);
  }
  private change(items:SavedLook[],selection:string){
    const valid=validateLooks(items);this.undo.push(structuredClone(this.draft));this.undo=this.undo.slice(-16);
    this.draft=valid;this.render(selection);
  }
  private render(selection:string){
    const choices=this.el<HTMLSelectElement>('look-choice');choices.replaceChildren(new Option('Choose a saved look',''));
    for(const item of this.draft){choices.add(new Option(item.name,item.id));}choices.value=selection;
    const previous=this.el<HTMLSelectElement>('look-previous');previous.replaceChildren();
    this.opening.previous.forEach((items,index)=>previous.add(new Option(`Previous library ${index+1} (${items.length} ${items.length===1?'look':'looks'})`,String(index))));
    this.el<HTMLInputElement>('look-name').value=this.selected()?.name||'';this.controls();
  }
  private controls(){
    const unavailable=!this.ready||this.busy||this.blocked,selected=!!this.selected();
    this.el<HTMLSelectElement>('look-choice').disabled=unavailable;
    this.el<HTMLInputElement>('look-name').disabled=unavailable;
    this.el<HTMLSelectElement>('look-previous').disabled=unavailable||!this.opening.previous.length;
    this.el<HTMLButtonElement>('look-new').disabled=unavailable||this.draft.length>=maxSavedLooks;
    this.el<HTMLButtonElement>('look-duplicate').disabled=unavailable||!selected||this.draft.length>=maxSavedLooks;
    for(const id of ['look-preview','look-update','look-rename','look-delete']){this.el<HTMLButtonElement>(id).disabled=unavailable||!selected;}
    this.el<HTMLButtonElement>('look-undo').disabled=unavailable||!this.undo.length;
    this.el<HTMLButtonElement>('look-restore').disabled=unavailable||!this.opening.previous.length;
  }
  async begin(){
    this.ready=false;this.blocked=false;this.undo=[];this.controls();
    try{this.opening=await readLookLibrary();this.draft=structuredClone(this.opening.items);this.ready=true;this.render('');this.note('Local appearance and layout only. Library edits are kept on Apply; Cancel discards them.');}
    catch(e){this.note(e instanceof Error?e.message:'Saved looks are unavailable. Stored data was retained.');}
    this.controls();
  }
  private async previewSelected(){
    const selected=this.selected();if(!selected||!this.ready||this.busy||this.blocked){return;}
    this.busy=true;this.controls();
    try{if(await this.preview(structuredClone(selected.appearance))){this.note('Saved look is previewed. Apply to keep it; Cancel restores your opening appearance. Wallpaper files and private widget contents are unchanged.');}}
    catch(e){this.note(e instanceof Error?e.message:'This look could not be previewed.');}
    finally{this.busy=false;this.controls();}
  }
  async commit():Promise<number|null>{
    if(this.blocked){throw Error('Saved-look recovery needs review. Cancel and reopen Customize.');}
    if(!this.ready||JSON.stringify(this.draft)===JSON.stringify(this.opening.items)){return null;}
    this.busy=true;this.controls();
    try{return (await saveLookLibrary(this.opening.revision,validateLooks(this.draft))).revision;}
    finally{this.busy=false;this.controls();}
  }
  async rollback(revision:number|null):Promise<void>{
    if(revision===null){return;}
    try{this.opening=await restoreLookLibrary(revision,this.opening);}
    catch{this.blocked=true;this.controls();throw Error('The appearance could not finish and saved looks changed concurrently. Keep this tab open or Cancel, then review the previous-library recovery controls.');}
  }
  end(){this.ready=false;this.blocked=false;this.draft=[];this.undo=[];this.controls();}
}
