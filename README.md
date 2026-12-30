# Table Tidy

A small, dependency-free Python command-line tool for cleaning UTF-8 CSV files. It trims surrounding whitespace from column names and values, validates row widths, and can remove identical rows while preserving their original order.

## Requirements

Python 3.9 or newer. No third-party packages are needed.

## Usage

    python table_tidy.py input.csv output.csv
    python table_tidy.py input.csv output.csv --deduplicate
    python table_tidy.py input.csv output.csv --overwrite

The source file is never edited. An existing destination is preserved unless --overwrite is specified. The tool reports the number of rows read, written, and removed. Invalid input produces an error and a nonzero exit status.

For example, given name,city followed by ' Alice , Paris ' and 'Alice,Paris', the deduplication command writes one Alice,Paris row.

## Development

Run the test suite from the project directory:

    python -m unittest -v

The tests cover quoted fields, whitespace, duplicate rows, invalid data, and protection of existing files. On Unix, the no-overwrite operation uses a hard link to publish the complete output, so the destination filesystem must support hard links. Windows uses a rename that refuses to replace an existing file.

## License

MIT. See LICENSE.
