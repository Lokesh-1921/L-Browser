// Copyright 2026 Lokesh. Original contributions: all rights reserved.
export function contrast(a:number[],b:number[]):number {
  const luminance=(color:number[])=>color.reduce((sum,c,i)=>{
    const n=c/255;return sum+[.2126,.7152,.0722][i]!*(n<=.04045?n/12.92:((n+.055)/1.055)**2.4);
  },0);
  const [low,high]=[luminance(a),luminance(b)].sort((x,y)=>x-y);return (high!+.05)/(low!+.05);
}
export function resolveAccent(input:string,dark:boolean,crimson:boolean) {
  const background=crimson?(dark?[20,17,23]:[255,250,252]):(dark?[46,44,42]:[250,249,246]);
  let rgb=(/^#[a-f0-9]{6}$/i.test(input)?input:dark?'#b9a9ee':'#7462b8').slice(1).match(/../g)!.map(v=>parseInt(v,16));
  for(let i=0;i<32&&contrast(rgb,background)<4.5;++i){rgb=rgb.map(c=>Math.round(c*.9+(dark?255:0)*.1));}
  return {rgb,background,accent:`rgb(${rgb.join(' ')})`,onAccent:contrast(rgb,[0,0,0])>=contrast(rgb,[255,255,255])?'#000000':'#ffffff'};
}
