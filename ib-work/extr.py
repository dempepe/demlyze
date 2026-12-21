#!/usr/bin/env python3
"""
ib-lite.py - A simple CSV processor that can filter columns and output as INI or JSON.

Usage:
    python ib-lite.py --source file.csv --columns col1,col2,col3
    python ib-lite.py --source file.csv --exclude-columns col1,col2
    python ib-lite.py -s file.csv -c "col1,col2, col named with spaces" -j
"""

import argparse
import csv
import json
import sys


def parse_columns(column_str):
    """Parse comma-separated columns, trimming whitespace from each column name."""
    if not column_str:
        return []
    return [col.strip() for col in column_str.split(',')]


def main():
    parser = argparse.ArgumentParser(
        description='Process CSV files with column filtering and JSON/INI output.'
    )
    parser.add_argument(
        '--source', '-s',
        required=True,
        help='Path to the CSV file'
    )
    parser.add_argument(
        '--columns', '-c',
        help='Comma-separated list of columns to include (default: all columns)'
    )
    parser.add_argument(
        '--exclude-columns', '-ec',
        help='Comma-separated list of columns to exclude'
    )
    parser.add_argument(
        '-j', '--json',
        action='store_true',
        help='Output in JSON format (default: INI-style)'
    )
    parser.add_argument(
        '-x', '--strip',
        action='store_true',
        help='Strip whitespace from values'
    )

    args = parser.parse_args()

    # Parse column lists
    include_cols = parse_columns(args.columns)
    exclude_cols = parse_columns(args.exclude_columns)
    default_excludes = ['Transaction History', 'Header', 'Account']
    

    # Read CSV file
    try:
        with open(args.source, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            fieldnames = [x for x in reader.fieldnames if x not in default_excludes] or []

            # Determine which columns to include
            if include_cols:
                # Filter to only specified columns (valid ones that exist in CSV)
                cols_to_use = [col for col in include_cols if col in fieldnames]
            else:
                cols_to_use = list(fieldnames)

            # Remove excluded columns
            if exclude_cols:
                cols_to_use = [col for col in cols_to_use if col not in exclude_cols]

            # Read and process rows
            rows = []
            for row in reader:
                filtered_row = {col: row[col] for col in cols_to_use if col in row}
                rows.append(filtered_row)

    except FileNotFoundError:
        print(f"Error: File not found: {args.source}", file=sys.stderr)
        sys.exit(1)
    except csv.Error as e:
        print(f"Error reading CSV: {e}", file=sys.stderr)
        sys.exit(1)

    # Output results
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        if include_cols or exclude_cols:
            # One line per row with only selected columns
            for row in rows:
                if args.strip:
                    parts = [f"{value}" for key, value in row.items()]
                else:
                    parts = [f"{key}={value}" for key, value in row.items()]
                print(','.join(parts))
        else:
            # Default: print all rows as-is (INI-style)
            for i, row in enumerate(rows):
                print(f"[row{i}]")
                for key, value in row.items():
                    print(f"{key}={value}")
                print()


if __name__ == '__main__':
    main()
