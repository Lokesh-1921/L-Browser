// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// One bounded canvas and clock. No network, shader dependency or page injection.
export class FlowScene {
  private context:CanvasRenderingContext2D|null;
  private frame=0;
  private heartbeat=0;
  private lastDraw=0;
  private lastTick=0;
  private mode=0;
  private quality=1;
  private reduced=false;
  private blocked=false;
  private lost=false;
  private media=matchMedia('(prefers-reduced-motion: reduce)');
  private contrast=matchMedia('(forced-colors: active)');
  constructor(private canvas:HTMLCanvasElement,private tick:()=>void,private status:HTMLElement) {
    this.context=canvas.getContext('2d',{alpha:true});
    const refresh=()=>this.refresh();
    document.addEventListener('visibilitychange',refresh);
    window.addEventListener('focus',refresh); window.addEventListener('blur',refresh);
    this.media.addEventListener('change',refresh); this.contrast.addEventListener('change',refresh);
    new ResizeObserver(()=>{this.resize(); this.refresh();}).observe(canvas);
    canvas.addEventListener('contextlost',()=>{this.lost=true;this.refresh();});
    canvas.addEventListener('contextrestored',()=>{this.lost=false;this.context=canvas.getContext('2d');this.resize();this.refresh();});
  }
  update(mode:number,quality:number,reduced:boolean,blocked:boolean) {
    this.mode=mode;this.quality=quality;this.reduced=reduced;this.blocked=blocked;
    this.resize();this.refresh();
  }
  private resize() {
    const bounds=this.canvas.getBoundingClientRect();
    const max=this.quality===2?1280:960;
    const scale=Math.min(1,max/Math.max(1,bounds.width), (this.quality===2?720:540)/Math.max(1,bounds.height));
    const width=Math.max(1,Math.round(bounds.width*scale)),height=Math.max(1,Math.round(bounds.height*scale));
    if(this.canvas.width!==width||this.canvas.height!==height) {this.canvas.width=width;this.canvas.height=height;}
  }
  private refresh() {
    cancelAnimationFrame(this.frame);clearTimeout(this.heartbeat);this.frame=0;this.heartbeat=0;
    const visible=document.visibilityState==='visible'&&document.hasFocus();
    const animated=!!this.context&&!this.lost&&this.mode===1&&this.quality>0&&
        !this.reduced&&!this.media.matches&&!this.contrast.matches&&!this.blocked;
    this.canvas.dataset['state']=!this.context||this.lost?'fallback':!visible?'paused':animated?'running':'still';
    this.status.textContent=!visible?'Paused while this page is inactive.':animated?
        `Crimson Current · ${this.quality===2?'Expressive':'Balanced'}`:'Still · decorative motion paused';
    if(!visible) {return;}
    this.tick();this.draw(0);
    if(animated) {this.frame=requestAnimationFrame(t=>this.animate(t));}
    else {this.heartbeat=window.setTimeout(()=>this.tickStill(),1000);}
  }
  private tickStill() {
    if(document.visibilityState!=='visible'||!document.hasFocus()) {this.refresh();return;}
    this.tick();this.heartbeat=window.setTimeout(()=>this.tickStill(),1000);
  }
  private animate(time:number) {
    if(document.visibilityState!=='visible'||!document.hasFocus()) {this.refresh();return;}
    if(time-this.lastTick>=1000) {this.tick();this.lastTick=time;}
    if(time-this.lastDraw>=1000/(this.quality===2?30:20)) {this.draw(time*.00012);this.lastDraw=time;}
    this.frame=requestAnimationFrame(t=>this.animate(t));
  }
  private draw(time:number) {
    const c=this.context;if(!c||this.lost) {return;}
    const w=this.canvas.width,h=this.canvas.height;c.clearRect(0,0,w,h);
    if(this.contrast.matches) {return;}
    c.globalCompositeOperation='screen';
    const styles=getComputedStyle(document.documentElement);
    const primary=styles.getPropertyValue('--flow-primary').trim()||'#e53950';
    const interaction=styles.getPropertyValue('--flow-interaction').trim()||'#ff536a';
    for(let ribbon=0;ribbon<4;ribbon++) {
      const path=new Path2D();
      for(let i=0;i<=36;i++) {
        const u=i/36,x=u*w;
        const y=h*(.82-u*.58+Math.sin(u*5.2+time+ribbon*.4)*.16+ribbon*.075);
        if(i===0) {path.moveTo(x,y);} else {path.lineTo(x,y);}
      }
      const gradient=c.createLinearGradient(0,h,w,0);
      gradient.addColorStop(0,'rgba(80,8,33,0)');gradient.addColorStop(.45,primary+'42');
      gradient.addColorStop(.8,interaction+'94');gradient.addColorStop(1,'rgba(84,8,30,0)');
      c.strokeStyle=gradient;c.lineWidth=24+ribbon*9;c.lineCap='round';c.globalAlpha=.16;c.stroke(path);
      c.lineWidth=3+ribbon;c.globalAlpha=.35;c.stroke(path);
      c.lineWidth=.8;c.globalAlpha=.65;c.stroke(path);
    }
    c.globalAlpha=1;c.globalCompositeOperation='source-over';
  }
}
