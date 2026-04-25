#!/bin/bash

# Test script for FIM Tool
# Creates test environment, generates baseline, modifies files, and monitors changes

set -e

echo "========================================"
echo "FIM Tool Test Suite"
echo "========================================"

# Create test directory structure
echo -e "\n[1] Creating test environment..."
TEST_DIR="./test_files"
rm -rf "$TEST_DIR"
mkdir -p "$TEST_DIR/subdir"

echo "✓ Created test directory structure"

# Create test files with content
echo -e "\n[2] Creating test files..."
echo "This is a config file" > "$TEST_DIR/config.txt"
echo "Database connection string" > "$TEST_DIR/database.conf"
echo "Important data" > "$TEST_DIR/subdir/important.txt"
echo "Log entry" > "$TEST_DIR/logs.txt"

echo "✓ Created 4 test files"

# Generate baseline
echo -e "\n[3] Generating baseline..."
python3 fim_tool.py create -d "$TEST_DIR" -b test_baseline.json

if [ -f "test_baseline.json" ]; then
    echo "✓ Baseline file created"
    echo "  Baseline size: $(wc -c < test_baseline.json) bytes"
else
    echo "✗ Baseline file not created!"
    exit 1
fi

# Show baseline content
echo -e "\n[4] Baseline content:"
python3 -m json.tool test_baseline.json | head -20
echo "  ... (truncated)"

# First monitoring scan - should show no changes
echo -e "\n[5] First monitoring scan (no changes expected)..."
python3 fim_tool.py monitor -d "$TEST_DIR" -b test_baseline.json

# Simulate file modifications
echo -e "\n[6] Simulating file modifications..."
echo "MODIFIED: This config file has been altered!" > "$TEST_DIR/config.txt"
echo "New file added to directory" > "$TEST_DIR/newfile.txt"
rm "$TEST_DIR/logs.txt"

echo "✓ Modified 1 file, created 1 file, deleted 1 file"

# Second monitoring scan - should detect changes
echo -e "\n[7] Second monitoring scan (changes expected)..."
python3 fim_tool.py monitor -d "$TEST_DIR" -b test_baseline.json

# Check log file
echo -e "\n[8] Recent log entries:"
tail -20 fim_monitor.log

# Cleanup
echo -e "\n[9] Cleanup test artifacts..."
rm -rf "$TEST_DIR"
# Keep baseline and logs for review

echo -e "\n========================================"
echo "Test completed successfully!"
echo "========================================"
echo ""
echo "Review logs: cat fim_monitor.log"
echo "Review baseline: cat test_baseline.json"
