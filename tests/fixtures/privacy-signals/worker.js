// Copyright 2026 Lokesh. Original contributions: all rights reserved.
onmessage=async()=>{try{const header=await(await fetch('/echo')).json();postMessage({api:navigator.globalPrivacyControl ?? 'unavailable',header});}catch(e){postMessage({error:e.message});}};
