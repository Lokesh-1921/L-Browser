// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {parseAppearance} from './appearance_schema.js';
import type {Appearance} from './appearance_schema.js';

export interface SavedLook {id:string; name:string; appearance:Appearance;}
export interface LookLibrary {version:1; revision:number; items:SavedLook[]; previous:SavedLook[][];}
export const maxSavedLooks=16;
const maxLibraryBytes=262144;
export function emptyLookLibrary():LookLibrary {return {version:1,revision:0,items:[],previous:[]};}
function object(value:unknown,keys:string[]):Record<string,unknown> {
  if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).length!==keys.length||
      !keys.every(k=>Object.prototype.hasOwnProperty.call(value,k))) {throw Error('Unsupported saved-look data. Stored data was retained.');}
  return value as Record<string,unknown>;
}
export function lookName(value:string):string {
  const name=value.normalize('NFC').trim();
  if(!name||Array.from(name).length>48||/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/.test(name)) {
    throw Error('Use a visible name of 1–48 characters.');
  }
  return name;
}
export function validateLooks(value:unknown):SavedLook[] {
  if(!Array.isArray(value)||value.length>maxSavedLooks) {throw Error('Save at most 16 looks.');}
  const ids=new Set<string>(),names=new Set<string>();
  return value.map(raw=>{
    const item=object(raw,['id','name','appearance']);
    if(typeof item['id']!=='string'||!/^[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}$/.test(item['id'])||
        typeof item['name']!=='string') {throw Error('Invalid saved-look identity. Stored data was retained.');}
    const name=lookName(item['name']),key=name.toLowerCase();
    if(name!==item['name']||ids.has(item['id'])||names.has(key)) {throw Error('Saved looks need distinct names and identities.');}
    ids.add(item['id']);names.add(key);
    // Same strict versioned allowlist as file imports and the native adapter.
    // No wallpaper bytes/paths, destinations, notebook/timer contents or URLs.
    const appearance=parseAppearance(JSON.stringify(item['appearance']));
    return {id:item['id'],name,appearance};
  });
}
export function validateLookLibrary(value:unknown):LookLibrary {
  if(value===undefined) {return emptyLookLibrary();}
  if(new TextEncoder().encode(JSON.stringify(value)).byteLength>maxLibraryBytes) {throw Error('Saved-look storage exceeds its safe size. Stored data was retained.');}
  const data=object(value,['version','revision','items','previous']);
  if(data['version']!==1||!Number.isSafeInteger(data['revision'])||(data['revision'] as number)<0||
      !Array.isArray(data['previous'])||data['previous'].length>4) {throw Error('Unsupported saved-look version. Stored data was retained.');}
  return {version:1,revision:data['revision'] as number,items:validateLooks(data['items']),previous:data['previous'].map(validateLooks)};
}
export class LookLibraryConflict extends Error {
  readonly latest:LookLibrary;
  constructor(latest:LookLibrary) {super('Saved looks changed in another tab. Reopen Customize to review the saved library; your appearance preview is unchanged.');this.latest=latest;}
}
export function nextLookLibrary(stored:unknown,expected:number,items:SavedLook[]):LookLibrary {
  const current=validateLookLibrary(stored);
  if(current.revision!==expected) {throw new LookLibraryConflict(current);}
  if(current.revision===Number.MAX_SAFE_INTEGER) {throw Error('Saved-look revision limit reached. Stored data was retained.');}
  return validateLookLibrary({version:1,revision:current.revision+1,items,
    previous:[current.items,...current.previous].slice(0,4)});
}
export function rollbackLookLibrary(stored:unknown,expected:number,opening:LookLibrary):LookLibrary {
  const current=validateLookLibrary(stored),prior=validateLookLibrary(opening);
  if(current.revision!==expected) {throw new LookLibraryConflict(current);}
  if(current.revision===Number.MAX_SAFE_INTEGER) {throw Error('Saved-look revision limit reached.');}
  return validateLookLibrary({...prior,revision:current.revision+1});
}
