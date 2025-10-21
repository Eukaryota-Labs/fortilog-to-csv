"""
Fortigate Log to CSV Converter
A memory-efficient tool for converting Fortigate log files to CSV format.
Supports single files, multiple files, and directory processing.
"""

import csv
import re
import sys
import os
from pathlib import Path
from typing import Iterator, Dict
import argparse


def parse_log_line(line: str, pattern: re.Pattern) -> Dict[str, str]:
    """Parse a single log line and return a dictionary of key-value pairs."""
    event = {}
    matches = pattern.findall(line)
    for group in matches:
        if group[0] != "":
            event[group[0]] = group[1]
        else:
            event[group[2]] = group[3]
    return event


def scan_headers(input_file: str, pattern: re.Pattern) -> list:
    """
    Scan the entire file to determine all possible headers.
    This ensures no fields are missed in the CSV output.
    Headers are preserved in the order they first appear.
    """
    print(f"[+] Scanning entire file for headers...")
    headers = []
    headers_set = set()  # For fast lookup
    line_count = 0

    try:
        with open(input_file, "r", encoding="UTF-8") as log_data:
            for line in log_data:
                event = parse_log_line(line, pattern)
                for key in event.keys():
                    if key not in headers_set:
                        headers_set.add(key)
                        headers.append(key)  # Preserve order
                line_count += 1

                # Progress indicator for large files
                if line_count % 10000 == 0:
                    print(f"    Scanned {line_count} lines, found {len(headers)} fields so far...")
    except Exception as e:
        raise Exception(f"Error scanning headers: {e}")

    print(f"[+] Found {len(headers)} unique fields across {line_count} lines")
    return headers


def process_log_file_streaming(input_file: str, output_file: str, pattern: re.Pattern,
                               headers: list, chunk_size: int = 1000) -> int:
    """
    Process log file in streaming mode, writing to CSV in chunks.
    This keeps memory usage constant regardless of file size.
    """
    print(f"[+] Processing {input_file} -> {output_file}")

    row_count = 0

    try:
        with open(input_file, "r", encoding="UTF-8") as log_data, \
             open(output_file, 'w', newline='', encoding='utf-8') as fileh:

            csvfile = csv.DictWriter(fileh, headers)
            csvfile.writeheader()

            # Process and write in chunks to balance performance
            chunk = []
            for line in log_data:
                event = parse_log_line(line, pattern)
                chunk.append(event)

                if len(chunk) >= chunk_size:
                    csvfile.writerows(chunk)
                    row_count += len(chunk)

                    # Progress indicator for large files
                    if row_count % 50000 == 0:
                        print(f"    Processed {row_count} rows...")

                    chunk = []

            # Write remaining rows
            if chunk:
                csvfile.writerows(chunk)
                row_count += len(chunk)

    except Exception as e:
        raise Exception(f"Error processing file: {e}")

    return row_count


def find_log_files(path: str, extensions: list = None) -> list:
    """
    Find all log files in a path (file or directory).
    If extensions is None, process all files.
    """
    if extensions is None:
        extensions = ['.log', '.txt']

    path_obj = Path(path)

    if path_obj.is_file():
        return [str(path_obj)]
    elif path_obj.is_dir():
        log_files = []
        for ext in extensions:
            log_files.extend([str(f) for f in path_obj.rglob(f'*{ext}')])
        return sorted(log_files)
    else:
        raise Exception(f"Invalid path: {path}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert Fortigate logs to CSV format with streaming processing',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python convert.py logfile.log
  python convert.py /path/to/logs/
  python convert.py /path/to/logs/ --extensions .log .txt
  python convert.py logfile.log --output custom_output.csv
  python convert.py /path/to/logs/ --output-dir /path/to/csv_output/
        """)

    parser.add_argument('input', help='Input log file or directory')
    parser.add_argument('--output', '-o', help='Output CSV file (for single file input)')
    parser.add_argument('--output-dir', '-d', help='Output directory for CSV files (for directory input)')
    parser.add_argument('--extensions', '-e', nargs='+', default=['.log', '.txt'],
                       help='File extensions to process (default: .log .txt)')
    parser.add_argument('--chunk-size', '-c', type=int, default=1000,
                       help='Number of rows to write per chunk (default: 1000)')

    args = parser.parse_args()

    # Regex pattern from original script
    pattern = re.compile('(\w+)(?:=)(?:"{1,3}([\w\-\.:\ =]+)"{1,3})|(\w+)=(?:([\w\-\.:\=]+))')

    # Find all files to process
    print(f"[+] Searching for log files in: {args.input}")
    log_files = find_log_files(args.input, args.extensions)
    print(f"[+] Found {len(log_files)} file(s) to process")

    if not log_files:
        print("[-] No log files found")
        return

    # Process each file
    total_rows = 0
    for log_file in log_files:
        try:
            # Determine output filename
            if args.output and len(log_files) == 1:
                output_file = args.output
            else:
                base_name = Path(log_file).stem
                if args.output_dir:
                    output_dir = Path(args.output_dir)
                else:
                    # Default to ./csv_output/ subdirectory
                    output_dir = Path("csv_output")

                output_dir.mkdir(parents=True, exist_ok=True)
                output_file = str(output_dir / f"{base_name}.csv")

            # Scan for headers and process
            headers = scan_headers(log_file, pattern)
            rows = process_log_file_streaming(log_file, output_file, pattern,
                                             headers, args.chunk_size)
            total_rows += rows
            print(f"[+] Finished - {rows} rows written to {output_file}")

        except Exception as e:
            print(f"[-] Error processing {log_file}: {e}")
            continue

    print(f"\n[+] Total: {total_rows} rows processed across {len(log_files)} file(s)")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("Usage: python convert.py <input_file_or_directory> [options]")
        print("Run with --help for more options")
        sys.exit(1)
    main()
