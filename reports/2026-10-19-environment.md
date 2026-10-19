# Environment inspection — 2026-10-19

Initial directory: `/Users/human/Downloads/HumanBP`, empty including hidden files.
No Git repository and no unrelated work to preserve in the directory. Checked
ancestor AGENTS.md locations; none found. New repository instructions were created
for subsequent work. No Chromium source/toolchain checkout was performed.

| Observation | Measured result |
|---|---|
| Host | macOS 27.0.1, Darwin arm64, 10 logical CPUs |
| RAM | 17,179,869,184 bytes = 16 GiB |
| Data volume | About 264–271 GiB available across observations; dynamic free space |
| Git | 2.54.0 Apple Git-157 |
| Python | 3.14.3 through pyenv; control scripts only, Chromium will use its managed tools |
| Node / npm | v26.0.0 / 11.12.1; not used as a browser framework |
| Java | OpenJDK 17.0.18; not substituted for Chromium's toolchain |
| ADB | 1.0.41, platform-tools 37.0.1-15733141 |
| Apple tools | Command Line Tools selected; full Xcode.app not found at standard path |
| Android Studio | Not found at standard /Applications path |
| GN/autoninja/gclient/fetch/ninja | Not found on PATH |
| Docker / sdkmanager | Not found on PATH |
| Phone | `adb devices -l` returned no attached devices |
| Linux builder | Lokesh confirmed none available; no SSH connection attempted |

ADB's local daemon started during device inspection. No app was installed or
launched, no device settings changed, and no ADB network service exposed.

Mac is suitable for editing, SSH control, artifact inspection and USB testing.
It is not a supported Android Chromium compilation host. Practical builder target:
x86-64 Linux with 32–64 GiB RAM, 1 TB SSD and at least 350 GiB free before bootstrap.
No spending or publishing was performed. Official-source access was small HTTPS
metadata/document retrieval, not a large source fetch.
