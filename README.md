# File Integrity Monitoring (FIM) Tool

A production-grade cybersecurity utility that detects unauthorized changes to sensitive files by comparing their cryptographic hashes against a known-good baseline.

## Features

- **SHA-256 Cryptographic Hashing**: High collision resistance ensures reliable file integrity verification
- **Memory-Efficient**: Reads files in 4KB chunks to handle gigabyte-sized files without exhausting RAM
- **Comprehensive Change Detection**: Identifies MODIFIED, CREATED, and DELETED files
- **Robust Logging**: Timestamped audit logs for security compliance and forensics
- **Error Handling**: Gracefully handles file not found, permission denied, and I/O errors
- **JSON Baseline Storage**: Human-readable baseline format for easy inspection
- **Clean Modular Architecture**: Well-organized classes and functions with docstrings

## How Hashing Logic Works

### Chunk-Based Reading Strategy

The tool uses a **chunked hashing approach** for memory efficiency:

```
File (potentially GB size)
    ↓
Read 4096 bytes at a time
    ↓
Feed each chunk to SHA-256 hasher
    ↓
Continue until EOF
    ↓
Generate final hash digest
```

**Why chunks?** Reading an entire file into memory is impractical for large files. By processing data in 4KB chunks, the hasher maintains only a small amount of state in memory while processing arbitrarily large files.

### SHA-256 Properties

- **Output**: 64-character hexadecimal string (256 bits)
- **Collision Resistance**: Computationally infeasible to find two files with the same hash
- **Deterministic**: Same file always produces same hash
- **Avalanche Effect**: Smallest change in input produces completely different hash

### Change Detection Algorithm

The tool compares baseline and current state using three categories:

1. **MODIFIED**: File exists in both states but hash differs
   - Indicates tampering or accidental modification
   
2. **CREATED**: File exists in current scan but not in baseline
   - Indicates new file added to monitored directory
   
3. **DELETED**: File exists in baseline but not in current scan
   - Indicates file was removed

## Installation

### Requirements

- Python 3.7+
- No external dependencies (uses standard library)

### Setup

```bash
# Clone or download the tool
cd /path/to/file-integrity-checker

# Make the script executable
chmod +x fim_tool.py

# Verify Python installation
python3 --version
```

## Usage

### 1. Create Baseline

Generate a baseline for a target directory:

```bash
# Basic usage
python3 fim_tool.py create -d /path/to/sensitive/directory

# With custom baseline file
python3 fim_tool.py create -d /path/to/sensitive/directory -b my_baseline.json
```

**What happens:**
- Scans all files recursively in the target directory
- Computes SHA-256 hash for each file
- Stores paths, hashes, file sizes, and modification times in JSON
- Creates `baseline.json` (or custom name) in current directory
- Logs all activity to `fim_monitor.log`

**Example output:**
```
[2025-04-25 14:30:15] - FIMTool - INFO - ================================================================================
[2025-04-25 14:30:15] - FIMTool - INFO - CREATING BASELINE
[2025-04-25 14:30:15] - FIMTool - INFO - ================================================================================
[2025-04-25 14:30:15] - FIMTool - INFO - Generating baseline for directory: /home/user/secure_files
[2025-04-25 14:30:18] - FIMTool - INFO - Baseline generated with 145 files
[2025-04-25 14:30:18] - FIMTool - INFO - Baseline saved to baseline.json
[2025-04-25 14:30:18] - FIMTool - INFO - ✓ Baseline created successfully with 145 files
```

### 2. Monitor Files

Compare current files against the baseline:

```bash
# Basic usage (uses default baseline.json)
python3 fim_tool.py monitor -d /path/to/sensitive/directory

# With custom baseline file
python3 fim_tool.py monitor -d /path/to/sensitive/directory -b my_baseline.json
```

**What happens:**
- Loads the baseline from JSON
- Scans current directory state
- Compares hashes and detects changes
- Generates detailed report
- Logs all findings

**Example output with changes detected:**
```
================================================================================
File Integrity Report - 2025-04-25 14:35:22
================================================================================

[MODIFIED] (2 file(s))
--------------------------------------------------------------------------------
Path: /home/user/secure_files/config.ini
  Old Hash: a3f7d9e8f5b2c4d9e1f8a7c5d3e9f7b2c4d9e1f8a7c5d3e9f7b2c4d9e1f8a7
  New Hash: b5g8e0f9g6c3d5e0f2g9b8d6e4f0g8c5e0f9g6c3d5e0f2g9b8d6e4f0g8c5
  Details: Size: 1024 → 2048

Path: /home/user/secure_files/database.db
  Old Hash: c1x4m7p2q8r3s9t4u0v5w6x7y8z9a0b1c2d3e4f5g6h7i8j9k0l1m2n3o4p5
  New Hash: d2y5n8q3r9s4t0u5v1w6x7y8z9a0b1c2d3e4f5g6h7i8j9k0l1m2n3o4p5q6
  Details: Size: 5120 → 5200

[CREATED] (1 file(s))
--------------------------------------------------------------------------------
Path: /home/user/secure_files/new_file.txt
  New Hash: e3z6o9r4s0t5u1v6w2x3y4z5a6b7c8d9e0f1g2h3i4j5k6l7m8n9o0p1q2
  Details: File size: 512 bytes

[DELETED] (0 file(s))
================================================================================
```

## Output Files

### baseline.json

JSON file storing the baseline state. Example structure:

```json
{
  "/home/user/secure_files/config.ini": {
    "path": "/home/user/secure_files/config.ini",
    "hash_value": "a3f7d9e8f5b2c4d9e1f8a7c5d3e9f7b2c4d9e1f8a7c5d3e9f7b2c4d9e1f8a7",
    "size": 1024,
    "modified_time": 1682425815.123456
  },
  "/home/user/secure_files/database.db": {
    "path": "/home/user/secure_files/database.db",
    "hash_value": "c1x4m7p2q8r3s9t4u0v5w6x7y8z9a0b1c2d3e4f5g6h7i8j9k0l1m2n3o4p5",
    "size": 5120,
    "modified_time": 1682425816.654321
  }
}
```

### fim_monitor.log

Timestamped log file with DEBUG and INFO level messages:

```
[2025-04-25 14:30:15] - FIMTool - DEBUG - Hashed: /home/user/secure_files/config.ini
[2025-04-25 14:30:16] - FIMTool - DEBUG - Hashed: /home/user/secure_files/database.db
[2025-04-25 14:35:22] - FIMTool - WARNING - MODIFIED: /home/user/secure_files/config.ini
[2025-04-25 14:35:22] - FIMTool - WARNING - CREATED: /home/user/secure_files/new_file.txt
```

## Code Architecture

### Main Classes

#### `HashingEngine`
- Computes SHA-256 hashes with chunked file reading
- Handles file I/O errors gracefully
- Methods: `compute_file_hash()`, `compute_string_hash()`

#### `BaselineManager`
- Generates baseline by scanning directory and hashing files
- Persists baseline to JSON format
- Loads and deserializes baseline data
- Methods: `generate_baseline()`, `save_baseline()`, `load_baseline()`

#### `FileMonitor`
- Scans current directory state
- Compares with baseline to detect changes
- Generates formatted reports
- Methods: `scan_directory()`, `compare_with_baseline()`, `generate_report()`

#### `FIMApplication`
- Orchestrates the workflow
- Manages baseline and monitor modes
- Methods: `create_baseline()`, `monitor_files()`

### Data Structures

#### `FileHash` (Dataclass)
Represents a file's cryptographic data:
- `path`: Full file path
- `hash_value`: SHA-256 hex digest
- `size`: File size in bytes
- `modified_time`: Modification timestamp

#### `FileChangeEvent` (Dataclass)
Represents detected changes:
- `event_type`: MODIFIED/CREATED/DELETED
- `file_path`: Path to the file
- `timestamp`: ISO format timestamp
- `old_hash`: Previous hash (if applicable)
- `new_hash`: New hash (if applicable)
- `details`: Additional information

## Error Handling

The tool gracefully handles common errors:

| Error | Scenario | Response |
|-------|----------|----------|
| `FileNotFoundError` | File doesn't exist or was deleted | Warning logged, file skipped |
| `PermissionError` | Insufficient permissions to read | Warning logged, file skipped |
| `IOError` | Disk read errors | Warning logged, file skipped |
| `NotADirectoryError` | Target path is not a directory | Error logged, exit with status 1 |
| `FileNotFoundError` (baseline) | Baseline doesn't exist during monitor | Error logged, exit with status 1 |
| `JSONDecodeError` | Corrupted baseline file | Error logged, exit with status 1 |

## Performance Characteristics

- **Time Complexity**: O(n·m) where n = number of files, m = average file size
- **Space Complexity**: O(n) for storing baseline in memory
- **Memory per file**: Constant ~4KB (chunk size), not dependent on file size
- **Large files**: SHA-256 hashing of 1GB+ files completes in seconds

## Security Considerations

1. **Baseline Protection**: Store baseline files in secure, access-controlled locations
2. **Log Protection**: Audit logs contain file paths; restrict access accordingly
3. **Permission Requirements**: May need elevated permissions to hash system files
4. **Hash Verification**: SHA-256 is cryptographically secure for integrity checks
5. **Monitoring Frequency**: Run regularly for timely change detection (cron job recommended)

## Advanced Usage

### Automated Monitoring with Cron

Monitor files every 6 hours:

```bash
# Add to crontab
0 */6 * * * /usr/bin/python3 /path/to/fim_tool.py monitor -d /path/to/directory >> /var/log/fim_check.log 2>&1
```

### Multiple Directories

Create baselines for multiple directories:

```bash
python3 fim_tool.py create -d /etc -b /secure/baselines/etc.json
python3 fim_tool.py create -d /var/www -b /secure/baselines/www.json
python3 fim_tool.py create -d /opt/app -b /secure/baselines/app.json
```

### Integration with Security Tools

Parse JSON output for integration with SIEM systems:

```python
import json
with open('baseline.json') as f:
    baseline = json.load(f)
# Process baseline data as needed
```

## Troubleshooting

### No files detected in baseline

**Issue**: Baseline created but contains 0 files

**Solutions**:
- Check directory path is correct: `ls -la /path/to/directory`
- Verify read permissions: `find /path/to/directory -type f | wc -l`
- Check for hidden files: Include in scanning if needed (modify code)

### Permission denied errors

**Issue**: "Permission denied reading file" warnings

**Solutions**:
- Run with appropriate privileges: `sudo python3 fim_tool.py ...`
- Check file permissions: `ls -la /path/to/file`
- Skip system files not needed for monitoring

### Baseline file not found during monitoring

**Issue**: "Baseline file not found: baseline.json"

**Solutions**:
- Ensure you created baseline first: `python3 fim_tool.py create -d /path`
- Verify baseline file exists: `ls -la baseline.json`
- Use correct baseline path: `python3 fim_tool.py monitor -d /path -b /path/to/baseline.json`

## License

MIT License - Free for personal and commercial use

## Support

For issues, questions, or contributions:
1. Check the Troubleshooting section above
2. Review logs in `fim_monitor.log`
3. Verify command syntax: `python3 fim_tool.py -h`

---

**Built with security best practices for system administrators and security engineers.**
