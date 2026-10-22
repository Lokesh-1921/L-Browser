// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Media belongs to this profile's internal origin, never appearance exports.
export const MAX_VIDEO_BYTES=32*1024*1024;
export interface VideoSettings {
  version:number; fit:'cover'|'contain'; x:number; y:number; brightness:number;
  overlay:number; blur:number; speed:number; paused:boolean;
}
export const videoDefaults:VideoSettings={version:1,fit:'cover',x:50,y:50,
  brightness:70,overlay:75,blur:0,speed:1,paused:false};
export function validateVideoSettings(value:unknown):VideoSettings {
  if(!value||typeof value!=='object'||Array.isArray(value)) {throw new Error('Invalid video settings.');}
  const v=value as Record<string,unknown>;
  if(Object.keys(v).sort().join()!==Object.keys(videoDefaults).sort().join()||v['version']!==1||
      !['cover','contain'].includes(v['fit'] as string)||typeof v['paused']!=='boolean') {throw new Error('Invalid video settings.');}
  for(const [key,min,max] of [['x',0,100],['y',0,100],['brightness',20,100],['overlay',75,90],['blur',0,12],['speed',.5,1.5]] as const) {
    if(typeof v[key]!=='number'||!Number.isFinite(v[key])||v[key]<min||v[key]>max) {throw new Error('Invalid video settings.');}
  }
  return {...v} as unknown as VideoSettings;
}
export function validateVideoHeader(bytes:Uint8Array,size:number) {
  if(size<=0||size>MAX_VIDEO_BYTES) {throw new Error('Choose a WebM video up to 32 MiB.');}
  if(bytes[0]!==0x1a||bytes[1]!==0x45||bytes[2]!==0xdf||bytes[3]!==0xa3||
      !new TextDecoder().decode(bytes).includes('webm')) {throw new Error('Choose a WebM video. MP4, MOV and other containers are not enabled here.');}
}
export function validateVideoMetadata(width:number,height:number,duration:number) {
  if(!Number.isInteger(width)||!Number.isInteger(height)||!Number.isFinite(duration)||duration<=0||duration>180||width<=0||height<=0||
      width>1920||height>1920||width*height>1920*1080) {
    throw new Error('Use a video up to 3 minutes and 1920 × 1080 pixels (portrait allowed).');
  }
}
export interface VideoAsset {version:number;blob:Blob;poster:Blob;settings:VideoSettings;}
function validateAsset(value:unknown):VideoAsset|null {
  if(value===undefined||value===null) {return null;}
  const v=value as VideoAsset;
  if(v.version!==1||!(v.blob instanceof Blob)||v.blob.type!=='video/webm'||
      !v.blob.size||v.blob.size>MAX_VIDEO_BYTES||!(v.poster instanceof Blob)||
      v.poster.size>512*1024||v.poster.type!=='image/webp') {throw new Error('Saved video is unavailable. Choose it again or remove it.');}
  return {...v,settings:validateVideoSettings(v.settings)};
}
// One atomic slot: replacement/removal drops the previous reference. Chromium
// owns blob files and garbage collection. No paths, remote fetches or file handles.
async function database():Promise<IDBDatabase> {
  return new Promise((resolve,reject)=>{
    const request=indexedDB.open('l-browser-local-media',1);
    request.onupgradeneeded=()=>request.result.createObjectStore('wallpaper');
    request.onsuccess=()=>resolve(request.result);
    request.onerror=()=>reject(new Error('Local video storage is unavailable.'));
    request.onblocked=()=>reject(new Error('Close older start pages and try again.'));
  });
}
export async function readVideo():Promise<VideoAsset|null> {
  const db=await database();
  try {return await new Promise((resolve,reject)=>{
    const tx=db.transaction('wallpaper','readonly');const r=tx.objectStore('wallpaper').get('current');
    tx.oncomplete=()=>{try {resolve(validateAsset(r.result));}catch(e){reject(e);}};
    tx.onabort=()=>reject(new Error('Could not read the saved video.'));
  });} finally {db.close();}
}
export async function writeVideo(asset:VideoAsset|null):Promise<void> {
  validateAsset(asset);
  const db=await database();
  try {await new Promise<void>((resolve,reject)=>{
    const tx=db.transaction('wallpaper','readwrite');const store=tx.objectStore('wallpaper');
    if(asset) {store.put(asset,'current');} else {store.delete('current');}
    tx.oncomplete=()=>resolve();
    tx.onabort=()=>reject(new Error('Video could not be saved. Check free storage; the previous video was retained.'));
  });} finally {db.close();}
}
export async function importVideo(file:File):Promise<VideoAsset> {
  validateVideoHeader(new Uint8Array(await file.slice(0,4096).arrayBuffer()),file.size);
  const blob=new Blob([file],{type:'video/webm'});
  const video=document.createElement('video');video.muted=true;video.preload='auto';
  if(!video.canPlayType('video/webm')) {throw new Error('This build cannot play WebM video.');}
  const url=URL.createObjectURL(blob);
  try {
    await new Promise<void>((resolve,reject)=>{
      const timer=window.setTimeout(()=>{cleanup();reject(new Error('Video decoding timed out. Try a shorter or simpler WebM.'));},15000);
      const cleanup=()=>{clearTimeout(timer);video.onloadedmetadata=null;video.onloadeddata=null;video.onerror=null;};
      video.onloadedmetadata=()=>{
        try {validateVideoMetadata(video.videoWidth,video.videoHeight,video.duration);}
        catch(e){cleanup();reject(e);}
      };
      video.onloadeddata=()=>{cleanup();resolve();};
      video.onerror=()=>{cleanup();reject(new Error('Unsupported or damaged WebM. Use VP8 or VP9 video; no proprietary codecs were added.'));};
      video.src=url;
    });
    validateVideoMetadata(video.videoWidth,video.videoHeight,video.duration);
    const canvas=document.createElement('canvas');const scale=Math.min(1,640/video.videoWidth,360/video.videoHeight);
    canvas.width=Math.max(1,Math.round(video.videoWidth*scale));canvas.height=Math.max(1,Math.round(video.videoHeight*scale));
    const ctx=canvas.getContext('2d');if(!ctx){throw new Error('Could not create a static video poster.');}
    ctx.drawImage(video,0,0,canvas.width,canvas.height);
    const poster=await new Promise<Blob>((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error('Could not create a poster.')),'image/webp',.75));
    return {version:1,blob,poster,settings:{...videoDefaults}};
  } finally {video.pause();video.removeAttribute('src');video.load();URL.revokeObjectURL(url);}
}
// A light lifecycle controller; no rendering loop. Browser media schedules frames.
export class LocalVideo {
  private asset:VideoAsset|null=null;
  private urls:string[]=[];
  private abort=new AbortController();
  private suspended=false;private disposed=false;private enabled=true;private failed=false;
  private reduced=matchMedia('(prefers-reduced-motion: reduce)');
  private forced=matchMedia('(forced-colors: active)');
  private root:HTMLElement;private video:HTMLVideoElement;private poster:HTMLImageElement;
  private report:(text:string)=>void;private changed:()=>void;
  constructor(root:HTMLElement,video:HTMLVideoElement,poster:HTMLImageElement,
      report:(text:string)=>void,changed:()=>void) {
    this.root=root;this.video=video;this.poster=poster;this.report=report;this.changed=changed;
    const opts={signal:this.abort.signal};video.muted=true;video.loop=true;video.playsInline=true;
    document.addEventListener('visibilitychange',()=>this.reconcile(),opts);
    document.addEventListener('freeze',()=>{this.suspended=true;this.reconcile();},opts);
    document.addEventListener('resume',()=>{this.suspended=false;this.reconcile();},opts);
    window.addEventListener('pagehide',e=>{if(e.persisted){this.suspended=true;this.reconcile();}else{this.dispose();}},opts);
    window.addEventListener('pageshow',()=>{this.suspended=false;this.reconcile();},opts);
    for(const q of [this.reduced,this.forced]) {q.addEventListener('change',()=>this.reconcile(),opts);}
    video.addEventListener('error',()=>{this.failed=true;this.report('Video playback failed. The static poster is retained; replace or remove the video in Customize.');this.reconcile();},opts);
  }
  set(asset:VideoAsset|null) {
    if(this.disposed){return;}
    this.video.pause();this.video.removeAttribute('src');this.video.load();this.poster.removeAttribute('src');
    this.urls.forEach(url=>URL.revokeObjectURL(url));this.urls=[];this.asset=asset;this.failed=false;
    if(asset){this.urls=[URL.createObjectURL(asset.blob),URL.createObjectURL(asset.poster)];this.video.src=this.urls[0]!;this.poster.src=this.urls[1]!;this.video.poster=this.urls[1]!;}
    this.reconcile();
  }
  configure(settings:VideoSettings) {if(this.asset){this.asset={...this.asset,settings:validateVideoSettings(settings)};this.reconcile();}}
  enable(value:boolean) {if(this.enabled!==value){this.enabled=value;this.reconcile();}}
  private shouldPlay() {return !!this.asset&&this.enabled&&!this.asset.settings.paused&&!this.reduced.matches&&
    !this.forced.matches&&!this.suspended&&!this.disposed&&!this.failed&&document.visibilityState==='visible';}
  private reconcile() {
    const a=this.asset;this.root.hidden=!a||this.forced.matches;
    if(a){const s=a.settings;for(const el of [this.video,this.poster]){
      el.style.objectFit=s.fit;el.style.objectPosition=`${s.x}% ${s.y}%`;
      el.style.filter=`brightness(${s.brightness}%) blur(${s.blur}px)`;
    }this.root.style.setProperty('--video-overlay',String(s.overlay/100));this.video.playbackRate=s.speed;}
    const play=this.shouldPlay();this.poster.hidden=play;this.video.hidden=!play;
    this.root.dataset['playback']=play?'playing':'poster';
    if(play){void this.video.play().catch(()=>{if(this.shouldPlay()){this.failed=true;this.report('Playback paused by the browser. Static poster shown; choose Pause or replace the video.');this.reconcile();}});}else{this.video.pause();}
    this.changed();
  }
  dispose() {if(this.disposed){return;}this.disposed=true;this.abort.abort();this.video.pause();
    this.video.removeAttribute('src');this.video.load();this.poster.removeAttribute('src');
    this.urls.forEach(url=>URL.revokeObjectURL(url));this.urls=[];}
}
