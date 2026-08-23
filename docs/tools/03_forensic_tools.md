# Tool Specification: Forensic Tools (Read-Only SQLite and Timelines)

- **Python Module:** `tools.forensic_tools`

## Available Tools

### `inspect_sqlite(db_path: str, query: str = '') -> Dict[str, Any]`
- **Purpose:** Inspects SQLite databases in read-only mode (`mode=ro`) without altering evidence files.
- **Parameters:**
- `db_path`: Database file path.
- `query`: Optional SQL query string.
- **Return Value:** Dictionary with `ok` (bool), `tables` (list), `preview_data` (dict).
- **Security Mechanisms:** Explicit `file:...mode=ro` URI attachment guaranteeing evidentiary immutability.
- **Required Permissions:** Read permission on database file.
- **Risks and Mitigations:** None. Read-only forensic operation.

---
### `build_file_timeline(directory: str) -> Dict[str, Any]`
- **Purpose:** Reconstructs chronological file creation and modification timeline.
- **Parameters:**
- `directory`: Directory path to inspect.
- **Return Value:** Dictionary with `ok` (bool), `total_artifacts` (int), `timeline` (sorted list).
- **Security Mechanisms:** Metadata inspection via `os.stat`.
- **Required Permissions:** Directory listing permission.
- **Risks and Mitigations:** None.

---

