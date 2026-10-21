// Copyright 2026 Lokesh. Original contributions: all rights reserved.
export interface TimerState {version:number;minutes:number;remaining:number;deadline:number;}
export const timerDefaults:TimerState={version:1,minutes:25,remaining:1500000,deadline:0};
export function parseTimer(text:string,now=Date.now()):TimerState {
  if(text.length>1024) {throw Error('Timer data too large');}
  const d:unknown=JSON.parse(text);
  if(!d||typeof d!=='object'||Array.isArray(d)) {throw Error('Invalid timer');}
  const v=d as Record<string,unknown>;
  if(Object.keys(v).length!==4||v['version']!==1||!Number.isInteger(v['minutes'])||
      (v['minutes'] as number)<1||(v['minutes'] as number)>90||
      !Number.isFinite(v['remaining'])||(v['remaining'] as number)<0||(v['remaining'] as number)>5400000||
      !Number.isFinite(v['deadline'])||(v['deadline'] as number)<0||(v['deadline'] as number)>now+5400000) {
    throw Error('Invalid timer');
  }
  return v as unknown as TimerState;
}
export class FocusTimer {
  private value={...timerDefaults};
  private key='l-browser-focus-timer-v1';
  private input:HTMLInputElement;
  private toggle:HTMLButtonElement;
  private output:HTMLElement;
  private message:HTMLElement;
  constructor(root:HTMLElement) {
    this.input=root.querySelector<HTMLInputElement>('#timer-minutes')!;
    this.toggle=root.querySelector<HTMLButtonElement>('#timer-toggle')!;
    this.output=root.querySelector('#timer-value')!;this.message=root.querySelector('#timer-message')!;
    const load=()=>{try {const raw=localStorage.getItem(this.key);if(raw) {this.value=parseTimer(raw);}}catch {this.value={...timerDefaults};}this.render();};
    load();window.addEventListener('storage',e=>{if(e.key===this.key) {load();}});
    this.toggle.addEventListener('click',()=>{
      if(this.value.deadline) {this.value.remaining=Math.max(0,this.value.deadline-Date.now());this.value.deadline=0;}
      else {if(this.value.remaining<=0) {this.value.remaining=this.value.minutes*60000;}this.value.deadline=Date.now()+this.value.remaining;}
      this.save();this.render();
    });
    root.querySelector('#timer-reset')!.addEventListener('click',()=>{
      this.value.remaining=this.value.minutes*60000;this.value.deadline=0;this.save();this.render();
    });
    this.input.addEventListener('change',()=>{
      const minutes=Number(this.input.value);
      if(!Number.isInteger(minutes)||minutes<1||minutes>90) {this.message.textContent='Choose 1–90 minutes.';this.input.value=String(this.value.minutes);return;}
      this.value={version:1,minutes,remaining:minutes*60000,deadline:0};this.save();this.render();
    });
  }
  private save() {
    try {localStorage.setItem(this.key,JSON.stringify(this.value));this.message.textContent='';}
    catch {this.message.textContent='Timer works in this tab; local storage is unavailable.';}
  }
  render() {
    let remaining=this.value.deadline?Math.max(0,this.value.deadline-Date.now()):this.value.remaining;
    if(this.value.deadline&&remaining===0) {this.value.remaining=0;this.value.deadline=0;this.save();this.message.textContent='Focus complete. Take a breath.';}
    remaining=Math.ceil(remaining/1000);
    this.output.textContent=`${String(Math.floor(remaining/60)).padStart(2,'0')}:${String(remaining%60).padStart(2,'0')}`;
    this.toggle.textContent=this.value.deadline?'Pause':'Start focus';
    if(document.activeElement!==this.input) {this.input.value=String(this.value.minutes);}
  }
}
