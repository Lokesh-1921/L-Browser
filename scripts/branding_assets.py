"""Reproducible original icon inputs using Apple's local image tools."""
import json
import shutil
from pathlib import Path

from browser import REPO, run


def apply_icons(src, work):
    artwork = REPO / "assets/identity"
    run(["xcrun", "swift", str(REPO / "scripts/render_icon.swift"), str(artwork / "png"),
         str(REPO / "config/product.json")], REPO)
    stage = work / "branding-assets"
    stage.mkdir(exist_ok=True)
    iconset = stage / "app.iconset"
    iconset.mkdir(exist_ok=True)
    catalog = artwork / "Assets.xcassets"
    appicon = catalog / "AppIcon.appiconset"
    appicon.mkdir(parents=True, exist_ok=True)
    info = {"info": {"author": "Project L Browser", "version": 1}}
    (catalog / "Contents.json").write_text(json.dumps(info, indent=2) + "\n")
    images = []
    for points in (16, 32, 128, 256, 512):
        for scale in (1, 2):
            pixels = points * scale
            filename = f"icon_{pixels}.png"
            shutil.copy2(artwork / "png" / filename, appicon / filename)
            suffix = "@2x" if scale == 2 else ""
            shutil.copy2(artwork / "png" / filename, iconset / f"icon_{points}x{points}{suffix}.png")
            images.append({"filename": filename, "idiom": "mac", "scale": f"{scale}x", "size": f"{points}x{points}"})
    (appicon / "Contents.json").write_text(json.dumps({**info, "images": images}, indent=2) + "\n")
    compiled = stage / "compiled"
    compiled.mkdir(exist_ok=True)
    run(["xcrun", "actool", "--platform", "macosx", "--minimum-deployment-target", "13.0",
         "--app-icon", "AppIcon", "--output-partial-info-plist", str(stage / "icon-info.plist"),
         "--compile", str(compiled), str(catalog)], REPO)
    run(["iconutil", "-c", "icns", "-o", str(stage / "app.icns"), str(iconset)], REPO)
    replacements = {}
    theme = "chrome/app/theme"
    for filename in ("app.icns", "Assets.car"):
        replacements[f"{theme}/chromium/mac/{filename}"] = (stage if filename == "app.icns" else compiled) / filename
    for size in (16, 24, 64, 128, 256):
        replacements[f"{theme}/chromium/product_logo_{size}.png"] = artwork / f"png/icon_{size}.png"
    for name in ("product_logo.svg", "product_logo_animation.svg"):
        replacements[f"{theme}/chromium/{name}"] = artwork / "product_logo.svg"
    replacements[f"{theme}/chromium/product_logo_22_mono.png"] = artwork / "png/mono_22.png"
    for scale in (1, 2):
        for suffix in ("", "_white"):
            replacements[f"components/resources/default_{100 * scale}_percent/chromium/product_logo{suffix}.png"] = artwork / f"png/wordmark_{scale}{suffix}.png"
        folder = f"{theme}/default_{100 * scale}_percent/chromium"
        for size in (16, 32):
            replacements[f"{folder}/product_logo_{size}.png"] = artwork / f"png/icon_{size * scale}.png"
        for suffix in ("", "_white"):
            replacements[f"{folder}/product_logo_name_22{suffix}.png"] = artwork / f"png/wordmark_{scale}{suffix}.png"
    for relative, generated in replacements.items():
        destination = src / relative
        if not destination.is_file():
            raise ValueError(f"Upstream icon slot changed; inspect before adapting: {relative}")
        shutil.copyfile(generated, destination)
    return sorted(replacements)
