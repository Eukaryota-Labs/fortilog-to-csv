# Fortigate Log to CSV Converter

A memory-efficient Python tool for converting Fortigate log files to CSV format. Designed to handle large log files without consuming excessive memory through streaming processing.

Based on the original work by [N4SOC/fortilogcsv](https://github.com/N4SOC/fortilogcsv). Enhancements for memory-efficient streaming, batch processing, and directory support were vibe coded using Claude (claude-sonnet-4-20250514). If you have a problem with that, the publisher doesn't want to hear about it.

## Features

- **Memory Efficient**: Uses streaming processing with configurable chunk sizes to maintain constant memory usage regardless of file size
- **Batch Processing**: Process single files, multiple files, or entire directories
- **Recursive Search**: Automatically finds log files in subdirectories
- **Field Order Preservation**: CSV columns appear in the same order as they appear in the log file
- **Progress Indicators**: Shows progress for large file processing
- **Automatic Output Organization**: Creates organized output directory structure

## Requirements

- Python 3.6 or higher
- No external dependencies (uses only standard library)

## Installation

No installation required. Simply download `convert.py` and run it with Python.

## Usage

### Basic Usage

```bash
# Convert a single log file
python convert.py logfile.log

# Process all logs in a directory
python convert.py /path/to/logs/

# Process with specific file extensions
python convert.py /path/to/logs/ --extensions .log .txt
```

### Advanced Usage

```bash
# Specify custom output file (single file only)
python convert.py logfile.log --output /custom/path/output.csv

# Specify custom output directory (for multiple files)
python convert.py /path/to/logs/ --output-dir /custom/output/

# Adjust chunk size for performance tuning
python convert.py largefile.log --chunk-size 5000
```

### Command-Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `input` | - | Input log file or directory (required) | - |
| `--output` | `-o` | Output CSV file (single file only) | `./csv_output/` |
| `--output-dir` | `-d` | Output directory for multiple files | `./csv_output/` |
| `--extensions` | `-e` | File extensions to process | `.log .txt` |
| `--chunk-size` | `-c` | Rows per write operation | `1000` |

## Output Behavior

- **Single file, no --output**: Creates `./csv_output/filename.csv`
- **Single file, with --output**: Creates file at specified path
- **Directory, no --output-dir**: Creates `./csv_output/` with all CSV files
- **Directory, with --output-dir**: Creates CSV files in specified directory

## How It Works

The converter uses a two-pass approach:

1. **Header Scan**: Reads through the entire log file once to identify all possible field names (preserving order of first appearance)
2. **Data Processing**: Streams through the log file again, parsing and writing data in chunks to keep memory usage constant

This approach ensures:
- All fields are captured in the CSV, even if they don't appear in every log entry
- Memory usage remains constant regardless of file size
- Field order is preserved as they appear in the logs

## Known Limitations

- **Timezone Field**: The `tz` field (e.g., `tz="+0100"`) is not captured due to the `+` sign not being in the regex character class. This is by design as timestamps in Fortigate logs are UTC.
- **Field Names**: Only captures field names containing word characters, hyphens in values are supported
- **File Encoding**: Assumes UTF-8 encoding

## Performance Considerations

- **Chunk Size**: Default is 1000 rows. Increase for better performance on large files, decrease to reduce memory usage
- **Progress Indicators**: Displayed every 10,000 lines during header scan and every 50,000 rows during processing
- **Memory Usage**: Approximately constant, regardless of file size (only the current chunk is held in memory)

## Example Output

```
[+] Searching for log files in: /var/logs/fortigate/
[+] Found 3 file(s) to process
[+] Scanning entire file for headers...
    Scanned 10000 lines, found 45 fields so far...
    Scanned 20000 lines, found 46 fields so far...
[+] Found 46 unique fields across 25000 lines
[+] Processing /var/logs/fortigate/server1.log -> ./csv_output/server1.csv
    Processed 50000 rows...
    Processed 100000 rows...
[+] Finished - 125000 rows written to ./csv_output/server1.csv

[+] Total: 125000 rows processed across 1 file(s)
```

## Troubleshooting

**Out of Memory Errors**: Reduce the `--chunk-size` parameter

**Missing Fields**: Verify your log format matches the expected Fortigate `field=value` or `field="value"` syntax

**No Files Found**: Check your `--extensions` parameter matches your log file extensions

**Encoding Errors**: Ensure your log files are UTF-8 encoded

## Support

For issues or questions related to:
- Fortigate log formats: Consult Fortinet documentation
- Script functionality: Review the inline code comments and this README

## License

MIT License

Copyright (c) 2025 EukaryotaLabs

Based on original work by N4SOC/fortilogcsv (https://github.com/N4SOC/fortilogcsv)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
