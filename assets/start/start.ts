// Portions Copyright 2021 The Chromium Authors. BSD-style license in LICENSE.
// Copyright 2026 Lokesh. Original contributions: all rights reserved.
import 'chrome://resources/cr_components/most_visited/most_visited.js';
import {assert} from 'chrome://resources/js/assert.js';
import {skColorToRgba} from 'chrome://resources/js/color_utils.js';
import type {Appearance} from './appearance_schema.js';
import {parseAppearance} from './appearance_schema.js';
import {BrowserProxy} from './browser_proxy.js';

const {callbackRouter, handler} = BrowserProxy.getInstance();
function element<T extends HTMLElement>(id: string): T {
  const value = document.getElementById(id);
  assert(value);
  return value as T;
}
const studio = element<HTMLDialogElement>('studio');
const query = element<HTMLInputElement>('query');
let current: Appearance;
let original: Appearance|null = null;
const wallpaperKey = 'l-browser-start-wallpaper-v1';
let wallpaper: string|null = null;
let originalWallpaper: string|null = null;
let previewQueue = Promise.resolve();
let studioOpening = false;
function announce(text: string) { element('studio-message').textContent = text; }
function displayWallpaper(value: string|null) {
  if (value && (value.length > 2900000 ||
      !/^data:image\/(png|jpeg|webp);base64,[A-Za-z0-9+/=]+$/.test(value))) {
    value = null;
  }
  wallpaper = value;
  element('wallpaper').style.backgroundImage = value ? `url("${value}")` : 'none';
}
try { displayWallpaper(localStorage.getItem(wallpaperKey)); } catch {}
function saveWallpaper() {
  try {
    if (wallpaper) { localStorage.setItem(wallpaperKey, wallpaper); }
    else { localStorage.removeItem(wallpaperKey); }
  } catch { announce('Wallpaper storage is unavailable. Appearance preferences are still saved.'); }
}
function render(state: Appearance) {
  current = {...state};
  document.querySelectorAll<HTMLInputElement>('input[name=scheme]').forEach(input => {
    input.checked = Number(input.value) === state.colorScheme;
  });
  element<HTMLInputElement>('accent').value = state.accentColor || '#575dc5';
  element<HTMLInputElement>('width').value = String(state.sidebarWidth);
  element<HTMLOutputElement>('width-value').value = `${state.sidebarWidth} pt`;
  element<HTMLInputElement>('show-clock').checked = state.showClock;
  element<HTMLInputElement>('show-shortcuts').checked = state.showShortcuts;
  element('clock').hidden = !state.showClock;
  element('destinations').hidden = !state.showShortcuts;
  updateClock();
}
function preview(state: Appearance) {
  const valid = parseAppearance(JSON.stringify(state));
  render(valid);
  previewQueue = previewQueue.then(async () => {
    const result = await handler.setAppearance(valid);
    if (!result.accepted) { announce('Appearance values were refused. No changes were applied.'); }
  }).catch(() => announce('Appearance could not be saved. Try again.'));
  return previewQueue;
}
async function openStudio() {
  if (studio.open || studioOpening) { return; }
  studioOpening = true;
  try {
    const result = await handler.getAppearance();
    render(result.appearance);
    original = {...current};
    originalWallpaper = wallpaper;
    announce('');
    studio.showModal();
    element(['scheme-system', 'scheme-light', 'scheme-dark'][current.colorScheme]!).focus();
  } finally { studioOpening = false; }
}
function clearStudioRoute() {
  if (location.hash === '#appearance') {
    history.replaceState(null, '', location.pathname);
  }
}
window.addEventListener('hashchange', () => {
  if (location.hash === '#appearance') { void openStudio(); }
});
async function cancel() {
  if (original) { await preview(original); }
  displayWallpaper(originalWallpaper);
  studio.close();
  clearStudioRoute();
  element('customize').focus();
}
element('customize').addEventListener('click', openStudio);
element('cancel').addEventListener('click', cancel);
studio.addEventListener('cancel', event => { event.preventDefault(); void cancel(); });
element('apply').addEventListener('click', async () => {
  await previewQueue;
  saveWallpaper();
  studio.close();
  clearStudioRoute();
  element('customize').focus();
});
document.querySelectorAll<HTMLInputElement>('input[name=scheme]').forEach(input => {
  input.addEventListener('change', () => {
    if (input.checked) { void preview({...current, colorScheme: Number(input.value)}); }
  });
});
element('accent').addEventListener('change', () => void preview({...current,
  accentColor: element<HTMLInputElement>('accent').value}));
element('neutral').addEventListener('click', () => void preview({...current, accentColor: ''}));
element('width').addEventListener('input', () => void preview({...current,
  sidebarWidth: Number(element<HTMLInputElement>('width').value)}));
element('show-clock').addEventListener('change', () => void preview({...current,
  showClock: element<HTMLInputElement>('show-clock').checked}));
element('show-shortcuts').addEventListener('change', () => void preview({...current,
  showShortcuts: element<HTMLInputElement>('show-shortcuts').checked}));
element('reset').addEventListener('click', () => {
  displayWallpaper(null);
  void preview({version:1, colorScheme:0, accentColor:'', sidebarWidth:288,
    showClock:false, showShortcuts:true});
});
element('export').addEventListener('click', () => {
  const state = parseAppearance(JSON.stringify(current));
  const url = URL.createObjectURL(new Blob([JSON.stringify(state, null, 2) + '\n'],
      {type:'application/json'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'l-browser-appearance-v1.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  announce('Export contains appearance only. Wallpaper and browsing data are excluded.');
});
element('import').addEventListener('click', () => element<HTMLInputElement>('appearance-file').click());
element('appearance-file').addEventListener('change', async () => {
  const input = element<HTMLInputElement>('appearance-file');
  const file = input.files?.[0];
  input.value = '';
  if (!file) { return; }
  try {
    if (file.size > 65536) { throw new Error('Appearance files must be at most 64 KiB.'); }
    await preview(parseAppearance(await file.text()));
    announce('Imported appearance is previewed. Keep changes to accept it, or cancel.');
  } catch (error) { announce(error instanceof Error ? error.message : 'Invalid appearance file.'); }
});
element('wallpaper-choose').addEventListener('click', () => element<HTMLInputElement>('wallpaper-file').click());
element('wallpaper-clear').addEventListener('click', () => displayWallpaper(null));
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
    displayWallpaper(data);
    announce('Local wallpaper is previewed. Keep changes to save it.');
  } catch (error) { announce(error instanceof Error ? error.message : 'Invalid image.'); }
});
element('navigation').addEventListener('submit', async event => {
  event.preventDefault();
  const result = await handler.navigate(query.value);
  if (!result.accepted) {
    element('message').textContent = 'Enter a web address or search. Use the address bar for internal pages and other schemes.';
    query.focus();
  }
});
function updateClock() {
  if (element('clock').hidden) { return; }
  const now = new Date();
  element('clock').querySelector('strong')!.textContent =
      new Intl.DateTimeFormat(undefined,{hour:'numeric',minute:'2-digit'}).format(now);
  element('clock').querySelector('span')!.textContent =
      new Intl.DateTimeFormat(undefined,{weekday:'short',month:'short',day:'numeric'}).format(now);
}
updateClock();
setInterval(updateClock, 30000);
callbackRouter.setTheme.addListener(theme => {
  const html = document.documentElement;
  html.toggleAttribute('dark', theme.mostVisited.isDark);
  html.style.backgroundColor = theme.colorBackground;
  html.style.setProperty('--ink', skColorToRgba(theme.textColor));
  const tiles = document.querySelector('cr-most-visited');
  assert(tiles);
  tiles.theme = theme.mostVisited;
});
handler.updateTheme();
void handler.getAppearance().then(result => {
  render(result.appearance);
  if (location.hash === '#appearance') { void openStudio(); }
});
