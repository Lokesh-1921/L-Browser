# Build resources and Mac-controlled setup

Checked **2026-10-19**. No server has been ordered, accessed, or charged.

## Supported host and practical sizing

Chromium's official Android instructions require x86-64 Linux, at least 8 GB RAM,
and 100 GB free disk; they recommend more than 16 GB RAM. Mac Android builds are
unsupported. [Official Android requirements](https://chromium.googlesource.com/chromium/src/+/main/docs/android_build_instructions.md).
The Linux guide identifies Ubuntu 22.04 as its build infrastructure environment.
[Linux guide](https://chromium.googlesource.com/chromium/src/+/main/docs/linux/build_instructions.md).

Our practical recommendation: **Ubuntu 22.04 x86-64, 8–16 CPU cores/vCPUs,
32–64 GiB RAM, and a 1 TB SSD/NVMe volume with at least 350 GiB free before
bootstrap**. Prefer 64 GiB when affordable. A 500 GB disk can work for one lean
checkout/output if enough is free, but multiple outputs, symbols and upgrades grow.
Keep 80 GiB free before rebuilds; these script thresholds are project policy,
not official minimums. Budget additional space for logs, symbols and release archives.

Expect tens of GB of initial network transfer, potentially over 100 GB across
dependencies, toolchains, retries and updates; exact transfer has not been measured.
Allow an unmetered connection and an overnight window. First builds can take hours
on modest machines; no timing promise is made. Start with eight build jobs on
32 GiB RAM and lower the job count if memory pressure appears. Don't solve OOM
by disabling security or correctness checks. Persistent disks avoid repeated downloads.

Native Linux x86-64 bare metal or an x86-64 cloud VM is the intended route.
Linux ARM on this M4, x86 emulation/QEMU/Rosetta, and `linux/amd64` containers on
Apple Silicon are experimental approaches, unsuitable as the supported build plan.
Docker on an existing x86-64 Linux host can be useful but adds no value for our
first build. Android Studio/Gradle on the Mac is not a substitute for Chromium's build.

## Costs before choosing a provider

Cheapest first choice: borrow/use an existing suitable x86-64 Linux workstation;
software is free, electricity/storage/network are still costs. Used hardware and
provider checkout quotes need local comparison before purchase.

One concrete cloud reference: DigitalOcean's published regular CPU-optimized plan
lists **16 vCPU, 32 GiB RAM, 200 GiB disk at US$0.50/hour, US$336/month cap**.
Its included disk is too small for our bootstrap policy, so additional fast storage
is necessary. Twenty allocated hours is **US$10 compute alone**; storage, snapshots,
taxes, backup and transfer overages are extra. Powered-off resources can still
incur charges: inspect deletion/volume retention rules and set account billing alerts.
This is a reference cost, not a purchase recommendation or fixed quote.
[Official pricing](https://www.digitalocean.com/pricing/droplets).

An alternative dedicated-server class is Hetzner AX42: Ryzen 7 PRO 8700GE,
64 GB RAM, 2×512 GB NVMe. Its retrieved page did not expose a reliable monetary
quote; get a checkout quote including setup, region and tax before considering it.
Mirroring those drives provides about one drive's capacity, not 1 TB usable.
[Official specification](https://www.hetzner.com/dedicated-rootserver/ax42/).

No paid remote compiler/cache is configured. Generic free CI quotas are not our
primary Chromium builder. Website hosting/domain, service APIs, Play's US$25
registration, and later Apple distribution are separate costs; no purchase now.

## Exact next setup steps

First obtain access to the recommended Linux machine; do not buy one blindly.
On that machine's provider console or local terminal, inspect:

```sh
uname -m
cat /etc/os-release
free -h
df -h "$HOME"
```

Required architecture output: `x86_64`. Verify actual checkout filesystem capacity,
not advertised disk size. Do not format a disk that already contains work. Configure
SSH key login through the provider's documented process, as a normal user with sudo
for package installation. Never post private SSH keys or passwords in this chat.

**Mac Terminal**, save your destination for this shell session:

```sh
cd /Users/human/Downloads/HumanBP
read 'project_l_ssh?Linux SSH destination (user@hostname): '
ssh "$project_l_ssh"
```

On first SSH connection, verify the host-key fingerprint through the provider
console before accepting. Never set `StrictHostKeyChecking=no`. In the **Linux
SSH session**, once you've reviewed the host and storage:

```sh
sudo apt-get update
sudo apt-get install git python3 curl lsb-release sudo file tmux rsync
mkdir -p "$HOME/project-l-control"
exit
```

Back in the **same Mac Terminal** shell:

```sh
rsync -av --exclude='.git/' --exclude='__pycache__/' --exclude='artifacts/' --exclude='reports/local/' ./ "$project_l_ssh:project-l-control/"
ssh "$project_l_ssh" 'cd "$HOME/project-l-control" && python3 scripts/preflight.py --mode bootstrap --path "$HOME/project-l-work"'
```

This copies only the small control project, not Chromium. Share the preflight output
so we can verify architecture, RAM and free storage before the first huge download.
Then follow [BUILD.md](BUILD.md). Use SSH only for build control and file transfer;
keep ADB on the Mac, bound to its normal local interface. Do not expose port 5037
or use root on the phone. No device rooting or bootloader unlocking is required.
