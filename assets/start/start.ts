// Portions Copyright 2021 The Chromium Authors. BSD-style license in LICENSE.
// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import 'chrome://resources/cr_components/most_visited/most_visited.js';
import {assert} from 'chrome://resources/js/assert.js';
import {loadTimeData} from 'chrome://resources/js/load_time_data.js';
import {LocalVideo,importVideo,readVideo,writeVideo,videoDefaults,validateVideoSettings} from './local_video.js';
import type {VideoAsset} from './local_video.js';
import {FlowScene} from './flow_scene.js';
import {FocusTimer} from './flow_widgets.js';
import {skColorToRgba} from 'chrome://resources/js/color_utils.js';
import type {Appearance} from './appearance_schema.js';
import {appearanceDefaults, parseAppearance, toolbarActions} from './appearance_schema.js';
import {BrowserProxy} from './browser_proxy.js';
const {callbackRouter,handler}=BrowserProxy.getInstance();
function element<T extends HTMLElement>(id:string):T {
  const value=document.getElementById(id); assert(value); return value as T;
}
const studio=element<HTMLDialogElement>('studio');
const query=element<HTMLInputElement>('query');
let current:Appearance;
let original:Appearance|null=null;
let previewQueue:Promise<boolean>=Promise.resolve(true);
let studioOpening=false, closing=false, editing=false, canvasEditing=false;
const wallpaperKey='l-browser-start-wallpaper-v1';
let wallpaper:string|null=null, originalWallpaper:string|null=null;
let videoAsset:VideoAsset|null=null,originalVideo:VideoAsset|null=null;
let importingVideo=false,mediaRevision=0;
const mediaChannel=new BroadcastChannel('l-browser-local-media-v1');
function cloneVideo(a:VideoAsset|null):VideoAsset|null {return a?{...a,settings:{...a.settings}}:null;}
function showVideo(asset:VideoAsset|null) {
  document.documentElement.toggleAttribute('has-video',!!asset);
  videoAsset=cloneVideo(asset);player.set(videoAsset);renderVideoControls();updateScene();
}
async function loadVideo() {
  const revision=++mediaRevision;
  try {const asset=await readVideo();if(revision===mediaRevision){showVideo(asset);}}
  catch {element('message').textContent='Saved video is unavailable. Choose or remove it in Customize → Wallpaper.';}
}
function renderVideoControls() {
  element('video-controls').hidden=!videoAsset;
  element('video-storage').textContent=videoAsset?`${(videoAsset.blob.size/1048576).toFixed(2)} MiB video + ${(videoAsset.poster.size/1024).toFixed(0)} KiB poster. Local to this profile; excluded from exports.`:'No video stored.';
  const s=videoAsset?.settings||videoDefaults;
  for(const key of ['fit','x','y','brightness','overlay','blur','speed'] as const) {element<HTMLInputElement>(`video-${key}`).value=String(s[key]);}
  element<HTMLInputElement>('video-paused').checked=s.paused;
}
mediaChannel.addEventListener('message',()=>{if(!studio.open&&!canvasEditing){void loadVideo();}});
window.addEventListener('pagehide',e=>{if(!e.persisted){mediaRevision++;mediaChannel.close();}});

const actionNames:Record<string,string>={bookmarks:'Bookmarks',history:'History',
  downloads:'Downloads',find:'Find in page',print:'Print','copy-url':'Copy URL'};
let renderedActions='';
function announce(text:string) { element('studio-message').textContent=text; }
function displayWallpaper(value:string|null) {
  if (value && (value.length>2900000 ||
      !/^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/.test(value))) { value=null; }
  wallpaper=value;
  element('wallpaper').style.backgroundImage=value?`url("${value}")`:'none';
}
function loadWallpaper() { try { displayWallpaper(localStorage.getItem(wallpaperKey)); } catch {} }
function saveWallpaper(value=wallpaper):boolean {
  try {
    if (value) { localStorage.setItem(wallpaperKey,value); }
    else { localStorage.removeItem(wallpaperKey); }
    return true;
  } catch { announce('Wallpaper storage is full. Remove the image or Cancel to restore your settings.'); return false; }
}
loadWallpaper();
window.addEventListener('storage',event=>{ if(event.key===wallpaperKey) { displayWallpaper(event.newValue); } });
// Custom colors are constrained for readable focus/selection accents on our surfaces.
function paintAccent() {
  if (!current) { return; }
  const dark=document.documentElement.hasAttribute('dark');
  const background=current.visualStyle===1?(dark?[20,17,23]:[255,250,252]):(dark?[46,44,42]:[250,249,246]);
  let rgb=(current.accentColor|| (dark?'#b9a9ee':'#7462b8')).slice(1)
      .match(/../g)!.map(v=>parseInt(v,16));
  const luminance=(color:number[])=>color.reduce((sum,c,i)=> {
    const n=c/255; return sum+[.2126,.7152,.0722][i]!*(n<=.04045?n/12.92:((n+.055)/1.055)**2.4);
  },0);
  const contrast=(a:number[],b:number[])=> {
    const [low,high]=[luminance(a),luminance(b)].sort((x,y)=>x-y);
    return (high!+.05)/(low!+.05);
  };
  const target=dark?255:0;
  for(let i=0;i<32 && contrast(rgb,background)<4.5;i++) {
    rgb=rgb.map(c=>Math.round(c*.9+target*.1));
  }
  document.documentElement.style.setProperty('--accent',`rgb(${rgb.join(' ')})`);
}
function renderActions() {
  const key=JSON.stringify(current.toolbarActions);
  if (renderedActions===key) { return; }
  renderedActions=key;
  const focused=document.activeElement?.id;
  const list=element('toolbar-order'); list.replaceChildren();
  if (!current.toolbarActions.length) {
    const row=document.createElement('li'); row.textContent='No optional actions. Navigation stays available.'; list.append(row);
  }
  current.toolbarActions.forEach((name,index)=>{
    const row=document.createElement('li'); row.draggable=true;
    const title=document.createElement('span'); title.textContent=actionNames[name]!; row.append(title);
    const addButton=(text:string,label:string,fn:()=>void,disabled=false)=> {
      const button=document.createElement('button'); button.textContent=text;
      button.id=`action-${name}-${text.replaceAll(' ','-')}`;
      button.setAttribute('aria-label',`${label} ${actionNames[name]}`);
      button.disabled=disabled; button.addEventListener('click',fn); row.append(button);
    };
    addButton('Earlier','Move earlier',()=>moveAction(name,index-1),index===0);
    addButton('Later','Move later',()=>moveAction(name,index+1),index===current.toolbarActions.length-1);
    addButton('Remove','Remove',()=>void preview({...current,toolbarActions:current.toolbarActions.filter(a=>a!==name)}));
    row.addEventListener('keydown',event=>{
      if (event.altKey && ['ArrowUp','ArrowDown'].includes(event.key)) {
        event.preventDefault(); moveAction(name,index+(event.key==='ArrowUp'?-1:1));
      }
    });
    row.addEventListener('dragstart',event=>event.dataTransfer?.setData('text/plain',name));
    row.addEventListener('dragover',event=>event.preventDefault());
    row.addEventListener('drop',event=>{
      event.preventDefault(); const from=event.dataTransfer?.getData('text/plain');
      if(from && current.toolbarActions.includes(from)) { moveAction(from,index); }
    });
    list.append(row);
  });
  const palette=element('toolbar-palette'); palette.replaceChildren();
  toolbarActions.filter(name=>!current.toolbarActions.includes(name)).forEach(name=>{
    const button=document.createElement('button'); button.textContent=`+ ${actionNames[name]}`;
    button.id=`palette-${name}`;
    button.addEventListener('click',()=>void preview({...current,toolbarActions:[...current.toolbarActions,name]})); palette.append(button);
  });
  if (focused) {
    let target=document.getElementById(focused) as HTMLButtonElement|null;
    if (!target || target.disabled) {
      const added=focused.startsWith('palette-')?focused.slice(8):null;
      const removed=/^action-(.+)-(Earlier|Later|Remove)$/.exec(focused)?.[1];
      target=document.getElementById(added?`action-${added}-Remove`:
          `palette-${removed}`) as HTMLButtonElement|null;
      if(!target && removed) { target=document.getElementById(`action-${removed}-Remove`) as HTMLButtonElement|null; }
    }
    target?.focus();
  }
}
function moveAction(name:string,target:number) {
  if(target<0 || target>=current.toolbarActions.length) { return; }
  const actions=[...current.toolbarActions]; const source=actions.indexOf(name);
  if(source<0) { return; } actions.splice(source,1); actions.splice(target,0,name);
  void preview({...current,toolbarActions:actions});
  announce(`${actionNames[name]} moved to position ${target+1}.`);
}
function render(state:Appearance) {
  current={...state,toolbarActions:[...state.toolbarActions]};
  document.documentElement.toggleAttribute('crimson',state.visualStyle===1);
  for(const [id,value] of [['visual-style',state.visualStyle],['scene-mode',state.sceneMode],['scene-quality',state.sceneQuality]] as const) {element<HTMLSelectElement>(id).value=String(value);}
  element<HTMLInputElement>('show-timer').checked=state.showTimer;
  element('focus-timer').hidden=!state.showTimer;
  element('widget-canvas').hidden=!state.showClock&&!state.showTimer&&!canvasEditing;
  element('scene-label').textContent=state.visualStyle===1?'CRIMSON FLOW':'YOUR PERSONAL CANVAS';
  for(const button of document.querySelectorAll<HTMLButtonElement>('[data-preset]')) {
    button.setAttribute('aria-pressed',String(button.dataset['preset']==='crimson'&&state.visualStyle===1&&state.sceneMode===1 || button.dataset['preset']==='focus'&&state.visualStyle===1&&state.sceneQuality===0));
  }
  for(const [name,value] of [['scheme',state.colorScheme],['density',state.density],['radius',state.contentRadius]] as const) {
    document.querySelectorAll<HTMLInputElement>(`input[name=${name}]`).forEach(input=>{ input.checked=Number(input.value)===value; });
  }
  element<HTMLInputElement>('accent').value=state.accentColor||'#7462b8';
  element<HTMLInputElement>('width').value=String(state.sidebarWidth);
  element<HTMLOutputElement>('width-value').value=`${state.sidebarWidth} pt`;
  for(const [id,value] of [['show-clock',state.showClock],['show-shortcuts',state.showShortcuts],
    ['reduce-motion',state.reduceMotion],['sidebar-collapsed',state.sidebarCollapsed],
    ['show-bookmarks',state.showBookmarksBar],['toolbar-labels',state.toolbarLabels],
    ['show-greeting',state.showGreeting]] as const) { element<HTMLInputElement>(id).checked=value; }
  element<HTMLSelectElement>('background-style').value=String(state.backgroundStyle);
  element('clock').hidden=!state.showClock; element('destinations').hidden=!state.showShortcuts;
  element('greeting').hidden=!state.showGreeting; element('tagline').hidden=!state.showGreeting;
  element('start-header').hidden=!state.showGreeting;
  document.documentElement.toggleAttribute('soft',state.backgroundStyle===1);
  document.documentElement.toggleAttribute('reduce-motion',state.reduceMotion);
  document.querySelectorAll<HTMLButtonElement>('[data-accent]').forEach(button=>{
    button.setAttribute('aria-pressed',String(button.dataset['accent']===state.accentColor));
  });
  paintAccent(); renderActions(); updateClock(); positionTimer(); updateScene();
}
function preview(state:Appearance):Promise<boolean> {
  if(closing) { return Promise.resolve(false); }
  const valid=parseAppearance(JSON.stringify(state)); render(valid);
  previewQueue=previewQueue.then(async()=>{
    const result=await handler.setAppearance(valid);
    if(!result.accepted) { announce('These settings could not be applied. Cancel to restore your browser.'); }
    return result.accepted;
  }).catch(()=>{ announce('Customize could not save this preview. Try again or Cancel.'); return false; });
  return previewQueue;
}
const panelNames=['appearance','layout','start','motion','widgets','performance'];
function selectPanel(name:string,focus=false) {
  for(const section of panelNames) {
    const tab=element<HTMLButtonElement>(`section-${section}`); const selected=section===name;
    tab.setAttribute('aria-selected',String(selected)); tab.tabIndex=selected?0:-1;
    element(`panel-${section}`).hidden=!selected;
    if(selected && focus) { tab.focus(); }
  }
}
// Search is an index into the existing controls, never a second settings model.
const settingsQuery=element<HTMLInputElement>('settings-query');
const settingsIndex=[
  ['Native visual style','appearance','#visual-style','theme crimson classic obsidian'],
  ['Background motion','motion','#scene-mode','animation crimson current still ribbons'],
  ['Scene performance','performance','#scene-quality','balanced expressive still cpu'],
  ['Focus timer','widgets','#show-timer','clock countdown'],
  ['Appearance','appearance','input[name=scheme]:checked','theme light dark system'],
  ['Accent palette','appearance','[data-accent]','color iris fern clay lagoon'],
  ['Custom accent','appearance','#accent','color picker'],
  ['Content corners','appearance','input[name=radius]:checked','frame radius square subtle soft'],
  ['Reduce interface motion','motion','#reduce-motion','animation accessibility'],
  ['Tab density','layout','input[name=density]:checked','compact comfortable spacing'],
  ['Sidebar width','layout','#width','resize tabs'],
  ['Collapse sidebar','layout','#sidebar-collapsed','vertical tabs rail'],
  ['Show bookmarks bar','layout','#show-bookmarks','favorites toolbar'],
  ['Label optional toolbar actions','layout','#toolbar-labels','icons text buttons'],
  ['Edit layout','layout','#edit-layout','toolbar actions order reorder move add remove bookmarks history downloads find print copy url'],
  ['Restore Essential layout','layout','#restore-layout','reset default toolbar'],
  ['Heading and introduction','widgets','#show-greeting','greeting title start page'],
  ['Clock and date','widgets','#show-clock','time start page'],
  ['Destinations','widgets','#show-shortcuts','shortcuts links start page'],
  ['Background','start','#background-style','porcelain graphite soft accent start page'],
  ['Choose local wallpaper','start','#wallpaper-choose','image photo png jpeg webp background'],
  ['Local video wallpaper','start','#video-choose','webm video live playback fit fill focal poster pause'],
  ['Remove wallpaper','start','#wallpaper-clear','image photo background'],
] as const;
function searchSettings() {
  const words=settingsQuery.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const results=element('settings-results'); results.replaceChildren();
  results.hidden=words.length===0; element('settings-clear').hidden=results.hidden;
  if(!words.length) { element('settings-status').textContent=''; return; }
  const matches=settingsIndex.filter(row=>words.every(word=>[row[0],row[1],row[3]].join(' ').toLocaleLowerCase().includes(word)));
  element('settings-status').textContent=matches.length?
      `${matches.length} matching ${matches.length===1?'setting':'settings'}. Choose one to go to its control.`:
      'No matching settings. Try “tabs”, “toolbar” or “wallpaper”.';
  for(const [title,panel,selector] of matches) {
    const row=document.createElement('li'); const button=document.createElement('button');
    button.append(document.createTextNode(title));
    const section=document.createElement('small');
    section.textContent=panel==='start'?'Wallpaper':panel==='appearance'?'Theme':panel[0]!.toUpperCase()+panel.slice(1);
    button.append(section);
    button.addEventListener('click',()=>{
      settingsQuery.value=''; searchSettings(); selectPanel(panel);
      document.querySelector<HTMLElement>(`#panel-${panel} ${selector}`)?.focus();
    });
    row.append(button); results.append(row);
  }
}
settingsQuery.addEventListener('input',searchSettings);
element('settings-clear').addEventListener('click',()=>{
  settingsQuery.value=''; searchSettings(); settingsQuery.focus();
});
settingsQuery.addEventListener('keydown',event=>{
  if(event.key==='ArrowDown'||event.key==='Enter') {
    event.preventDefault();
    const first=element('settings-results').querySelector<HTMLButtonElement>('button');
    if(event.key==='Enter') { first?.click(); } else { first?.focus(); }
  }
});
element('settings-results').addEventListener('keydown',event=>{
  if(event.key==='ArrowDown'||event.key==='ArrowUp') {
    event.preventDefault();
    const buttons=Array.from(element('settings-results').querySelectorAll('button'));
    const index=buttons.indexOf(document.activeElement as HTMLButtonElement);
    const next=index+(event.key==='ArrowDown'?1:-1);
    if(next<0) { settingsQuery.focus(); } else { buttons[Math.min(next,buttons.length-1)]?.focus(); }
  }
});
// First Escape clears search without canceling pending appearance previews.
studio.addEventListener('keydown',event=>{
  if(event.key==='Escape'&&settingsQuery.value) {
    event.preventDefault(); event.stopPropagation();
    settingsQuery.value=''; searchSettings(); settingsQuery.focus();
  }
},true);
for(const name of panelNames) {
  element(`section-${name}`).addEventListener('click',()=>selectPanel(name));
  element(`section-${name}`).addEventListener('keydown',event=>{
    if(['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) {
      event.preventDefault(); const names=panelNames;
      const index=event.key==='Home'?0:event.key==='End'?names.length-1:
          (names.indexOf(name)+(event.key==='ArrowRight'?1:names.length-1))%names.length;
      selectPanel(names[index]!,true);
    }
  });
}
async function openStudio() {
  if(canvasEditing) {element('message').textContent='Apply or Cancel the canvas arrangement first.';return;}
  if(studio.open||studioOpening) { return; } studioOpening=true;
  try {
    const result=await handler.beginCustomization();
    if(!result.accepted) { element('message').textContent='Customize is already open in another tab in this profile.'; return; }
    await loadVideo();
    render(result.appearance); original={...current,toolbarActions:[...current.toolbarActions]};
    loadWallpaper(); originalWallpaper=wallpaper; originalVideo=cloneVideo(videoAsset); closing=false; editing=false;
    element('layout-editor').hidden=true; element('edit-layout').setAttribute('aria-pressed','false');
    element('edit-layout').textContent='Edit layout';
    settingsQuery.value=''; searchSettings();
    selectPanel('appearance'); announce(''); studio.showModal(); updateScene();
    element(['scheme-system','scheme-light','scheme-dark'][current.colorScheme]!).focus();
  } finally { studioOpening=false; }
}
function clearStudioRoute() { if(location.hash==='#appearance') { history.replaceState(null,'',location.pathname); } }
async function finish(apply:boolean) {
  if(closing||importingVideo) { if(importingVideo){announce('Wait for video validation before Apply or Cancel.');}return; } closing=true;
  const previewSaved=await previewQueue;
  if(apply && !previewSaved) { closing=false; return; }
  if(apply) {try {await writeVideo(videoAsset);if(!saveWallpaper()){await writeVideo(originalVideo);closing=false;return;}} catch(e) {announce(e instanceof Error?e.message:'Could not save video.');closing=false;return;}}
  const result=await handler.finishCustomization(apply);
  if(!result.accepted) { if(apply){await writeVideo(originalVideo);saveWallpaper(originalWallpaper);} announce('Customize could not finish. Reopen this tab and try again.'); closing=false; return; }
  if(!apply) { ++mediaRevision;showVideo(originalVideo);displayWallpaper(originalWallpaper); if(original) { render(original); } }
  if(apply){mediaChannel.postMessage('changed');}
  originalVideo=null;originalWallpaper=null;original=null;
  studio.close(); setCanvasEditing(false); clearStudioRoute(); element('customize').focus(); closing=false; updateScene();
}
window.addEventListener('hashchange',()=>{ if(location.hash==='#appearance') { void openStudio(); } });
element('customize').addEventListener('click',openStudio);
element('cancel').addEventListener('click',()=>void finish(false));
element('apply').addEventListener('click',()=>void finish(true));
studio.addEventListener('cancel',event=>{ event.preventDefault(); void finish(false); });
for(const [name,key] of [['scheme','colorScheme'],['density','density'],['radius','contentRadius']] as const) {
  document.querySelectorAll<HTMLInputElement>(`input[name=${name}]`).forEach(input=>input.addEventListener('change',()=>{
    if(input.checked) { void preview({...current,[key]:Number(input.value)}); }
  }));
}
element('accent').addEventListener('change',()=>void preview({...current,accentColor:element<HTMLInputElement>('accent').value}));
element('neutral').addEventListener('click',()=>void preview({...current,accentColor:''}));
document.querySelectorAll<HTMLButtonElement>('[data-accent]').forEach(button=>button.addEventListener('click',()=>void preview({...current,accentColor:button.dataset['accent']!})));
element('width').addEventListener('input',()=>void preview({...current,sidebarWidth:Number(element<HTMLInputElement>('width').value)}));
for(const [id,key] of [['show-clock','showClock'],['show-timer','showTimer'],['show-shortcuts','showShortcuts'],['toolbar-labels','toolbarLabels'],
  ['reduce-motion','reduceMotion'],['sidebar-collapsed','sidebarCollapsed'],['show-bookmarks','showBookmarksBar'],['show-greeting','showGreeting']] as const) {
  element(id).addEventListener('change',()=>void preview({...current,[key]:element<HTMLInputElement>(id).checked}));
}
for(const [id,key] of [['visual-style','visualStyle'],['scene-mode','sceneMode'],['scene-quality','sceneQuality']] as const) {element(id).addEventListener('change',()=>void preview({...current,[key]:Number(element<HTMLSelectElement>(id).value)}));}
element('background-style').addEventListener('change',()=>void preview({...current,backgroundStyle:Number(element<HTMLSelectElement>('background-style').value)}));
const essentialLayout={density:0,toolbarActions:[],toolbarLabels:false,sidebarWidth:248,
  sidebarCollapsed:true,showBookmarksBar:false,contentRadius:8,reduceMotion:false};
element('restore-layout').addEventListener('click',()=>void preview({...current,...essentialLayout}));
document.querySelectorAll<HTMLButtonElement>('[data-preset]').forEach(button=>button.addEventListener('click',()=>{
  const name=button.dataset['preset'];
  const changes=name==='crimson'?{visualStyle:1,colorScheme:2,accentColor:'#e53950',sceneMode:1,sceneQuality:1,reduceMotion:false,showClock:true,showTimer:true,showGreeting:true,showShortcuts:true,backgroundStyle:0}:
    name==='focus'?{visualStyle:1,colorScheme:2,accentColor:'#e53950',sceneMode:0,sceneQuality:0,reduceMotion:true,showClock:true,showTimer:false,showGreeting:false,showShortcuts:false}:
    name==='essential'?{...essentialLayout,showClock:false,showShortcuts:false,showGreeting:false,backgroundStyle:0}:
    name==='workspace'?{density:1,sidebarWidth:300,sidebarCollapsed:false,toolbarActions:['bookmarks','history','downloads'],toolbarLabels:false,
      showBookmarksBar:false,contentRadius:8,showClock:false,showShortcuts:true,showGreeting:true,backgroundStyle:0}:
    {density:1,sidebarWidth:280,sidebarCollapsed:false,toolbarActions:['downloads','copy-url'],toolbarLabels:false,
      showBookmarksBar:false,contentRadius:12,showClock:true,showShortcuts:true,showGreeting:true,backgroundStyle:1};
  void preview({...current,...changes}); announce(`${button.querySelector('strong')!.textContent} is previewed. Apply to keep it, or Cancel.`);
}));
element('edit-layout').addEventListener('click',async()=>{
  editing=!editing; const result=await handler.setLayoutEditing(editing);
  if(!result.accepted) { editing=false; announce('Open Customize again to edit layout.'); }
  element('layout-editor').hidden=!editing;
  element('edit-layout').setAttribute('aria-pressed',String(editing));
  element('edit-layout').textContent=editing?'Finish editing layout':'Edit layout';
});
element('reset').addEventListener('click',()=>{ ++mediaRevision;showVideo(null);displayWallpaper(null); void preview({...appearanceDefaults,toolbarActions:[]}); });
element('export').addEventListener('click',()=>{
  const state=parseAppearance(JSON.stringify(current));
  const url=URL.createObjectURL(new Blob([JSON.stringify(state,null,2)+'\n'],{type:'application/json'}));
  const link=document.createElement('a'); link.href=url; link.download='l-browser-appearance-v3.json'; link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000); announce('Exported appearance and supported layout only. Wallpaper and browsing data are excluded.');
});
element('import').addEventListener('click',()=>element<HTMLInputElement>('appearance-file').click());
element('appearance-file').addEventListener('change',async()=>{
  const input=element<HTMLInputElement>('appearance-file'); const file=input.files?.[0]; input.value=''; if(!file) { return; }
  try {
    if(file.size>65536) { throw new Error('Choose an appearance file up to 64 KiB.'); }
    if(!await preview(parseAppearance(await file.text(),current))) { throw new Error('This preview could not be applied.'); }
    announce('Imported preferences are previewed. Apply to keep them, or Cancel.');
  } catch(error) { announce(error instanceof Error?error.message:'Invalid appearance file.'); }
});
element('wallpaper-choose').addEventListener('click', () => element<HTMLInputElement>('wallpaper-file').click());
element('wallpaper-clear').addEventListener('click', () => {++mediaRevision;showVideo(null);displayWallpaper(null);});
element('wallpaper-file').addEventListener('change', async () => {
  const input = element<HTMLInputElement>('wallpaper-file');
  const file = input.files?.[0];
  input.value = '';
  if (!file) { return; }
  try {
    if (file.size > 2 * 1024 * 1024 ||
        !['image/png','image/jpeg','image/webp'].includes(file.type)) {
      throw new Error('Choose a PNG, JPEG or WebP file up to 2 MiB.');
    }
    const bitmap = await createImageBitmap(file);
    const valid = bitmap.width <= 4096 && bitmap.height <= 4096 &&
        bitmap.width * bitmap.height <= 16777216;
    bitmap.close();
    if (!valid) { throw new Error('Wallpaper dimensions must not exceed 4096 × 4096.'); }
    const data = await new Promise<string>((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result));
      reader.onerror = () => reject(new Error('The image could not be read.'));
      reader.readAsDataURL(file);
    });
    ++mediaRevision;showVideo(null);displayWallpaper(data);
    announce('Local wallpaper is previewed. Apply to save it.');
  } catch (error) { announce(error instanceof Error ? error.message : 'Invalid image.'); }
});
element('navigation').addEventListener('submit',async event=>{
  event.preventDefault(); const result=await handler.navigate(query.value);
  if(!result.accepted) { element('message').textContent='Enter a web address or search. Use the address bar for internal pages and other schemes.'; query.focus(); }
});
query.addEventListener('input',()=>{ element('message').textContent=''; });
function updateClock() {
  if(element('clock').hidden) { return; } const now=new Date();
  element('clock').querySelector('strong')!.textContent=new Intl.DateTimeFormat(undefined,{hour:'numeric',minute:'2-digit'}).format(now);
  element('clock').querySelector('.clock-date')!.textContent=new Intl.DateTimeFormat(undefined,{weekday:'short',month:'short',day:'numeric'}).format(now);
}

// Timer contents are private local data, separate from the appearance schema.
const timer=new FocusTimer(element('focus-timer'));
for(const [css,key] of [['obsidian','Obsidian'],['surface','Surface'],['elevated','Elevated'],['primary','Primary'],['interaction','Interaction'],['text','Text'],['secondary','Secondary']]) {
  document.documentElement.style.setProperty(`--flow-${css}`,loadTimeData.getString(`flow${key}`));
}
const player=new LocalVideo(element('live-wallpaper'),element<HTMLVideoElement>('video-wallpaper'),element<HTMLImageElement>('video-poster'),text=>{element('message').textContent=text;announce(text);},()=>{});
const scene=new FlowScene(element<HTMLCanvasElement>('flow-canvas'),()=>{updateClock();timer.render();},element('flow-status'));
function updateScene() {
  if(!current) {return;}
  player.enable(current.sceneQuality!==0&&!current.reduceMotion&&!canvasEditing&&
      !element('widget-canvas').contains(document.activeElement));
  scene.update(!videoAsset&&current.visualStyle===1?current.sceneMode:0,current.sceneQuality,current.reduceMotion,
      studio.open||canvasEditing||element('widget-canvas').contains(document.activeElement));
}
element('widget-canvas').addEventListener('focusin',updateScene);
element('widget-canvas').addEventListener('focusout',()=>setTimeout(updateScene,0));
function setCanvasEditing(value:boolean) {
  canvasEditing=value; element('canvas-editor').hidden=!value;
  element('widget-canvas').toggleAttribute('data-editing',value);
  element('customize').toggleAttribute('disabled',value);
  element('arrange-canvas').textContent=value?'Arranging…':'Arrange widgets';
  element('arrange-canvas').toggleAttribute('disabled',value);
  positionTimer();updateScene();
}
async function beginCanvas() {
  if(canvasEditing) {return;}
  if(!studio.open) {
    const result=await handler.beginCustomization();
    if(!result.accepted) {element('message').textContent='Finish Customize in the other tab first.';return;}
    render(result.appearance);original={...current,toolbarActions:[...current.toolbarActions]};
    originalWallpaper=wallpaper;originalVideo=cloneVideo(videoAsset);closing=false;
  } else {studio.close();clearStudioRoute();}
  setCanvasEditing(true);element('timer-handle').focus();
}
element('arrange-canvas').addEventListener('click',()=>void beginCanvas());
element('studio-arrange').addEventListener('click',()=>void beginCanvas());
element('canvas-cancel').addEventListener('click',()=>void finish(false));
element('canvas-apply').addEventListener('click',()=>void finish(true));
function positionTimer() {
  if(!current) {return;}
  const canvas=element('widget-canvas'),widget=element('focus-timer'),clock=element('clock');
  const stacked=!clock.hidden&&canvas.clientWidth<clock.offsetWidth+widget.offsetWidth+20;
  const minHeight=stacked?`${clock.offsetHeight+widget.offsetHeight+32}px`:'260px';
  if(canvas.style.minHeight!==minHeight) {canvas.style.minHeight=minHeight;}
  const maxX=Math.max(0,canvas.clientWidth-widget.offsetWidth),maxY=Math.max(0,canvas.clientHeight-widget.offsetHeight);
  let x=maxX*current.timerX/1000,y=maxY*current.timerY/1000;
  if(!clock.hidden&&x<clock.offsetWidth+20&&y<clock.offsetHeight+20) {
    if(maxX>=clock.offsetWidth+20) {x=clock.offsetWidth+20;}
    else {y=Math.min(maxY,clock.offsetHeight+20);}
  }
  widget.style.left=`${x}px`;widget.style.top=`${y}px`;
}
new ResizeObserver(positionTimer).observe(element('widget-canvas'));
const handle=element('timer-handle');
handle.addEventListener('click',()=>{if(!canvasEditing) {void beginCanvas();}});
document.addEventListener('keydown',event=>{
  if(event.key==='Escape'&&canvasEditing&&!drag) {event.preventDefault();void finish(false);}
});
let drag:{x:number;y:number}|null=null;
handle.addEventListener('pointerdown',event=>{
  if(!canvasEditing) {return;}event.preventDefault();handle.setPointerCapture(event.pointerId);
  const rect=element('focus-timer').getBoundingClientRect();drag={x:event.clientX-rect.left,y:event.clientY-rect.top};
});
handle.addEventListener('pointermove',event=>{
  if(!drag||!canvasEditing) {return;}
  const canvas=element('widget-canvas'),widget=element('focus-timer'),bounds=canvas.getBoundingClientRect();
  const normalize=(v:number,max:number)=>Math.max(0,Math.min(1000,Math.round(v/Math.max(1,max)*40)*25));
  current={...current,timerX:normalize(event.clientX-bounds.left-drag.x,canvas.clientWidth-widget.offsetWidth),timerY:normalize(event.clientY-bounds.top-drag.y,canvas.clientHeight-widget.offsetHeight)};
  positionTimer();
});
const endDrag=()=>{if(drag) {drag=null;void preview({...current});}};
handle.addEventListener('pointerup',endDrag);handle.addEventListener('pointercancel',endDrag);
handle.addEventListener('keydown',event=>{
  if(!canvasEditing||!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)) {return;}
  event.preventDefault();const step=event.shiftKey?100:25;
  const clamp=(v:number)=>Math.max(0,Math.min(1000,v));
  void preview({...current,timerX:clamp(current.timerX+(event.key==='ArrowLeft'?-step:event.key==='ArrowRight'?step:0)),timerY:clamp(current.timerY+(event.key==='ArrowUp'?-step:event.key==='ArrowDown'?step:0))});
});
callbackRouter.setTheme.addListener(theme=>{
  const html=document.documentElement; html.toggleAttribute('dark',theme.mostVisited.isDark);
  html.style.backgroundColor=theme.colorBackground; html.style.setProperty('--ink',skColorToRgba(theme.textColor));
  const tiles=document.querySelector('cr-most-visited'); assert(tiles); tiles.theme=theme.mostVisited; paintAccent();
});
callbackRouter.setAppearance.addListener(state=>render(state));
handler.updateTheme();
void handler.getAppearance().then(result=>{ render(result.appearance); if(location.hash==='#appearance') { void openStudio(); } });

void loadVideo();
element('video-choose').addEventListener('click',()=>element<HTMLInputElement>('video-file').click());
element('video-file').addEventListener('change',async()=>{
  const input=element<HTMLInputElement>('video-file');const file=input.files?.[0];input.value='';
  if(!file||importingVideo){return;}
  importingVideo=true;const revision=++mediaRevision;
  element<HTMLButtonElement>('apply').disabled=true;
  element<HTMLButtonElement>('video-choose').disabled=true;
  announce('Validating local WebM and creating a static poster…');
  try {const asset=await importVideo(file);if(revision===mediaRevision&&studio.open){showVideo(asset);displayWallpaper(null);announce(`${(asset.blob.size/1048576).toFixed(2)} MiB will be stored in this profile on Apply. Cancel retains your previous wallpaper.`);}}
  catch(e){announce(e instanceof Error?e.message:'Could not read this video.');}
  finally{importingVideo=false;element<HTMLButtonElement>('apply').disabled=false;element<HTMLButtonElement>('video-choose').disabled=false;}
});
for(const key of ['fit','x','y','brightness','overlay','blur','speed','paused'] as const) {
  element(`video-${key}`).addEventListener('input',()=>{
    if(!videoAsset){return;}const input=element<HTMLInputElement>(`video-${key}`);
    const value=key==='paused'?input.checked:key==='fit'?input.value:Number(input.value);
    try{const settings=validateVideoSettings({...videoAsset.settings,[key]:value});videoAsset={...videoAsset,settings};player.configure(settings);}
    catch{announce('Unsupported video setting.');renderVideoControls();}
  });
}
