#!/usr/bin/env python3
"""
File Integrity Monitoring (FIM) Tool

A robust system security utility that detects unauthorized changes to sensitive files
by comparing their cryptographic hashes against a known-good baseline.

Author: Senior Cybersecurity Engineer
License: MIT
"""

import os
import sys
import json
import hashlib
import logging
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, Tuple, List, Optional, Set
from dataclasses import dataclass, asdict


# ============================================================================
# CONSTANTS
# ============================================================================
CHUNK_SIZE = 4096  # Read files in 4KB chunks for memory efficiency
BASELINE_FILE = "baseline.json"
LOG_FILE = "fim_monitor.log"
HASH_ALGORITHM = "sha256"


# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
def configure_logging(log_file: str = LOG_FILE) -> logging.Logger:
    """
    Configure logging system with both file and console handlers.
    
    Args:
        log_file: Path to the log file
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("FIMTool")
    logger.setLevel(logging.DEBUG)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # Formatter with timestamp
    formatter = logging.Formatter(
        fmt='[%(asctime)s] - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


# ============================================================================
# DATA STRUCTURES
# ============================================================================
@dataclass
class FileHash:
    """Represents a file's hash and metadata."""
    path: str
    hash_value: str
    size: int
    modified_time: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'FileHash':
        """Create FileHash from dictionary."""
        return cls(**data)


@dataclass
class FileChangeEvent:
    """Represents a detected file change."""
    event_type: str  # 'MODIFIED', 'CREATED', 'DELETED'
    file_path: str
    timestamp: str
    old_hash: Optional[str] = None
    new_hash: Optional[str] = None
    details: Optional[str] = None


# ============================================================================
# CORE HASHING ENGINE
# ============================================================================
class HashingEngine:
    """
    Cryptographic hashing engine for file integrity verification.
    
    Uses SHA-256 for high collision resistance and reads files in chunks
    to efficiently handle large files.
    """
    
    def __init__(self, algorithm: str = HASH_ALGORITHM, chunk_size: int = CHUNK_SIZE):
        """
        Initialize the hashing engine.
        
        Args:
            algorithm: Hash algorithm to use (default: sha256)
            chunk_size: Size of chunks to read (default: 4096 bytes)
        """
        self.algorithm = algorithm
        self.chunk_size = chunk_size
    
    def compute_file_hash(self, file_path: str) -> str:
        """
        Compute SHA-256 hash of a file by reading it in chunks.
        
        This approach ensures memory efficiency even with very large files.
        The file is read in 4KB chunks, and each chunk is fed to the hash
        function incrementally, avoiding loading the entire file into memory.
        
        Args:
            file_path: Path to the file to hash
            
        Returns:
            Hexadecimal string representation of the hash
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            PermissionError: If the file cannot be read
            IOError: If there's an error reading the file
        """
        hasher = hashlib.new(self.algorithm)
        
        try:
            with open(file_path, 'rb') as f:
                while True:
                    chunk = f.read(self.chunk_size)
                    if not chunk:
                        break
                    hasher.update(chunk)
        except FileNotFoundError as e:
            raise FileNotFoundError(f"File not found: {file_path}") from e
        except PermissionError as e:
            raise PermissionError(f"Permission denied reading file: {file_path}") from e
        except IOError as e:
            raise IOError(f"Error reading file {file_path}: {str(e)}") from e
        
        return hasher.hexdigest()
    
    def compute_string_hash(self, data: str) -> str:
        """
        Compute hash of a string (useful for verification).
        
        Args:
            data: String to hash
            
        Returns:
            Hexadecimal string representation of the hash
        """
        hasher = hashlib.new(self.algorithm)
        hasher.update(data.encode('utf-8'))
        return hasher.hexdigest()


# ============================================================================
# BASELINE MANAGER
# ============================================================================
class BaselineManager:
    """
    Manages creation, storage, and retrieval of file integrity baselines.
    
    A baseline is a JSON file containing paths and hashes of all files
    in a target directory at a known-good state.
    """
    
    def __init__(self, baseline_file: str = BASELINE_FILE, logger: Optional[logging.Logger] = None):
        """
        Initialize the baseline manager.
        
        Args:
            baseline_file: Path to store/load baseline data
            logger: Logger instance for events
        """
        self.baseline_file = baseline_file
        self.logger = logger or logging.getLogger("FIMTool")
        self.hashing_engine = HashingEngine()
    
    def generate_baseline(self, target_directory: str, recursive: bool = True) -> Dict[str, FileHash]:
        """
        Generate a baseline by scanning a target directory and hashing all files.
        
        Args:
            target_directory: Path to the directory to scan
            recursive: Whether to scan subdirectories
            
        Returns:
            Dictionary mapping file paths to FileHash objects
        """
        self.logger.info(f"Generating baseline for directory: {target_directory}")
        baseline = {}
        
        if not os.path.isdir(target_directory):
            self.logger.error(f"Target directory does not exist: {target_directory}")
            raise NotADirectoryError(f"Directory not found: {target_directory}")
        
        try:
            if recursive:
                file_paths = Path(target_directory).rglob('*')
            else:
                file_paths = Path(target_directory).glob('*')
            
            for file_path in file_paths:
                if file_path.is_file():
                    try:
                        file_hash = self._hash_file(file_path)
                        baseline[str(file_path)] = file_hash
                        self.logger.debug(f"Hashed: {file_path}")
                    except (FileNotFoundError, PermissionError, IOError) as e:
                        self.logger.warning(f"Skipped file {file_path}: {str(e)}")
                        continue
            
            self.logger.info(f"Baseline generated with {len(baseline)} files")
            return baseline
        
        except Exception as e:
            self.logger.error(f"Error generating baseline: {str(e)}")
            raise
    
    def _hash_file(self, file_path: Path) -> FileHash:
        """
        Hash a single file and collect metadata.
        
        Args:
            file_path: Path object to the file
            
        Returns:
            FileHash object with computed hash and metadata
        """
        hash_value = self.hashing_engine.compute_file_hash(str(file_path))
        stat_info = file_path.stat()
        
        return FileHash(
            path=str(file_path),
            hash_value=hash_value,
            size=stat_info.st_size,
            modified_time=stat_info.st_mtime
        )
    
    def save_baseline(self, baseline: Dict[str, FileHash]) -> None:
        """
        Save baseline to a JSON file.
        
        Args:
            baseline: Dictionary of FileHash objects
        """
        try:
            baseline_data = {path: file_hash.to_dict() for path, file_hash in baseline.items()}
            with open(self.baseline_file, 'w') as f:
                json.dump(baseline_data, f, indent=2)
            self.logger.info(f"Baseline saved to {self.baseline_file}")
        except IOError as e:
            self.logger.error(f"Error saving baseline: {str(e)}")
            raise
    
    def load_baseline(self) -> Dict[str, FileHash]:
        """
        Load baseline from JSON file.
        
        Returns:
            Dictionary of FileHash objects
        """
        try:
            with open(self.baseline_file, 'r') as f:
                baseline_data = json.load(f)
            baseline = {path: FileHash.from_dict(data) for path, data in baseline_data.items()}
            self.logger.info(f"Baseline loaded from {self.baseline_file} ({len(baseline)} files)")
            return baseline
        except FileNotFoundError:
            self.logger.error(f"Baseline file not found: {self.baseline_file}")
            raise
        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing baseline file: {str(e)}")
            raise


# ============================================================================
# FILE MONITOR
# ============================================================================
class FileMonitor:
    """
    Monitors files against a baseline and detects changes.
    
    Detects three types of changes:
    - MODIFIED: File hash differs from baseline
    - CREATED: File exists in current scan but not in baseline
    - DELETED: File exists in baseline but not in current scan
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        Initialize the file monitor.
        
        Args:
            logger: Logger instance for events
        """
        self.logger = logger or logging.getLogger("FIMTool")
        self.hashing_engine = HashingEngine()
        self.change_events: List[FileChangeEvent] = []
    
    def scan_directory(self, target_directory: str, recursive: bool = True) -> Dict[str, FileHash]:
        """
        Scan a directory and hash all files.
        
        Args:
            target_directory: Path to the directory to scan
            recursive: Whether to scan subdirectories
            
        Returns:
            Dictionary mapping file paths to FileHash objects
        """
        current_state = {}
        
        try:
            if recursive:
                file_paths = Path(target_directory).rglob('*')
            else:
                file_paths = Path(target_directory).glob('*')
            
            for file_path in file_paths:
                if file_path.is_file():
                    try:
                        file_hash = self._hash_file(file_path)
                        current_state[str(file_path)] = file_hash
                    except (FileNotFoundError, PermissionError, IOError) as e:
                        self.logger.warning(f"Skipped file {file_path}: {str(e)}")
                        continue
            
            return current_state
        
        except Exception as e:
            self.logger.error(f"Error scanning directory: {str(e)}")
            raise
    
    def _hash_file(self, file_path: Path) -> FileHash:
        """Hash a single file and collect metadata."""
        hash_value = self.hashing_engine.compute_file_hash(str(file_path))
        stat_info = file_path.stat()
        
        return FileHash(
            path=str(file_path),
            hash_value=hash_value,
            size=stat_info.st_size,
            modified_time=stat_info.st_mtime
        )
    
    def compare_with_baseline(
        self, 
        current_state: Dict[str, FileHash], 
        baseline: Dict[str, FileHash]
    ) -> List[FileChangeEvent]:
        """
        Compare current state with baseline and detect changes.
        
        Args:
            current_state: Current file hashes from scan
            baseline: Baseline file hashes
            
        Returns:
            List of FileChangeEvent objects
        """
        self.change_events = []
        current_paths = set(current_state.keys())
        baseline_paths = set(baseline.keys())
        
        # Check for modified and deleted files
        for file_path, baseline_hash in baseline.items():
            if file_path in current_state:
                current_hash = current_state[file_path]
                if current_hash.hash_value != baseline_hash.hash_value:
                    # File modified
                    event = FileChangeEvent(
                        event_type="MODIFIED",
                        file_path=file_path,
                        timestamp=datetime.now().isoformat(),
                        old_hash=baseline_hash.hash_value,
                        new_hash=current_hash.hash_value,
                        details=f"Size: {baseline_hash.size} → {current_hash.size}"
                    )
                    self.change_events.append(event)
                    self.logger.warning(f"MODIFIED: {file_path}")
            else:
                # File deleted
                event = FileChangeEvent(
                    event_type="DELETED",
                    file_path=file_path,
                    timestamp=datetime.now().isoformat(),
                    old_hash=baseline_hash.hash_value,
                    details=f"File size was: {baseline_hash.size} bytes"
                )
                self.change_events.append(event)
                self.logger.warning(f"DELETED: {file_path}")
        
        # Check for created files
        for file_path, current_hash in current_state.items():
            if file_path not in baseline:
                event = FileChangeEvent(
                    event_type="CREATED",
                    file_path=file_path,
                    timestamp=datetime.now().isoformat(),
                    new_hash=current_hash.hash_value,
                    details=f"File size: {current_hash.size} bytes"
                )
                self.change_events.append(event)
                self.logger.warning(f"CREATED: {file_path}")
        
        return self.change_events
    
    def generate_report(self) -> str:
        """
        Generate a formatted report of detected changes.
        
        Returns:
            Formatted string report
        """
        if not self.change_events:
            return "No changes detected."
        
        report = [f"\n{'='*80}"]
        report.append(f"File Integrity Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"{'='*80}\n")
        
        # Group by event type
        by_type = {}
        for event in self.change_events:
            if event.event_type not in by_type:
                by_type[event.event_type] = []
            by_type[event.event_type].append(event)
        
        for event_type in ['MODIFIED', 'CREATED', 'DELETED']:
            if event_type in by_type:
                report.append(f"\n[{event_type}] ({len(by_type[event_type])} file(s))")
                report.append("-" * 80)
                for event in by_type[event_type]:
                    report.append(f"Path: {event.file_path}")
                    if event.old_hash:
                        report.append(f"  Old Hash: {event.old_hash}")
                    if event.new_hash:
                        report.append(f"  New Hash: {event.new_hash}")
                    if event.details:
                        report.append(f"  Details: {event.details}")
                    report.append("")
        
        report.append(f"{'='*80}\n")
        return "\n".join(report)


# ============================================================================
# MAIN APPLICATION
# ============================================================================
class FIMApplication:
    """Main application class orchestrating the FIM tool."""
    
    def __init__(self, baseline_file: str = BASELINE_FILE):
        """Initialize the FIM application."""
        self.logger = configure_logging()
        self.baseline_file = baseline_file
        self.baseline_manager = BaselineManager(baseline_file, self.logger)
        self.file_monitor = FileMonitor(self.logger)
    
    def create_baseline(self, target_directory: str) -> None:
        """Create and save a baseline."""
        try:
            self.logger.info("=" * 80)
            self.logger.info("CREATING BASELINE")
            self.logger.info("=" * 80)
            
            baseline = self.baseline_manager.generate_baseline(target_directory)
            self.baseline_manager.save_baseline(baseline)
            
            self.logger.info(f"✓ Baseline created successfully with {len(baseline)} files")
            self.logger.info("=" * 80)
        
        except Exception as e:
            self.logger.error(f"Failed to create baseline: {str(e)}")
            sys.exit(1)
    
    def monitor_files(self, target_directory: str) -> None:
        """Monitor files against baseline."""
        try:
            self.logger.info("=" * 80)
            self.logger.info("MONITORING FILES")
            self.logger.info("=" * 80)
            
            # Load baseline
            baseline = self.baseline_manager.load_baseline()
            
            # Scan current state
            current_state = self.file_monitor.scan_directory(target_directory)
            
            # Compare and detect changes
            changes = self.file_monitor.compare_with_baseline(current_state, baseline)
            
            # Generate and display report
            report = self.file_monitor.generate_report()
            print(report)
            
            if changes:
                self.logger.warning(f"Detected {len(changes)} file change(s)")
            else:
                self.logger.info("✓ No changes detected - file integrity verified")
            
            self.logger.info("=" * 80)
        
        except FileNotFoundError:
            self.logger.error("Baseline file not found. Create a baseline first using 'create' mode.")
            sys.exit(1)
        except Exception as e:
            self.logger.error(f"Error during monitoring: {str(e)}")
            sys.exit(1)


# ============================================================================
# CLI INTERFACE
# ============================================================================
def main():
    """Main entry point for the FIM tool."""
    parser = argparse.ArgumentParser(
        description="File Integrity Monitoring (FIM) Tool - Detect unauthorized file changes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a baseline
  python fim_tool.py create -d /path/to/directory

  # Monitor files against baseline
  python fim_tool.py monitor -d /path/to/directory

  # Create baseline with custom baseline file
  python fim_tool.py create -d /path/to/directory -b custom_baseline.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='mode', help='Operation mode')
    subparsers.required = True
    
    # Create mode
    create_parser = subparsers.add_parser('create', help='Create a baseline')
    create_parser.add_argument(
        '-d', '--directory',
        required=True,
        help='Target directory to baseline'
    )
    create_parser.add_argument(
        '-b', '--baseline',
        default=BASELINE_FILE,
        help='Baseline file path (default: baseline.json)'
    )
    
    # Monitor mode
    monitor_parser = subparsers.add_parser('monitor', help='Monitor files against baseline')
    monitor_parser.add_argument(
        '-d', '--directory',
        required=True,
        help='Target directory to monitor'
    )
    monitor_parser.add_argument(
        '-b', '--baseline',
        default=BASELINE_FILE,
        help='Baseline file path (default: baseline.json)'
    )
    
    args = parser.parse_args()
    
    # Create application instance
    app = FIMApplication(baseline_file=args.baseline)
    
    # Execute mode
    if args.mode == 'create':
        app.create_baseline(args.directory)
    elif args.mode == 'monitor':
        app.monitor_files(args.directory)


if __name__ == '__main__':
    main()
