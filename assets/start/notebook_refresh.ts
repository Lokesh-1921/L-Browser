// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// A hidden/retired editor or a newer read/save must not accept an older result.
export class NotebookRefresh {
  private generation=0;
  invalidate(){++this.generation;}
  async run<T>(read:()=>Promise<T>,accept:(value:T)=>void,reject:(error:unknown)=>void){
    const generation=++this.generation;
    try{const value=await read();if(generation===this.generation){accept(value);}}
    catch(error){if(generation===this.generation){reject(error);}}
  }
}
