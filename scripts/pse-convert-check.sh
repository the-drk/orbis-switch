#!/usr/bin/env bash
# Runs INSIDE the ps4-switch-emu build container (docker/run.sh scripts/pse-convert-check.sh).
# Converts the built eden-cli to an OELF and EBOOT with the same create-fself call and PAID/authinfo
# values as ps4-switch-emu's scripts/package-eden.sh (GPL-3.0, ps4-switch-emu project), runs that
# project's own OELF segment check, and prints a text manifest.
# It stops before any icon, param.sfo or PKG step: no package is made, no binary leaves the
# container, and the target is never executed. A pass here is NOT console validation.
set -uo pipefail

ELF="${ELF:-/build/build/eden/bin/eden-cli}"
WORK="${WORK:-/build/build/eden-fself-ci}"   # separate from package-eden.sh's eden-fself directory
DPS4="${DPS4:-/work/vendor/DolphinPS4}"
OPENORBIS="${OPENORBIS:?OPENORBIS is not set (expected inside the build container)}"
PAID=0x3800000000000035
AUTH_INFO=000000000000000000000000001C004000FF000000000080000000000000000000000000000000000000008000400040000000000000008000000000000000080040FFFF000000F000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000

fail=0
echo "scope=OELF/EBOOT conversion and static inspection only; no package, not console validation"

if [ ! -s "$ELF" ]; then
  echo "FAIL: missing or empty input $ELF"
  exit 1
fi
rm -rf "$WORK"
mkdir -p "$WORK"

echo "== create-fself"
cat "$OPENORBIS/bin/create-fself-git.version" 2>/dev/null || echo "(no version file)"
OO_PS4_TOOLCHAIN="$OPENORBIS" "$OPENORBIS/bin/create-fself-git" -in="$ELF" -out="$WORK/eden-cli.oelf" \
  --eboot "$WORK/eboot.bin" --paid "$PAID" --authinfo "$AUTH_INFO" > "$WORK/create-fself.log" 2>&1
rc=$?
echo "create-fself exit=$rc"
tail -n 20 "$WORK/create-fself.log"
[ "$rc" -eq 0 ] || fail=1

echo "== outputs"
for f in "$WORK/eden-cli.oelf" "$WORK/eboot.bin"; do
  if [ -s "$f" ]; then
    echo "$(basename "$f") size=$(stat -c %s "$f") sha256=$(sha256sum "$f" | cut -d' ' -f1) first16=$(od -An -tx1 -N16 "$f" | tr -d ' \n')"
  else
    echo "$(basename "$f"): MISSING or empty"
    fail=1
  fi
done

# Orbis SELF magic 0x1D3D154F, stored little-endian: 4f 15 3d 1d.
if [ -s "$WORK/eboot.bin" ]; then
  magic=$(od -An -tx1 -N4 "$WORK/eboot.bin" | tr -d ' \n')
  if [ "$magic" = "4f153d1d" ]; then echo "eboot magic OK ($magic)"; else echo "FAIL: eboot magic $magic"; fail=1; fi
fi
if [ -s "$WORK/eden-cli.oelf" ]; then
  [ "$(od -An -tx1 -N4 "$WORK/eden-cli.oelf" | tr -d ' \n')" = "7f454c46" ] \
    && echo "oelf ELF magic OK" || { echo "FAIL: oelf lacks ELF magic"; fail=1; }
fi

echo "== check-oelf (ps4-switch-emu's own check: exactly one read-write PT_LOAD)"
cmake -DOELF="$WORK/eden-cli.oelf" -P "$DPS4/toolchain/check-oelf.cmake" 2>&1
rc=$?
echo "check-oelf exit=$rc"
[ "$rc" -eq 0 ] || fail=1

RE=$(command -v llvm-readelf-21 || command -v llvm-readelf || command -v readelf || true)
if [ -n "$RE" ] && [ -s "$WORK/eden-cli.oelf" ]; then
  echo "== converted OELF: $RE"
  "$RE" -h -W "$WORK/eden-cli.oelf" | head -20
  echo "-- program headers"
  "$RE" -l -W "$WORK/eden-cli.oelf" 2>&1 | cut -c1-300   # the section-to-segment lines can be ~900 KB
  echo "-- dynamic section (NEEDED)"
  "$RE" -d -W "$WORK/eden-cli.oelf" | grep -i NEEDED || echo "(none shown; Orbis OELFs may use SCE-specific tags)"
  echo "-- undefined dynamic symbols: $("$RE" --dyn-syms -W "$WORK/eden-cli.oelf" 2>/dev/null | awk '$7=="UND"' | wc -l)"
else
  echo "no readelf tool found or no OELF; skipping header dump"
fi

if [ "$fail" -eq 0 ]; then
  echo "RESULT=PASS (conversion produced OELF and EBOOT with expected magic; segment check passed)"
else
  echo "RESULT=FAIL (see above)"
fi
echo "NOT_DONE=SCE import resolution, SFO/icon/PKG, console load"
exit "$fail"
