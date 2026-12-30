"""Clean CSV files without changing the source file."""

import argparse
import csv
import os
from pathlib import Path
import sys
import tempfile


def clean_csv(source, destination, *, deduplicate=False, overwrite=False):
    """Normalize whitespace and optionally remove identical rows."""
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve():
        raise ValueError("Source and destination must be different files")
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Destination already exists: {destination}")
    temporary = None
    try:
        with source.open(encoding="utf-8-sig", newline="") as incoming:
            reader = csv.reader(incoming, strict=True)
            try:
                headers = [field.strip() for field in next(reader)]
            except StopIteration:
                raise ValueError("CSV is empty") from None
            if not headers or any(not field for field in headers):
                raise ValueError("Column names must be nonempty")
            if len(set(headers)) != len(headers):
                raise ValueError("Column names must be unique after trimming")
            total = written = 0
            seen = set()
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="", delete=False,
                dir=destination.parent, prefix=".table-tidy-", suffix=".tmp"
            ) as output:
                temporary = Path(output.name)
                writer = csv.writer(output)
                writer.writerow(headers)
                for row in reader:
                    if not row:
                        continue
                    if len(row) != len(headers):
                        raise ValueError(f"Wrong number of columns near line {reader.line_num}")
                    cleaned = tuple(field.strip() for field in row)
                    total += 1
                    if deduplicate:
                        if cleaned in seen:
                            continue
                        seen.add(cleaned)
                    writer.writerow(cleaned)
                    written += 1
        if overwrite:
            os.replace(temporary, destination)
        elif os.name == "nt":
            os.rename(temporary, destination)
        else:
            os.link(temporary, destination)
        return {"input_rows": total, "output_rows": written, "removed_rows": total - written}
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Input UTF-8 CSV file")
    parser.add_argument("destination", help="Output CSV file")
    parser.add_argument("--deduplicate", action="store_true", help="Remove identical cleaned rows")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output file")
    args = parser.parse_args(argv)
    try:
        result = clean_csv(args.source, args.destination, deduplicate=args.deduplicate,
                           overwrite=args.overwrite)
    except (OSError, ValueError, csv.Error, UnicodeError) as error:
        print(f"table-tidy: {error}", file=sys.stderr)
        return 1
    print(f"Read {result['input_rows']} rows; wrote {result['output_rows']}; "
          f"removed {result['removed_rows']} duplicates.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
