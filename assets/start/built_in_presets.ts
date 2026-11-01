// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import type {Appearance} from './appearance_schema.js';
export const essentialLayout:Partial<Appearance>={density:0,toolbarActions:[],toolbarLabels:false,sidebarWidth:248,
  sidebarCollapsed:true,showBookmarksBar:false,contentRadius:8,reduceMotion:false};
// Presets change the existing appearance state; never notebook/media contents or a
// separate theme store. Solid surfaces remain the supported transparency fallback.
const presets:Record<string,Partial<Appearance>>={
  crimson:{visualStyle:1,colorScheme:2,accentColor:'#e53950',sceneMode:1,sceneQuality:1,reduceMotion:false,showNotebook:true,showClock:true,showTimer:true,showGreeting:true,showShortcuts:true,backgroundStyle:0},
  midnight:{visualStyle:0,colorScheme:2,accentColor:'#8d9bff',sceneMode:0,sceneQuality:0,reduceMotion:true,showNotebook:false,showClock:true,showTimer:false,showGreeting:true,showShortcuts:true,backgroundStyle:1},
  porcelain:{visualStyle:0,colorScheme:1,accentColor:'#6651bd',sceneMode:0,sceneQuality:0,reduceMotion:true,showNotebook:false,showClock:true,showTimer:false,showGreeting:true,showShortcuts:true,backgroundStyle:0},
  focus:{visualStyle:1,colorScheme:2,accentColor:'#e53950',sceneMode:0,sceneQuality:0,reduceMotion:true,showNotebook:false,showClock:true,showTimer:false,showGreeting:false,showShortcuts:false},
  essential:{...essentialLayout,showNotebook:false,showClock:false,showShortcuts:false,showGreeting:false,backgroundStyle:0},
  workspace:{density:1,sidebarWidth:300,sidebarCollapsed:false,toolbarActions:['bookmarks','history','downloads'],toolbarLabels:false,showBookmarksBar:false,contentRadius:8,showClock:false,showShortcuts:true,showGreeting:true,backgroundStyle:0},
  personal:{density:1,sidebarWidth:280,sidebarCollapsed:false,toolbarActions:['downloads','copy-url'],toolbarLabels:false,showBookmarksBar:false,contentRadius:12,showClock:true,showShortcuts:true,showGreeting:true,backgroundStyle:1},
};
export function builtInPreset(name:string):Partial<Appearance>|null {
  return Object.prototype.hasOwnProperty.call(presets,name)?structuredClone(presets[name]!):null;
}
export function matchesBuiltInPreset(name:string,state:Appearance):boolean {
  const preset=builtInPreset(name);
  return !!preset&&Object.entries(preset).every(([key,value])=>JSON.stringify(state[key as keyof Appearance])===JSON.stringify(value));
}
