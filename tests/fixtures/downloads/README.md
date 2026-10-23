# Deterministic download recovery fixture

From the project root, run:

```sh
python3 tests/fixtures/downloads/serve.py
```

Open `http://127.0.0.1:53445/` in an owned disposable L Browser profile. The
loopback server serves fixed resources only, rejects foreign Host headers, emits
no request logs/CORS, and never reads user files or credentials. Every attachment
is the same artificial 8 MiB text body, generated in memory. Each complete transfer
uses 8 MiB of disk; preserve it in a dedicated local fixture folder outside Git.
No file needs to be executed or opened. Do not disable download protections.

The stream is paced at approximately 512 KiB/s; this is a test-server behavior,
not a browser bandwidth-control feature. The interruption link closes its first
full response after 512 KiB, advertising the full length. Later requests complete.
The server supports single byte ranges and stable ETag/Last-Modified validators;
invalid/multiple ranges fail, mismatching If-Range returns the whole file. HEAD
never starts the interruption. `/fixture-state` exposes bounded counters and a
fixed content hash, never request headers, cookies or filesystem paths.

1. Start Interrupted download. Observe actual native Downloads status and any
   automatic retry. Pause through More actions, confirm Paused, then Resume.
   Inspect the completed file's actual SHA-256; a progress label is insufficient.
2. Start Cancel download. Cancel while transferring. Confirm Canceled and that
   neither the completed file nor its `.crdownload` remains. Preserve other files.
3. Search download history for interrupted. Only that matching entry should remain.
   Show in Finder must reveal/select the fixture file without opening it.
4. In a private window, download Complete through its native save dialog into the
   dedicated folder. Confirm its Incognito marker. Close all private windows:
   its entry must not appear in normal history or a fresh private session, while
   the actual downloaded file remains. Private Downloads may show normal entries;
   do not mistake that for persisted private history.
5. Quit the entire owned browser normally and verify process exit. Relaunch the
   same owned root: completed/canceled normal history should persist, private
   entry should remain absent. Restore any changed disposable download preference.
6. Compare `/fixture-state` with the file hash. A successful retry from byte zero
   is recovery, **not** proof of byte-range resumption. Record the observed request
   mode. Stop the server with Ctrl+C and preserve the owned profile/files locally.

Automated fixture checks:

```sh
python3 -m unittest discover -s tests -p test_download_fixture.py -v
```

Seven tests verify the server, including truncation plus exact Range reconstruction;
they do not establish browser behavior. In the23October155 runtime check Chromium
restarted from zero after the injected length mismatch. Pause/resume and correct
final bytes passed, but browser Range continuation remains unverified. Also open:
network loss/reconnect, restart during transfer, changed-server validators, disk
errors, dangerous files, HTTPS redirects and the ported156 browser. Presence of a
quarantine attribute is not a full Gatekeeper or dangerous-download qualification.
