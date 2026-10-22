// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Private user data. Never include this model in appearance import/export.
export interface Task {id:string;text:string;done:boolean;}
export interface NotebookContent {note:string;tasks:Task[];}
export interface NotebookSnapshot {revision:number;savedAt:number;content:NotebookContent;}
export interface NotebookRecord {version:1;current:NotebookSnapshot;history:NotebookSnapshot[];}
const exact=(v:Record<string,unknown>,keys:string[])=>Object.keys(v).sort().join()===keys.sort().join();
function object(value:unknown):Record<string,unknown> {
  if(!value||typeof value!=='object'||Array.isArray(value)){throw Error('Invalid notebook data. Stored data was retained.');}
  return value as Record<string,unknown>;
}
export function validateContent(value:unknown):NotebookContent {
  const v=object(value);
  if(!exact(v,['note','tasks'])||typeof v['note']!=='string'||v['note'].length>8192||
      new TextEncoder().encode(v['note']).length>32768||!Array.isArray(v['tasks'])||v['tasks'].length>32) {
    throw Error('Use a note up to 8,192 characters and at most 32 tasks.');
  }
  const ids=new Set<string>();const tasks:Task[]=v['tasks'].map(value=>{
    const t=object(value);
    if(!exact(t,['id','text','done'])||typeof t['id']!=='string'||!/^[a-f0-9-]{36}$/.test(t['id'])||ids.has(t['id'])||
        typeof t['text']!=='string'||!t['text'].trim()||t['text'].length>256||typeof t['done']!=='boolean') {
      throw Error('Tasks need unique identifiers and 1–256 characters each.');
    }
    ids.add(t['id']);return {id:t['id'],text:t['text'],done:t['done']};
  });
  return {note:v['note'],tasks};
}
export const emptyContent=():NotebookContent=>({note:'',tasks:[]});
export const emptyRecord=():NotebookRecord=>({version:1,current:{revision:0,savedAt:0,content:emptyContent()},history:[]});
const integer=(n:unknown)=>Number.isSafeInteger(n)&&Number(n)>=0;
function snapshot(value:unknown):NotebookSnapshot {
  const v=object(value);
  if(!exact(v,['revision','savedAt','content'])||!integer(v['revision'])||!integer(v['savedAt'])||Number(v['savedAt'])>8640000000000000){throw Error('Invalid saved notebook version. Stored data was retained.');}
  return {revision:v['revision'] as number,savedAt:v['savedAt'] as number,content:validateContent(v['content'])};
}
export function validateRecord(value:unknown):NotebookRecord {
  if(value===undefined){return emptyRecord();}
  const v=object(value);
  if(!exact(v,['version','current','history'])||v['version']!==1||!Array.isArray(v['history'])||v['history'].length>8){throw Error('Unsupported notebook format. Stored data was retained.');}
  const current=snapshot(v['current']),history=v['history'].map(snapshot);
  let revision=current.revision;
  for(const item of history){if(item.revision<=0||item.revision>=revision){throw Error('Invalid notebook version order. Stored data was retained.');}revision=item.revision;}
  return {version:1,current,history};
}
export class NotebookConflict extends Error {
  record:NotebookRecord;
  constructor(record:NotebookRecord){super('Another tab saved first. Review the saved version before replacing it.');this.record=record;}
}
export function nextRecord(raw:unknown,expectedRevision:number,content:unknown,now=Date.now()):NotebookRecord {
  const prior=validateRecord(raw),next=validateContent(content);
  if(!integer(expectedRevision)||prior.current.revision!==expectedRevision){throw new NotebookConflict(prior);}
  if(!integer(now)||now===0||now>8640000000000000||prior.current.revision===Number.MAX_SAFE_INTEGER){throw Error('Could not create a notebook version.');}
  if(JSON.stringify(prior.current.content)===JSON.stringify(next)){return prior;}
  return {version:1,current:{revision:prior.current.revision+1,savedAt:now,content:next},
    history:[...(prior.current.revision?[prior.current]:[]),...prior.history].slice(0,8)};
}
