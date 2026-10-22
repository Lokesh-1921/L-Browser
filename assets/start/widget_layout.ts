// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Geometry and bounded editing history only. The native appearance prefs own state.
export const widgetIds=['clock','timer','notebook'] as const;
export type WidgetId=typeof widgetIds[number];
export const widgetElement=(id:WidgetId)=>id==='timer'?'focus-timer':id==='notebook'?'notebook-widget':'clock';
export const widgetName=(id:WidgetId)=>id==='clock'?'Clock':id==='timer'?'Timer':'Notebook';
export interface WidgetLayout {
  clockX:number;clockY:number;clockWidth:number;clockHeight:number;
  timerX:number;timerY:number;timerWidth:number;timerHeight:number;widgetLayoutLocked:boolean;
  notebookX:number;notebookY:number;notebookWidth:number;notebookHeight:number;
}
export const layoutDefaults:WidgetLayout={clockX:0,clockY:0,clockWidth:312,clockHeight:264,
  timerX:1000,timerY:0,timerWidth:264,timerHeight:288,widgetLayoutLocked:false,
  notebookX:500,notebookY:1000,notebookWidth:336,notebookHeight:312};
export const layoutKeys=Object.keys(layoutDefaults) as (keyof WidgetLayout)[];
export function pickLayout(v:WidgetLayout):WidgetLayout {return Object.fromEntries(layoutKeys.map(k=>[k,v[k]])) as unknown as WidgetLayout;}
export function validLayout(v:WidgetLayout):boolean {
  return typeof v.widgetLayoutLocked==='boolean'&&widgetIds.every(id=>
    ['X','Y'].every(s=>{const n=v[`${id}${s}` as keyof WidgetLayout];return Number.isInteger(n)&&Number(n)>=0&&Number(n)<=1000;})&&
    Number.isInteger(v[`${id}Width`])&&v[`${id}Width`]>=264&&v[`${id}Width`] <=480&&
    Number.isInteger(v[`${id}Height`])&&v[`${id}Height`] >=(id==='clock'?240:id==='timer'?288:264)&&v[`${id}Height`] <=456);
}
export interface Rect {x:number;y:number;width:number;height:number;}
const clamp=(v:number,max:number)=>Math.max(0,Math.min(Math.max(0,max),v));
export const overlaps=(a:Rect,b:Rect,gap=16)=>a.x<b.x+b.width+gap&&a.x+a.width+gap>b.x&&a.y<b.y+b.height+gap&&a.y+a.height+gap>b.y;
export function layoutWidgets(v:WidgetLayout,width:number,baseHeight:number,visible:WidgetId[],priority:WidgetId='clock',minimums:Partial<Record<WidgetId,number>>={},edited?:WidgetId) {
  width=Math.max(1,width);let height=Math.max(1,baseHeight,...visible.map(id=>Math.max(v[`${id}Height`],minimums[id]||0)));
  const rects:Partial<Record<WidgetId,Rect>>={};
  const order=[priority,...widgetIds.filter(id=>id!==priority)].filter(id=>visible.includes(id)&&id!==edited);
  if(edited&&visible.includes(edited)){order.push(edited);}
  for(const id of order) {
    const w=Math.min(width,v[`${id}Width`]),h=Math.max(v[`${id}Height`],minimums[id]||0);
    const r:Rect={x:(width-w)*v[`${id}X`]/1000,y:(height-h)*v[`${id}Y`]/1000,width:w,height:h};
    const placed=Object.values(rects);
    if(placed.some(other=>overlaps(r,other))) {
      const options=placed.flatMap(other=>[{...r,x:other.x+other.width+16},{...r,x:other.x-r.width-16},
        {...r,y:other.y+other.height+16},{...r,y:other.y-r.height-16}])
        .filter(p=>p.x>=0&&p.x+p.width<=width&&p.y>=0&&p.y+p.height<=height&&!placed.some(other=>overlaps(p,other)));
      options.sort((a,b)=>Math.hypot(a.x-r.x,a.y-r.y)-Math.hypot(b.x-r.x,b.y-r.y));
      if(options[0]) {Object.assign(r,options[0]);}
      else {r.x=clamp(r.x,width-r.width);r.y=Math.max(...placed.map(p=>p.y+p.height))+16;height=Math.max(height,r.y+r.height);}
    }
    rects[id]=r;
  }
  return {rects,height};
}
export function changeWidget(v:WidgetLayout,id:WidgetId,kind:'move'|'resize',dx:number,dy:number,width:number,height:number,visible:WidgetId[]):WidgetLayout {
  if(v.widgetLayoutLocked||!Number.isFinite(dx)||!Number.isFinite(dy)) {return pickLayout(v);}
  const next=pickLayout(v),before=layoutWidgets(v,width,height,visible).rects[id];if(!before){return next;}
  const snap=(n:number)=>Math.round(n/24)*24;
  if(kind==='resize') {
    next[`${id}Width`]=clamp(snap(v[`${id}Width`]+dx)-264,216)+264;
    const min=id==='clock'?240:id==='timer'?288:264;
    next[`${id}Height`]=clamp(snap(v[`${id}Height`]+dy)-min,456-min)+min;
  } else {
    next[`${id}X`]=Math.round(clamp(snap(before.x+dx),width-before.width)/Math.max(1,width-before.width)*1000);
    next[`${id}Y`]=Math.round(clamp(snap(before.y+dy),height-before.height)/Math.max(1,height-before.height)*1000);
  }
  // During an edit the other widget keeps priority. Responsive fallback never
  // mutates saved preferences; edits persist the resolved target position.
  const resolved=layoutWidgets(next,width,height,visible,'clock',{},id);const r=resolved.rects[id]!;
  next[`${id}X`]=Math.round(r.x/Math.max(1,width-r.width)*1000);
  next[`${id}Y`]=Math.round(r.y/Math.max(1,resolved.height-r.height)*1000);
  return next;
}
export class LayoutHistory {
  private values:WidgetLayout[]=[];private cursor=0;
  begin(value:WidgetLayout){this.values=[pickLayout(value)];this.cursor=0;}
  get canUndo(){return this.cursor>0;}get canRedo(){return this.cursor<this.values.length-1;}
  push(value:WidgetLayout){if(!validLayout(value)){throw Error('Invalid widget layout');}
    if(JSON.stringify(this.values[this.cursor])===JSON.stringify(pickLayout(value))){return;}
    this.values=this.values.slice(0,this.cursor+1);this.values.push(pickLayout(value));
    if(this.values.length>51){this.values.shift();}this.cursor=this.values.length-1;}
  undo(){if(this.canUndo){--this.cursor;}return pickLayout(this.values[this.cursor]!);}
  redo(){if(this.canRedo){++this.cursor;}return pickLayout(this.values[this.cursor]!);}
}
