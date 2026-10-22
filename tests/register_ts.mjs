// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Chromium compiles relative .js imports from TypeScript sources. Resolve only
// those local authoring modules for Node's source-level tests, without emitting JS.
import {registerHooks} from 'node:module';
registerHooks({resolve(specifier,context,nextResolve){
  try{return nextResolve(specifier,context);}catch(error){
    if(error.code==='ERR_MODULE_NOT_FOUND'&&specifier.startsWith('./')&&specifier.endsWith('.js')&&
        context.parentURL?.includes('/assets/start/')){return nextResolve(specifier.slice(0,-3)+'.ts',context);}
    throw error;
  }
}});
