#!/usr/bin/env python3
"""Inject Omni-Station Mesa/DRM patches into ps4-switch-emu's build-mesa.sh."""
import pathlib
import sys


def main() -> int:
    path = pathlib.Path(sys.argv[1])
    txt = path.read_text()

    anchor1 = (
        '    git -C "$SRC/mesa" -c user.name=edenps4 -c user.email=edenps4@localhost '
        'commit -qam "PS4 Pro Hawaii workarounds (patches/mesa-ps4-pro-hawaii.patch)"\nfi'
    )
    insert1 = anchor1 + (
        '\n# Omni-Station GFX7 Liverpool misaligned typed vertex fetch fix.\n'
        'if ! git -C "$SRC/mesa" log --format=%s | grep -q "^Omni-Station vertex align"; then\n'
        '    git -C "$SRC/mesa" apply /work/patches/mesa-ps4-vtx-align.patch\n'
        '    git -C "$SRC/mesa" -c user.name=edenps4 -c user.email=edenps4@localhost '
        'commit -qam "Omni-Station vertex align (patches/mesa-ps4-vtx-align.patch)"\nfi'
    )
    if anchor1 not in txt:
        raise SystemExit("anchor1 not found in build-mesa.sh")
    txt = txt.replace(anchor1, insert1, 1)

    anchor2 = (
        "patch -s -p1 -d /build/dps4-mesa < /work/patches/ac_ps4_drm-errno.patch "
        "# waits set errno (timeouts aren't failures)"
    )
    insert2 = anchor2 + (
        "\npatch -s -p1 -d /build/dps4-mesa < /work/patches/ac_ps4_drm-submit-lock.patch "
        "# Omni-Station lock-contention flags"
    )
    if anchor2 not in txt:
        raise SystemExit("anchor2 not found in build-mesa.sh")
    txt = txt.replace(anchor2, insert2, 1)

    path.write_text(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
