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
