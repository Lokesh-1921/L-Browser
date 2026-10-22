// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {nextRecord,validateRecord} from './notebook_model.js';
import type {NotebookContent,NotebookRecord} from './notebook_model.js';
async function database():Promise<IDBDatabase> {
  return new Promise((resolve,reject)=>{
    const r=indexedDB.open('l-browser-private-notebook',1);
    r.onupgradeneeded=()=>r.result.createObjectStore('state');
    r.onsuccess=()=>{r.result.onversionchange=()=>r.result.close();resolve(r.result);};
    r.onerror=()=>reject(Error('Local notebook storage is unavailable. No changes were saved.'));
    r.onblocked=()=>reject(Error('Close older notebook tabs and try again.'));
  });
}
export async function readNotebook():Promise<NotebookRecord> {
  const db=await database();
  try{return await new Promise((resolve,reject)=>{
    const tx=db.transaction('state','readonly'),r=tx.objectStore('state').get('current');
    tx.oncomplete=()=>{try{resolve(validateRecord(r.result));}catch(e){reject(e);}};
    tx.onabort=()=>reject(Error('Could not read the notebook. Stored data was retained.'));
  });}finally{db.close();}
}
export async function saveNotebook(expected:number,content:NotebookContent):Promise<NotebookRecord> {
  const db=await database();
  try{return await new Promise((resolve,reject)=>{
    // Compare and write in the same serialized transaction, including history.
    const tx=db.transaction('state','readwrite',{durability:'strict'}),store=tx.objectStore('state');
    const r=store.get('current');let result:NotebookRecord;let failure:unknown;
    r.onsuccess=()=>{try{result=nextRecord(r.result,expected,content);store.put(result,'current');}catch(e){failure=e;tx.abort();}};
    tx.oncomplete=()=>resolve(result);
    tx.onabort=()=>reject(failure||Error('Notebook could not be saved. Check free storage; the previous version was retained.'));
  });}finally{db.close();}
}
