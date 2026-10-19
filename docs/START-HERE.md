# Start here: Android development from an M4 Mac

Checked 19 October 2026. Android is still the first release target; no platform
change or experimental VM setup has been selected.

## Can this Mac compile the browser?

**A macOS Chromium browser: yes, through Chromium's native Mac build process.**
Apple Silicon is supported; Xcode and sufficient build storage are needed. That
produces a Mac app, not the Android APK for the Samsung phone. Starting there
would change our milestone order and would not remove the later Android build
requirement. [Official Mac instructions](https://chromium.googlesource.com/chromium/src/+/main/docs/mac_build_instructions.md).

**The Android Chromium APK: there is no supported native macOS build route.**
The official Android host is x86-64 Linux. This is a host/toolchain requirement,
not a judgment that the M4 is a weak processor. A phone's arm64 output architecture
and the computer's build-host architecture are different requirements.
[Official Android instructions](https://chromium.googlesource.com/chromium/src/+/main/docs/android_build_instructions.md).

Android Studio supports ordinary Android development on Macs, but it does not
replace the full Chromium build system or remove its host requirement.
[Android Studio installation](https://developer.android.com/studio/install).
Xcode serves the native macOS target. Neither is a one-click Android Chromium
compiler. Do not install large SDK/emulator packages solely to solve this blocker.

Docker on M4 does not automatically provide a supported x86-64 Linux machine.
UTM/QEMU can emulate another CPU architecture, but a Chromium build inside it would
be an experimental setup we have not validated. My recommendation for this
16 GiB Mac is to avoid full emulation as the product's build pipeline: macOS and
the guest compete for memory, and CPU translation adds overhead. No build-time
estimate or guarantee is available. An external SSD would add storage, not solve
the host/toolchain requirement. [Docker VMM documentation](https://docs.docker.com/desktop/features/vmm/),
[UTM architecture settings](https://docs.getutm.app/settings-qemu/system/).

## Do these steps now

1. Open **Terminal** on the Mac: press Command+Space, type Terminal, press Return.
   ADB, Git and Python are already installed; no installation is needed for this step.
2. On the S25 Ultra, open **Settings → About phone → Software information**.
   Tap **Build number** seven times and enter the phone PIN if requested.
   Return to Settings, open **Developer options**, enable **USB debugging**.
3. Connect the phone directly to the Mac with a USB cable that carries data.
   Unlock the phone and approve the USB-debugging RSA prompt for this Mac.
4. In Mac Terminal paste:

   ```sh
   cd /Users/human/Downloads/HumanBP
   python3 scripts/device_probe.py
   ```

   This reads the model, Android version, ABI and page size. It installs nothing.
   A ready phone should produce JSON containing `arm64_baseline_compatible: true`.
   The `browser_installed_or_launched: false` field is expected at this stage.
   If it says zero devices, check the cable, unlocked screen and debugging prompt.
   Do not disable Play Protect, APK verification or device protections to fix it.
   Share this probe output rather than device serials or full personal logs.
5. Arrange access to a build machine. First try a borrowed/spare **Intel or AMD
   x86-64 computer running Ubuntu Linux**. Our practical target is 32–64 GiB RAM
   and a 1 TB SSD, with at least 350 GiB free before download. These are recommended
   project resources, not Chromium's official minimum. A borrowed machine may
   avoid rental fees; get its owner's permission before OS changes or large downloads.
   Do not erase an existing operating system to follow this guide.
6. If borrowing is unavailable, set a maximum rental budget before choosing a
   cloud server. No purchase is required now. A remote server is simply another
   computer reached from Mac Terminal using SSH; code editing and phone testing
   can remain on the Mac. See [costs and Linux setup](INFRASTRUCTURE.md).

## Once a Linux machine is available

Follow [INFRASTRUCTURE.md](INFRASTRUCTURE.md) to inspect its architecture/RAM/disk,
copy this small control project and run the Linux preflight. Stop before the large
download if the machine fails the checks. We then follow [BUILD.md](BUILD.md):
fetch pinned clean source → build development APK on Linux → transfer APK to Mac
→ install on phone → verify actual browsing/version → begin native branding patches.

Do not run the Linux bootstrap command on the Mac. Do not download the Chromium
source yet. If you choose to develop the Mac desktop version first instead, make
that decision explicitly; it is a different output and does not produce an Android
release. We would inspect Xcode/storage and establish a separate Mac baseline first.

## Current result

The Mac control project works. The phone probe currently reports zero devices.
No Linux build, VM experiment, Mac desktop build, APK installation or browser
launch has run. The next immediate action is step 2–4 above; the next compilation
decision is access to a borrowed machine or an explicitly budgeted rental.
