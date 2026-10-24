// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {nextLookLibrary,rollbackLookLibrary,validateLookLibrary} from './preset_library.js';
import type {LookLibrary,SavedLook} from './preset_library.js';

async function database():Promise<IDBDatabase> {
  return new Promise((resolve,reject)=>{
    const request=indexedDB.open('l-browser-appearance-library',1);let settled=false;
    request.onupgradeneeded=()=>request.result.createObjectStore('state');
    request.onsuccess=()=>{
      if(settled) {request.result.close();return;}settled=true;
      request.result.onversionchange=()=>request.result.close();resolve(request.result);
    };
    request.onerror=()=>{if(!settled){settled=true;reject(Error('Saved-look storage is unavailable. Stored data was retained.'));}};
    request.onblocked=()=>{if(!settled){settled=true;reject(Error('Close older Customize tabs and try again.'));}};
  });
}
export async function readLookLibrary():Promise<LookLibrary> {
  const db=await database();
  try {return await new Promise((resolve,reject)=>{
    const tx=db.transaction('state','readonly'),request=tx.objectStore('state').get('current');
    tx.oncomplete=()=>{try {resolve(validateLookLibrary(request.result));}catch(e){reject(e);}};
    tx.onabort=()=>reject(Error('Saved looks could not be read. Stored data was retained.'));
  });}finally{db.close();}
}
async function update(change:(stored:unknown)=>LookLibrary):Promise<LookLibrary> {
  const db=await database();
  try {return await new Promise((resolve,reject)=>{
    const tx=db.transaction('state','readwrite',{durability:'strict'}),store=tx.objectStore('state');
    const request=store.get('current');let result:LookLibrary;let failure:unknown;
    request.onsuccess=()=>{try{result=change(request.result);store.put(result,'current');}catch(e){failure=e;tx.abort();}};
    tx.oncomplete=()=>resolve(result);
    tx.onabort=()=>reject(failure||Error('Saved looks could not be saved. Check storage; the previous library was retained.'));
  });}finally{db.close();}
}
export function saveLookLibrary(expected:number,items:SavedLook[]):Promise<LookLibrary> {
  return update(stored=>nextLookLibrary(stored,expected,items));
}
// Compensation for a later native/media Apply failure. Never overwrite a newer
// concurrent library. This is not a cross-store crash-atomic transaction.
export function restoreLookLibrary(expected:number,opening:LookLibrary):Promise<LookLibrary> {
  return update(stored=>rollbackLookLibrary(stored,expected,opening));
}
