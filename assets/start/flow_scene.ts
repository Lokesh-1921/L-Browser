// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Visibility owns rendering. Native omnibox focus is not page visibility.
export class FlowScene {
  private canvas:HTMLCanvasElement;
  private tick:()=>void;
  private status:HTMLElement;
  private context:CanvasRenderingContext2D|null;
  private frame=0;
  private heartbeat=0;
  private generation=0;
  private brush:CanvasGradient|null=null;
  private brushDirty=true;
  private lastDraw=0;
  private lastTick=0;
  private phase=0;
  private mode=0;
  private quality=1;
  private reduced=false;
  private blocked=false;
  private lost=false;
  private suspended=false;
  private disposed=false;
  private hasSize=false;
  private posterDirty=true;
  private listeners=new AbortController();
  private observer:ResizeObserver;
  private media=matchMedia('(prefers-reduced-motion: reduce)');
  private contrast=matchMedia('(forced-colors: active)');
  constructor(canvas:HTMLCanvasElement,tick:()=>void,status:HTMLElement) {
    this.canvas=canvas;this.tick=tick;this.status=status;
    this.context=canvas.getContext('2d',{alpha:true});
    const options={signal:this.listeners.signal};
    const refresh=()=>this.refresh();
    document.addEventListener('visibilitychange',refresh,options);
    document.addEventListener('freeze',()=>{this.suspended=true;this.refresh();},options);
    document.addEventListener('resume',()=>{this.suspended=false;this.refresh();},options);
    window.addEventListener('pagehide',event=>{
      if(event.persisted) {this.suspended=true;this.refresh();} else {this.dispose();}
    },options);
    window.addEventListener('pageshow',()=>{this.suspended=false;this.refresh();},options);
    this.media.addEventListener('change',()=>{this.posterDirty=true;this.refresh();},options);
    this.contrast.addEventListener('change',()=>{this.posterDirty=true;this.refresh();},options);
    this.observer=new ResizeObserver(()=>{this.resize();this.refresh();});
    this.observer.observe(canvas);
    canvas.addEventListener('contextlost',()=>{this.lost=true;this.refresh();},options);
    canvas.addEventListener('contextrestored',()=>{
      this.lost=false;this.context=canvas.getContext('2d');this.posterDirty=true;this.brushDirty=true;this.resize();this.refresh();
    },options);
    this.resize();this.refresh();
  }
  update(mode:number,quality:number,reduced:boolean,blocked:boolean) {
    if(this.disposed) {return;}
    this.mode=mode;this.quality=quality;this.reduced=reduced;this.blocked=blocked;
    this.posterDirty=true;this.brushDirty=true;this.resize();this.refresh();
  }
  dispose() {
    if(this.disposed) {return;}
    this.disposed=true;this.cancel();this.listeners.abort();this.observer.disconnect();
  }
  private visible() {
    return !this.disposed&&!this.suspended&&this.hasSize&&document.visibilityState==='visible';
  }
  private resize() {
    const bounds=this.canvas.getBoundingClientRect();
    this.hasSize=bounds.width>0&&bounds.height>0;
    const max=this.quality===2?1280:960;
    const scale=Math.min(1,max/Math.max(1,bounds.width), (this.quality===2?720:540)/Math.max(1,bounds.height));
    const width=Math.max(1,Math.round(bounds.width*scale)),height=Math.max(1,Math.round(bounds.height*scale));
    if(this.canvas.width!==width||this.canvas.height!==height) {
      this.canvas.width=width;this.canvas.height=height;this.posterDirty=true;this.brushDirty=true;
    }
  }
  private cancel() {
    ++this.generation;cancelAnimationFrame(this.frame);clearTimeout(this.heartbeat);
    this.frame=0;this.heartbeat=0;this.lastDraw=0;this.lastTick=0;
  }
  private refresh() {
    if(this.disposed) {return;}
    this.cancel();
    const visible=this.visible();
    const animated=!!this.context&&!this.lost&&this.mode===1&&this.quality>0&&
        !this.reduced&&!this.media.matches&&!this.contrast.matches&&!this.blocked;
    this.canvas.dataset['state']=!this.context||this.lost?'fallback':!visible?'paused':animated?'running':'still';
    this.status.textContent=!visible?'Paused while this page is hidden.':animated?
        `Crimson Current · ${this.quality===2?'Expressive':'Balanced'}`:'Still · decorative motion paused';
    // A background-created tab also gets a complete poster, without a live loop.
    if(this.posterDirty&&this.context&&!this.lost&&this.hasSize) {
      this.draw(this.phase);this.posterDirty=false;
    }
    if(!visible) {return;}
    this.tick();
    const generation=this.generation;
    if(animated) {this.scheduleFrame(generation);}
    else {this.heartbeat=window.setTimeout(()=>this.tickStill(generation),1000);}
  }
  private tickStill(generation:number) {
    if(generation!==this.generation||this.disposed) {return;}
    this.heartbeat=0;
    if(!this.visible()) {this.refresh();return;}
    this.tick();this.heartbeat=window.setTimeout(()=>this.tickStill(generation),1000);
  }
  private scheduleFrame(generation:number,paced=false) {
    const request=()=>{
      if(generation!==this.generation||this.disposed) {return;}
      this.heartbeat=0;
      this.frame=requestAnimationFrame(time=>{
        if(generation!==this.generation||this.disposed) {return;}
        this.frame=0;this.animate(time,generation);
      });
    };
    // Do not wake the main/compositor pipeline on every display refresh just
    // to skip drawing. One cancellable cadence wake precedes the next RAF.
    if(paced) {this.heartbeat=window.setTimeout(request,1000/(this.quality===2?30:20));}
    else {request();}
  }
  private animate(time:number,generation:number) {
    if(!this.visible()) {this.refresh();return;}
    if(time-this.lastTick>=1000) {this.tick();this.lastTick=time;}
    if(!this.lastDraw) {this.lastDraw=time;}
    if(time-this.lastDraw>=1000/(this.quality===2?30:20)) {
      this.phase+=Math.min(time-this.lastDraw,100)*.00012;
      this.draw(this.phase);this.lastDraw=time;
    }
    this.scheduleFrame(generation,true);
  }
  private draw(time:number) {
    const c=this.context;if(!c||this.lost) {return;}
    const w=this.canvas.width,h=this.canvas.height;c.clearRect(0,0,w,h);
    if(this.contrast.matches) {return;}
    c.globalCompositeOperation='screen';
    if(!this.brush||this.brushDirty) {
      const styles=getComputedStyle(document.documentElement);
      const primary=styles.getPropertyValue('--flow-primary').trim()||'#e53950';
      const interaction=styles.getPropertyValue('--flow-interaction').trim()||'#ff536a';
      this.brush=c.createLinearGradient(0,h,w,0);
      this.brush.addColorStop(0,'rgba(80,8,33,0)');this.brush.addColorStop(.45,primary+'42');
      this.brush.addColorStop(.8,interaction+'94');this.brush.addColorStop(1,'rgba(84,8,30,0)');
      this.brushDirty=false;
    }
    for(let ribbon=0;ribbon<4;ribbon++) {
      const path=new Path2D();
      for(let i=0;i<=36;i++) {
        const u=i/36,x=u*w;
        const y=h*(.82-u*.58+Math.sin(u*5.2+time+ribbon*.4)*.16+ribbon*.075);
        if(i===0) {path.moveTo(x,y);} else {path.lineTo(x,y);}
      }
      c.strokeStyle=this.brush;c.lineWidth=24+ribbon*9;c.lineCap='round';c.globalAlpha=.16;c.stroke(path);
      c.lineWidth=3+ribbon;c.globalAlpha=.35;c.stroke(path);
      c.lineWidth=.8;c.globalAlpha=.65;c.stroke(path);
    }
    c.globalAlpha=1;c.globalCompositeOperation='source-over';
  }
}
