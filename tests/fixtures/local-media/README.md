# Local media verification

Use generated, non-personal files in an ignored directory. Do not commit imported
media or profile databases. The browser does not require FFmpeg; it is an optional
fixture-generation tool already installed on the development machine.

From the project root on macOS, if `ffmpeg` is available:

```sh
mkdir -p reports/local/video
ffmpeg -hide_banner -loglevel error -f lavfi -i 'testsrc2=size=640x360:rate=20:duration=8' -an -c:v libvpx -b:v 550k reports/local/video/fixture-vp8.webm
ffmpeg -hide_banner -loglevel error -f lavfi -i 'testsrc2=size=320x180:rate=15:duration=3' -an -c:v libvpx-vp9 -b:v 200k reports/local/video/fixture-vp9.webm
```

Launch the tested development application. In a normal test profile, open Customize
→ Wallpaper → Choose local WebM. Verify the displayed limits before selecting.

1. Import VP8; confirm preview, muted loop and real movement. Cancel, reopen and
   confirm no video was saved. Repeat and Apply.
2. Cmd+T/sidebar new tab must load the saved video. Switch to an ordinary webpage:
   the hidden video must pause; selecting it resumes. Native address-bar focus
   must not count as hiding. Minimize/restore and resize need separate checks.
3. Import VP9, change framing/playback, then Cancel: the prior VP8 and settings
   must return. Repeat an Apply and verify normal app restart persistence.
4. Pause must show a static poster. Performance Still and reduced motion override
   playback. Native OS accessibility qualification remains separate from mocks.
5. Try damaged/header-spoofed/oversized WebM and unsupported containers; the previous
   saved asset must remain. Reject over 32 MiB, 180 s, 1920 on either axis or
   2,073,600 pixels. Do not bypass decoder failures.
6. Remove + Cancel retains the asset. Remove + Apply clears the single stored slot;
   other open start pages update. Original source files remain untouched.
7. Private/guest start pages expose neither normal media nor Customize. A separate
   profile starts without the asset. Exported appearance JSON must contain only
   the v3 allowlist, no media/paths/identifiers/private widget data.
8. Read-only DevTools probes on the owned test page can inspect `video.paused`,
   `video.muted`, `video.loop`, `currentTime`, `canPlayType`, and visibility events.
   Distinguish these browser observations from the deterministic Node tests.

Run `node --experimental-strip-types tests/local_video_test.mts` for bounded input,
replacement/disposal and visibility/Still/reduced-motion/freeze/forced-color cases.
These do not simulate real decoding, IndexedDB quota failures or VoiceOver.
