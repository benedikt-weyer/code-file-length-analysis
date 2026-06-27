# code-file-length-analysis

Recursively scan a directory for code files, count the lines in each file, and print the results to stdout sorted by line count in descending order.

## Usage

```bash
uv run code-file-length-analysis <directory> [--min-lines N] [--format flat|relative]
```

### Options

- `directory`: root directory to scan recursively
- `--min-lines`: high-pass filter that only includes files with at least `N` lines
- `--format flat`: print only each file name
- `--format relative`: print each path relative to the scan root
