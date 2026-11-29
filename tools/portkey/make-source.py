#!/usr/bin/env python3
"""Portkey: write the SideStore/AltStore source for one Portkey.ipa.

    make-source.py IPA --repo OWNER/NAME --tag TAG --out DIR

Reads the IPA's Info.plist files (version, build, bundle identifier, minimum OS,
*UsageDescription keys) and, on macOS, every bundle's entitlements through
`codesign -d --entitlements`, then writes DIR/portkey-source.json and prints
the version line ("VERSION BUILD") for the workflow. The source lists one
version, the IPA of the release TAG; SideStore offers an update when a newer
source names another version or build. Field names follow AltStore's
"Make a Source" (faq.altstore.io/developers/make-a-source): AltStore refuses an
app whose appPermissions do not match the IPA, so they are read from it.
"""
import argparse
import json
import os
import plistlib
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone

# AltStore: list every entitlement except these two.
SKIP_ENTITLEMENTS = {"application-identifier", "com.apple.developer.team-identifier"}


def entitlements(bundle):
    try:
        out = subprocess.run(["codesign", "-d", "--entitlements", "-", "--xml", bundle],
                             capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return set()
    if not out.strip():
        return set()
    return set(plistlib.loads(out).keys())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ipa")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(args.ipa) as z:
            z.extractall(tmp)
        payload = os.path.join(tmp, "Payload")
        apps = [d for d in os.listdir(payload) if d.endswith(".app")]
        if len(apps) != 1:
            sys.exit(f"expected one .app in Payload, found {apps}")
        app = os.path.join(payload, apps[0])
        bundles = [app]
        plugins = os.path.join(app, "PlugIns")
        if os.path.isdir(plugins):
            bundles += [os.path.join(plugins, p) for p in sorted(os.listdir(plugins)) if p.endswith(".appex")]

        with open(os.path.join(app, "Info.plist"), "rb") as f:
            info = plistlib.load(f)
        privacy, ents = {}, set()
        for b in bundles:
            with open(os.path.join(b, "Info.plist"), "rb") as f:
                p = plistlib.load(f)
            privacy.update({k: v for k, v in p.items() if k.endswith("UsageDescription")})
            ents |= entitlements(b)

    version = info["CFBundleShortVersionString"]
    build = info["CFBundleVersion"]
    base = f"https://github.com/{args.repo}/releases/download"
    source = {
        "name": "Portkey",
        "subtitle": "Old Windows games on iPad",
        "description": "Portkey, a fork of Madeira (Wine, FEX-Emu and DXMT), with profiles for the games it is made for.",
        "iconURL": f"{base}/source/portkey-icon.png",
        "website": f"https://github.com/{args.repo}",
        "tintColor": "#4A2A8C",
        "apps": [{
            "name": info.get("CFBundleDisplayName", "Portkey"),
            "bundleIdentifier": info["CFBundleIdentifier"],
            "developerName": args.repo.split("/")[0],
            "subtitle": "Old Windows games on iPad",
            "localizedDescription": "Runs 32- and 64-bit Windows games through Wine, FEX-Emu and DXMT. "
                                    "Needs JIT (built-in pairing) and, for large games, iRAM+.",
            "iconURL": f"{base}/source/portkey-icon.png",
            "tintColor": "#4A2A8C",
            "category": "games",
            "versions": [{
                "version": version,
                "buildVersion": build,
                "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "localizedDescription": f"Portkey {version} ({build}), release {args.tag}.",
                "downloadURL": f"{base}/{args.tag}/Portkey.ipa",
                "size": os.path.getsize(args.ipa),
                "minOSVersion": info.get("MinimumOSVersion", "18.0"),
            }],
            "appPermissions": {
                "entitlements": sorted(ents - SKIP_ENTITLEMENTS),
                "privacy": privacy,
            },
        }],
    }
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "portkey-source.json"), "w") as f:
        json.dump(source, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(version, build)


if __name__ == "__main__":
    main()
