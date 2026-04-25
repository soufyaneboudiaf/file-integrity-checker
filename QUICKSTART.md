# File Integrity Monitoring Tool - Quick Start Guide

Get up and running with the FIM tool in 5 minutes.

## Prerequisites

- Python 3.7 or higher
- Read/write permissions to the directories you want to monitor

## 1. Installation

```bash
# Navigate to the tool directory
cd /path/to/file-integrity-checker

# Make the script executable (optional)
chmod +x fim_tool.py

# Verify Python 3 is available
python3 --version
```

## 2. Create Your First Baseline

Create a baseline of a directory you want to monitor:

```bash
# Monitor your /etc directory (requires sudo)
sudo python3 fim_tool.py create -d /etc

# Or monitor a custom directory
python3 fim_tool.py create -d /path/to/my/files
```

**What happens:**
- Scans all files recursively
- Computes SHA-256 hash for each file
- Saves baseline to `baseline.json` in current directory
- Creates log file `fim_monitor.log`

**Example output:**
```
[2026-04-25 14:30:15] - FIMTool - INFO - Baseline created successfully with 245 files
```

## 3. Run Your First Monitoring Scan

Check for changes since baseline was created:

```bash
# Same command syntax, monitor mode instead
python3 fim_tool.py monitor -d /etc

# Or your custom directory
python3 fim_tool.py monitor -d /path/to/my/files
```

**Expected result (no changes):**
```
No changes detected.
✓ No changes detected - file integrity verified
```

## 4. Test Change Detection

To verify it's working, modify a file and rescan:

```bash
# Modify a test file
echo "test change" >> /path/to/my/files/config.txt

# Re-run monitoring
python3 fim_tool.py monitor -d /path/to/my/files
```

**Expected result (with changes):**
```
================================================================================
File Integrity Report - 2026-04-25 14:35:22
================================================================================

[MODIFIED] (1 file(s))
--------------------------------------------------------------------------------
Path: /path/to/my/files/config.txt
  Old Hash: a3f7d9e8f5b2c4d9e1f8a7c5d3e9f7b2...
  New Hash: b5g8e0f9g6c3d5e0f2g9b8d6e4f0g8c5...
  Details: Size: 1024 → 2048
```

## 5. Check Logs

View all activities:

```bash
# Show all log entries
cat fim_monitor.log

# Show recent entries only
tail -20 fim_monitor.log

# Search for specific events
grep "MODIFIED\|CREATED\|DELETED" fim_monitor.log
```

## Common Commands

### Create baseline with custom filename
```bash
python3 fim_tool.py create -d /path/to/dir -b my_backup_baseline.json
```

### Monitor against custom baseline
```bash
python3 fim_tool.py monitor -d /path/to/dir -b my_backup_baseline.json
```

### Monitor system directories (requires sudo)
```bash
sudo python3 fim_tool.py create -d /etc
sudo python3 fim_tool.py monitor -d /etc
```

### Redirect output to file
```bash
python3 fim_tool.py monitor -d /path/to/dir > fim_report.txt 2>&1
```

## What Each Output Means

### MODIFIED
```
MODIFIED: /path/to/file
  Old Hash: a3f7d9e8...
  New Hash: b5g8e0f9...
```
**Meaning:** File content has changed (authorized or unauthorized)

### CREATED
```
CREATED: /path/to/newfile
  New Hash: c1x4m7p2...
```
**Meaning:** New file added to directory

### DELETED
```
DELETED: /path/to/oldfile
  Old Hash: d2y5n8q3...
```
**Meaning:** File was removed from directory

## Troubleshooting

### "Baseline file not found"
```
Error: Baseline file not found: baseline.json
```
**Solution:** Create baseline first with `create` mode

### "Permission denied"
```
Warning: Permission denied reading file: /path/to/file
```
**Solution:** Use `sudo` if monitoring system files

### No files detected
```
Baseline generated with 0 files
```
**Solution:** Check directory path: `ls -la /path/to/directory`

## Next Steps

1. **Read the full README** for advanced features
2. **Review HASHING_EXPLANATION.md** to understand SHA-256
3. **Set up automated monitoring** using cron
4. **Integrate with monitoring systems** using JSON output

## Files Created

| File | Purpose |
|------|---------|
| `fim_tool.py` | Main tool executable |
| `baseline.json` | Baseline file (created on first run) |
| `fim_monitor.log` | Activity log (created on first run) |
| `README.md` | Full documentation |
| `HASHING_EXPLANATION.md` | Technical details |

## Quick Reference

```bash
# Create baseline
python3 fim_tool.py create -d DIRECTORY

# Monitor changes
python3 fim_tool.py monitor -d DIRECTORY

# With custom baseline file
python3 fim_tool.py create -d DIRECTORY -b BASELINE.json
python3 fim_tool.py monitor -d DIRECTORY -b BASELINE.json

# View help
python3 fim_tool.py -h
python3 fim_tool.py create -h
python3 fim_tool.py monitor -h
```

## Tips for Success

1. **Use absolute paths** for directories and baseline files
2. **Run baseline first** before monitoring
3. **Use same directory** for baseline and monitoring scans
4. **Keep baseline secure** - store in restricted location
5. **Monitor regularly** - use cron for automated checks
6. **Review logs** - look for unexpected changes
7. **Backup baseline** - save old baselines for comparison

---

Ready to monitor? Start with `python3 fim_tool.py create -d /path/to/directory`
