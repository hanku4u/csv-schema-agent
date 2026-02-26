#!/usr/bin/env python3
"""
Main entry point for CSV Schema Agent.
"""
import asyncio
import argparse
from pathlib import Path
from agent import process_csv
from schema import SCHEMAS


def main():
    parser = argparse.ArgumentParser(
        description='Validate and auto-correct CSV files using Pydantic AI'
    )
    parser.add_argument(
        'csv_file',
        type=str,
        help='Path to the CSV file to process'
    )
    parser.add_argument(
        '--schema',
        type=str,
        default='user',
        choices=list(SCHEMAS.keys()),
        help=f'Schema to validate against (available: {", ".join(SCHEMAS.keys())})'
    )
    
    args = parser.parse_args()
    
    # Check if file exists
    if not Path(args.csv_file).exists():
        print(f"Error: File not found: {args.csv_file}")
        return 1
    
    print(f"Processing {args.csv_file} with schema '{args.schema}'...\n")
    
    # Run the agent
    result = asyncio.run(process_csv(args.csv_file, args.schema))
    print("\n" + "="*80)
    print("AGENT RESULT")
    print("="*80)
    print(result)
    
    return 0


if __name__ == "__main__":
    exit(main())
