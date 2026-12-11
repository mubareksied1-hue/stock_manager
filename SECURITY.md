# Security

## Data validation

- Names must contain 2-100 characters and cannot contain control characters.
- Prices must be finite, non-negative, no more than 9,999,999.99, and have no
  more than two decimal places.
- Quantities must be non-negative whole numbers no greater than 1,000,000,000.
- Record IDs must be non-empty text.
- Duplicate names are rejected case-insensitively.

## Persistence safety

JSON writes use a temporary file in the destination directory followed by
`os.replace`, reducing the risk of partially written data. Missing files are
created as empty arrays. Corrupted or structurally invalid JSON is copied to a
timestamped backup before the live file is reset to an empty array.

## Accidental deletion

The interactive delete workflow shows the target and requires an explicit
`yes` confirmation. This confirmation only protects the terminal workflow;
it does not make the JSON file immutable.

## Safe implementation choices

- Standard library only.
- No `eval`, `exec`, dynamic code execution, or external process calls.
- No hardcoded secrets or authentication credentials.
- JSON data is treated as untrusted input and type-checked after decoding.
- File paths are rooted at the application package directory.

## Limitations

This is a local single-process inventory application. It has no authentication,
network exposure, encryption-at-rest, role system, audit log, or concurrent
multi-user locking. A real production deployment should add OS-level file
permissions, authentication, backups, and a transactional database.
