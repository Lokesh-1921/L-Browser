// Copyright 2026 Lokesh. Original contributions: all rights reserved.
export interface Appearance {
  version: number;
  colorScheme: number;
  accentColor: string;
  sidebarWidth: number;
  showClock: boolean;
  showShortcuts: boolean;
}
const keys = ['version', 'colorScheme', 'accentColor', 'sidebarWidth',
              'showClock', 'showShortcuts'];

// Flat appearance-only schema. No URLs, paths, scripts or browser data.
export function parseAppearance(text: string): Appearance {
  if (new TextEncoder().encode(text).byteLength > 65536) {
    throw new Error('Appearance files must be at most 64 KiB.');
  }
  const value: unknown = JSON.parse(text);
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new Error('Expected an appearance object.');
  }
  const data = value as Record<string, unknown>;
  if (Object.keys(data).length !== keys.length ||
      !keys.every(key => Object.prototype.hasOwnProperty.call(data, key))) {
    throw new Error('Unknown or missing appearance fields.');
  }
  // JSON.parse normalizes escaped keys and accepts duplicates. This schema has
  // only scalar values, so each colon outside a string must identify one member.
  // A duplicate key therefore increases the count beyond the parsed key count.
  let quoted = false;
  let escaped = false;
  let members = 0;
  for (const c of text) {
    if (quoted) {
      if (escaped) { escaped = false; }
      else if (c === '\\') { escaped = true; }
      else if (c === '"') { quoted = false; }
    } else if (c === '"') { quoted = true; }
    else if (c === ':') { ++members; }
  }
  if (members !== keys.length || data['version'] !== 1 ||
      !Number.isInteger(data['colorScheme']) ||
      ![0, 1, 2].includes(data['colorScheme'] as number) ||
      typeof data['accentColor'] !== 'string' ||
      !/^(#[0-9a-fA-F]{6})?$/.test(data['accentColor']) ||
      !Number.isInteger(data['sidebarWidth']) ||
      (data['sidebarWidth'] as number) < 224 ||
      (data['sidebarWidth'] as number) > 400 ||
      typeof data['showClock'] !== 'boolean' ||
      typeof data['showShortcuts'] !== 'boolean') {
    throw new Error('Invalid, duplicate or unsupported appearance values.');
  }
  return data as unknown as Appearance;
}
