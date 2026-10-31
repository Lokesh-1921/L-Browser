// Copyright 2026 Lokesh. Original contributions: all rights reserved.
// Tests the fixture protocol, not Chromium's GPC implementation.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

function fixture() {
  const html = fs.readFileSync(path.join(__dirname, 'frame.html'), 'utf8');
  const source = html.match(/<script>([\s\S]*?)<\/script>/)[1]
      .replace('NAVIGATION_SIGNAL', 'null')
      .replace('PARENT_ORIGIN', JSON.stringify('http://127.0.0.1:53449'));
  let handler;
  let enabled = false;
  let failed = false;
  let requests = 0;
  const parent = {};
  vm.runInNewContext(source, {
    parent,
    // The receiving frame is cross-site; only the exact known parent may ask.
    location: {origin: 'http://localhost:53449'},
    navigator: {get globalPrivacyControl() { return enabled; }},
    addEventListener(type, callback) {
      assert.equal(type, 'message');
      handler = callback;
    },
    async fetch(url) {
      assert.equal(url, '/echo');
      requests++;
      if (failed) throw new Error('Synthetic request failure');
      return {async json() { return {secGPC: enabled ? '1' : null}; }};
    },
  });
  return {
    setEnabled(value) { enabled = value; },
    failRequests() { failed = true; },
    get requests() { return requests; },
    async check(overrides = {}) {
      const messages = [];
      let closed = false;
      const port = {
        postMessage(value) { messages.push(JSON.parse(JSON.stringify(value))); },
        close() { closed = true; },
      };
      await handler({origin: 'http://127.0.0.1:53449', source: parent,
                     data: 'check', ports: [port], ...overrides});
      return {messages, closed};
    },
  };
}

test('repeated checks observe fresh frame API and fetch state without reload', async () => {
  const frame = fixture();
  for (const enabled of [false, true, false]) {
    frame.setEnabled(enabled);
    const result = await frame.check();
    assert.deepEqual(result.messages, [{api: enabled, navigationHeader: null,
      header: {secGPC: enabled ? '1' : null}}]);
    assert.equal(result.closed, true);
  }
  assert.equal(frame.requests, 3);
});

test('unexpected sender, origin, command or missing port cannot initiate checks', async () => {
  const frame = fixture();
  for (const overrides of [{origin: 'https://example.com'},
                           {origin: 'http://localhost:53449'}, {source: {}},
                           {data: 'other'}, {ports: []}]) {
    assert.deepEqual((await frame.check(overrides)).messages, []);
  }
  assert.equal(frame.requests, 0);
});

test('request failures are visible and release the reply port', async () => {
  const frame = fixture();
  frame.failRequests();
  const result = await frame.check();
  assert.deepEqual(result.messages, [{error: 'Synthetic request failure'}]);
  assert.equal(result.closed, true);
});
