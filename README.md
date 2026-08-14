# jsonfmt-cli

`jsonfmt-cli` pretty-prints JSON files, can sort object keys, and rewrites files in place while keeping a backup. It uses only the Python standard library.

## Quick start

```sh
python jsonfmt.py config.json --sort --in-place
```

This reads `config.json`, writes a formatted copy back to the same path, and stores the previous file as `config.json.bak`.

Check formatting without writing:

```sh
python jsonfmt.py config.json --sort --check
```

## Flags

| Flag | Default | Purpose |
| --- | --- | --- |
| `paths` | required | One or more JSON files to read. |
| `--sort` | off | Sort object keys alphabetically. |
| `--indent N` | `2` | Spaces per nesting level; valid range `0..8`. |
| `--in-place` | off | Replace the file after writing `<name>.bak`. |
| `--backup-suffix TEXT` | `.bak` | Suffix used for the backup copy. |
| `--check` | off | Report files that would change and exit `1`; writes nothing. |

`--in-place` and `--check` cannot be combined. A backup is written only when the file content actually changes.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | All files are formatted or already clean. |
| `1` | A file was missing, invalid JSON, unreadable, or needs formatting under `--check`. |
| `2` | Invalid command-line values, such as an indent outside `0..8`. |

## Example

Input `service.json`:

```json
{"name":"api","ports":[8080,8443],"enabled":true}
```

Run:

```sh
python jsonfmt.py service.json --sort --in-place
```

Output file:

```json
{
  "enabled": true,
  "name": "api",
  "ports": [
    8080,
    8443
  ]
}
```

The previous contents remain in `service.json.bak`.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests cover key sorting, indentation bounds, backup creation, and the no-write `--check` path.
