# Hosted validation results

## Run 46483709631 (874993f)

- Host ownership fixture passed with AddressSanitizer and UndefinedBehaviorSanitizer.
- Runtime bootstrap failed before extraction/compilation: incorrect SDK archive
  hash borrowed from the earlier GTA4 repacked bundle manifest.
- Original release asset 572744939 is 92,454,676 bytes. GitHub release API digest
  and publisher checksum file both give SHA-256
  `f4f079a4df334b46a76996f895283904283d6a006f97102aafaa53d4ecfc9622`.
  Bootstrap pin corrected to this value; checksum enforcement remains mandatory.
- No runtime build, emulator build or hardware execution passed in this run.

## Run 46484301550 (fabfc6e)

- Host ownership fixture passed under both sanitizers again.
- SDK archive verification passed; pinned LLVM commit fetched successfully.
- Bootstrap stopped before CMake: the adaptation expected a Linux preprocessor
  guard, but LLVM 18.1.8 uses `__has_include(<sys/sendfile.h>)`.
- Correct the exact single guard to exclude Orbis, whose sendfile ABI differs
  from the four-argument Linux call used in this libc++ implementation.
- Update checkout to v5 to remove the Node 20 deprecation warning. That warning
  was not the cause of this failure.

## Run 46484688523 (8998c8f)

- Host ownership fixture passed with both sanitizers; expanded shell syntax
  checks also passed.
- SDK verification, LLVM fetch and corrected sendfile guard patch passed.
- CMake generated the runtime build and compilation began.
- libc++abi compilation failed with `No thread API` from libc++ `__config`.
  The toolchain undefines the FreeBSD platform macro; selecting the appropriate
  pthread backend explicitly needs investigation. No fix is validated yet.
- Overall run failed. No successful runtime build, emulator build, package or
  console result is established.
