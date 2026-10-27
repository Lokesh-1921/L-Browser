// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Private user data. Never include this model in appearance import/export.
export interface Task {id:string;text:string;done:boolean;}
export interface NotebookContent {note:string;tasks:Task[];source:string;}
export interface NotebookSnapshot {revision:number;savedAt:number;content:NotebookContent;}
export interface NotebookRecord {version:2;current:NotebookSnapshot;history:NotebookSnapshot[];}
const exact=(v:Record<string,unknown>,keys:string[])=>Object.keys(v).sort().join()===keys.sort().join();
function object(value:unknown):Record<string,unknown> {
  if(!value||typeof value!=='object'||Array.isArray(value)){throw Error('Invalid notebook data. Stored data was retained.');}
  return value as Record<string,unknown>;
}
export function validateSource(value:unknown):string {
  if(typeof value!=='string'||value.length>2048||/[\u0000-\u0020\u007f]/.test(value)){
    throw Error('Use an HTTP or HTTPS source link up to 2,048 characters, without spaces or credentials.');
  }
  if(!value){return '';}
  let url:URL;try{url=new URL(value);}catch{throw Error('Enter a complete HTTP or HTTPS source link.');}
  if(!/^https?:\/\//i.test(value)||value.includes('\\')||!['http:','https:'].includes(url.protocol)||!url.hostname||url.username||url.password){
    throw Error('Source links must use HTTP or HTTPS without credentials.');
  }
  return value; // Keep the explicit URL, including query and fragment; never clean silently.
}
export function validateContent(value:unknown):NotebookContent {
  const v=object(value);
  if((!exact(v,['note','tasks'])&&!exact(v,['note','tasks','source']))||typeof v['note']!=='string'||v['note'].length>8192||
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
  return {note:v['note'],tasks,source:validateSource(v['source']===undefined?'':v['source'])};
}
export const emptyContent=():NotebookContent=>({note:'',tasks:[],source:''});
export const emptyRecord=():NotebookRecord=>({version:2,current:{revision:0,savedAt:0,content:emptyContent()},history:[]});
const integer=(n:unknown)=>Number.isSafeInteger(n)&&Number(n)>=0;
function snapshot(value:unknown,version:1|2):NotebookSnapshot {
  const v=object(value);
  if(!exact(v,['revision','savedAt','content'])||!integer(v['revision'])||!integer(v['savedAt'])||Number(v['savedAt'])>8640000000000000){throw Error('Invalid saved notebook version. Stored data was retained.');}
  const content=object(v['content']);
  if(!exact(content,version===1?['note','tasks']:['note','tasks','source'])){throw Error('Invalid notebook content version. Stored data was retained.');}
  return {revision:v['revision'] as number,savedAt:v['savedAt'] as number,content:validateContent(content)};
}
export function validateRecord(value:unknown):NotebookRecord {
  if(value===undefined){return emptyRecord();}
  const v=object(value);
  if(!exact(v,['version','current','history'])||(v['version']!==1&&v['version']!==2)||!Array.isArray(v['history'])||v['history'].length>8){throw Error('Unsupported notebook format. Stored data was retained.');}
  const version=v['version'];
  const current=snapshot(v['current'],version),history=v['history'].map(item=>snapshot(item,version));
  let revision=current.revision;
  for(const item of history){if(item.revision<=0||item.revision>=revision){throw Error('Invalid notebook version order. Stored data was retained.');}revision=item.revision;}
  return {version:2,current,history};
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
  return {version:2,current:{revision:prior.current.revision+1,savedAt:now,content:next},
    history:[...(prior.current.revision?[prior.current]:[]),...prior.history].slice(0,8)};
}
