// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import {layoutDefaults,validLayout} from './widget_layout.js';
import type {WidgetLayout} from './widget_layout.js';
export const toolbarActions = ['bookmarks','history','downloads','find','print','copy-url'] as const;
export interface Appearance extends WidgetLayout {
  version: number;
  showNotebook:boolean;
  colorScheme: number;
  accentColor: string;
  sidebarWidth: number;
  showClock: boolean;
  showShortcuts: boolean;
  density: number;
  toolbarActions: string[];
  toolbarLabels: boolean;
  contentRadius: number;
  reduceMotion: boolean;
  sidebarCollapsed: boolean;
  showBookmarksBar: boolean;
  showGreeting: boolean;
  backgroundStyle: number;
  visualStyle: number;
  sceneMode: number;
  sceneQuality: number;
  showTimer: boolean;
  timerX: number;
  timerY: number;
}
export const appearanceDefaults: Appearance = {
  ...layoutDefaults, version:5, showNotebook:false, colorScheme:0, accentColor:'', sidebarWidth:288,
  showClock:false, showShortcuts:true, density:0, toolbarActions:[],
  toolbarLabels:false, contentRadius:8, reduceMotion:false,
  sidebarCollapsed:false, showBookmarksBar:false, showGreeting:true,
  backgroundStyle:0, visualStyle:0, sceneMode:0, sceneQuality:1,
  showTimer:false, timerX:1000, timerY:0,
};
const legacyKeys = ['version','colorScheme','accentColor','sidebarWidth','showClock','showShortcuts'];
const keys = Object.keys(appearanceDefaults);
const flowKeys = ['visualStyle','sceneMode','sceneQuality','showTimer','timerX','timerY'];
const widgetKeys=['clockX','clockY','clockWidth','clockHeight','timerWidth','timerHeight','widgetLayoutLocked'];
const notebookKeys=['showNotebook','notebookX','notebookY','notebookWidth','notebookHeight'];
const v4Keys=keys.filter(key=>!notebookKeys.includes(key));
const v3Keys=v4Keys.filter(key=>!widgetKeys.includes(key));
const v2Keys = v3Keys.filter(key=>!flowKeys.includes(key));
// Flat, bounded data with one allowlisted string array. No URLs or executable content.
export function parseAppearance(text: string, fallback: Appearance = appearanceDefaults): Appearance {
  if (new TextEncoder().encode(text).byteLength > 65536) {
    throw new Error('Choose an appearance file up to 64 KiB.');
  }
  const value: unknown = JSON.parse(text);
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new Error('Expected an appearance object.');
  }
  const data = value as Record<string, unknown>;
  const expected = data['version'] === 1 ? legacyKeys : data['version'] === 2 ? v2Keys : data['version'] === 3 ? v3Keys : data['version'] === 4 ? v4Keys : keys;
  if (Object.keys(data).length !== expected.length ||
      !expected.every(key => Object.prototype.hasOwnProperty.call(data,key))) {
    throw new Error('Unknown or missing appearance fields.');
  }
  // Colons outside strings count members; the allowed array contains strings
  // only. This also detects duplicate keys normalized by JSON.parse.
  let quoted=false, escaped=false, members=0;
  for (const c of text) {
    if (quoted) {
      if (escaped) { escaped=false; }
      else if (c==='\\') { escaped=true; }
      else if (c==='"') { quoted=false; }
    } else if (c==='"') { quoted=true; }
    else if (c===':') { ++members; }
  }
  if (members!==expected.length || ![1,2,3,4,5].includes(data['version'] as number) ||
      !Number.isInteger(data['colorScheme']) || ![0,1,2].includes(data['colorScheme'] as number) ||
      typeof data['accentColor']!=='string' || !/^(#[0-9a-fA-F]{6})?$/.test(data['accentColor']) ||
      !Number.isInteger(data['sidebarWidth']) || (data['sidebarWidth'] as number)<224 ||
      (data['sidebarWidth'] as number)>400 || typeof data['showClock']!=='boolean' ||
      typeof data['showShortcuts']!=='boolean') {
    throw new Error('Invalid, duplicate or unsupported appearance values.');
  }
  if (data['version']===1) {
    // Legacy imports do not overwrite layout choices that did not exist in v1.
    return parseAppearance(JSON.stringify({...fallback,...data,version:5,toolbarActions:[...fallback.toolbarActions]}));
  }
  const actions=data['toolbarActions'];
  if (!Number.isInteger(data['density']) || ![0,1].includes(data['density'] as number) ||
      !Array.isArray(actions) || actions.length>toolbarActions.length ||
      !actions.every(a => typeof a==='string' && (toolbarActions as readonly string[]).includes(a)) ||
      new Set(actions).size!==actions.length ||
      !Number.isInteger(data['contentRadius']) || ![0,8,12].includes(data['contentRadius'] as number) ||
      !Number.isInteger(data['backgroundStyle']) || ![0,1].includes(data['backgroundStyle'] as number) ||
      !['toolbarLabels','reduceMotion','sidebarCollapsed','showBookmarksBar','showGreeting']
          .every(key => typeof data[key]==='boolean')) {
    throw new Error('Invalid or unsupported layout values.');
  }
  if(data['version']===2) {
    return parseAppearance(JSON.stringify({...fallback,...data,version:5}));
  }
  if(!Number.isInteger(data['visualStyle']) || ![0,1].includes(data['visualStyle'] as number) ||
      !Number.isInteger(data['sceneMode']) || ![0,1].includes(data['sceneMode'] as number) ||
      !Number.isInteger(data['sceneQuality']) || ![0,1,2].includes(data['sceneQuality'] as number) ||
      typeof data['showTimer']!=='boolean' ||
      !['timerX','timerY'].every(key=>Number.isInteger(data[key]) && (data[key] as number)>=0 && (data[key] as number)<=1000)) {
    throw new Error('Invalid or unsupported scene values.');
  }
  if(data['version']===3) {return parseAppearance(JSON.stringify({...fallback,...data,version:5}));}
  if(data['version']===4) {return parseAppearance(JSON.stringify({...fallback,...data,version:5}));}
  if(typeof data['showNotebook']!=='boolean'||!validLayout(data as unknown as WidgetLayout)) {throw new Error('Invalid widget layout values.');}
  return {...data,toolbarActions:[...actions]} as unknown as Appearance;
}
