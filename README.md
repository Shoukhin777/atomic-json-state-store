# Atomic JSON State Store

Created and owned by Shoukhin.

Write and read small checksummed JSON state envelopes using same-directory temporary files, file synchronization and atomic replacement.

## Usage

Python 3.10+; standard library only. In a new trusted scratch directory, create input.json containing a synthetic document such as {"status":"demo"}. The write command explicitly replaces state.json if it already exists.

```sh
python tool.py write state.json input.json
python tool.py read state.json
python -m unittest -v
```

Exit 0 means the operation completed; invalid input or operation failure exits 2.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | CLI |
| Runtime | Python 3.10+ |
| Input | Trusted local directory path and explicit read or write action, with JSON document input for writes. |
| Output | State document on reads or SHA-256 checksum and encoded size on successful writes. |
| Limitations | Single-writer local file utility, not a distributed database, concurrent-update protocol or security boundary. SHA-256 is an accidental-corruption check, not authentication. File is synced before replacement; directory syncing is attempted only on POSIX and reported. Filesystem and power-loss guarantees vary. Use a trusted stable directory; never point at production state without review. |

Use synthetic or authorized inputs; review source and examples before integration. No execution permission or external search ranking is implied.

Machine-readable discovery: [project-metadata.json](project-metadata.json), [llms.txt](llms.txt).

## Search topics

#StateManagement #Json #AtomicWrite #Automation #DataIntegrity #Python #UnlimitedbdLabs #OpenSource #OfflineTools

## License
MIT. See LICENSE.
