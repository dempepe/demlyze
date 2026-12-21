#!/usr/bin/env python3
"""
do.py - Execute actions on CSV data using extr_script as backend.

Usage:
    python do.py do_now -e command -s sample.csv
"""

import argparse
import json
import math
import subprocess
import sys

extr_script = 'extr.py'

def run_ib_lite(source):
    """Run extr_script and return JSON output."""
    cmd = ['python3', extr_script, '-s', source, '-j']

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return json.loads(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error running extr_script: {e.stderr}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON output: {e}", file=sys.stderr)
        sys.exit(1)


def ceil_float(value):
    """Return float rounded up to 2 decimal places."""
    return math.ceil(value * 100) / 100


def filter_by_transaction_type(rows, types):
    objects = []
    if not isinstance(types, list):
        types = [types]

    for type in types:
        for row in rows:
            if row['Transaction Type'] == type:
                objects.append(row)

    return objects


def transaction_types(source):
    rows = run_ib_lite(source)
    types = sorted(set(row['Transaction Type'] for row in rows))
    print(json.dumps(types))


def dividend(source, extra):
    """Execute command for each object from extr_script."""
    rows = run_ib_lite(source)
    dividend_objects = filter_by_transaction_type(rows, ['Dividend', 'Foreign Tax Withholding'])

    default_excludes = ['Quantity', 'Price']
    for obj in dividend_objects:
        for excl in default_excludes:
            del obj[excl]

    if extra == 'total':
        total_gross = 0
        total_net = 0
        for ob in dividend_objects:
            total_gross += float(ob['Gross Amount '])
            total_net += float(ob['Net Amount'])
        res = {
            "total_gross": ceil_float(total_gross),
            "total_net": ceil_float(total_net),
        }
        print(json.dumps(res))
    elif extra == 'total_taxes':
        total_taxes = 0
        for ob in dividend_objects:
            if ob['Transaction Type'] == 'Foreign Tax Withholding':
                total_taxes += float(ob['Net Amount'])
        res = {"total_taxes_paid_on_dividends": ceil_float(total_taxes)}
        print(json.dumps(res))
    elif extra == 'per_stock':
        stock_totals = {}
        for ob in dividend_objects:
            if ob['Transaction Type'] == 'Dividend':
                symbol = ob.get('Symbol', 'UNKNOWN')
                net_amount = float(ob['Net Amount'])
                stock_totals[symbol] = stock_totals.get(symbol, 0) + net_amount
        for symbol in stock_totals:
            stock_totals[symbol] = ceil_float(stock_totals[symbol])
        print(json.dumps(stock_totals))
    else:
        print(json.dumps(dividend_objects))


def adjustment(source, extra):
    rows = run_ib_lite(source)
    objects = filter_by_transaction_type(rows, 'Adjustment')
    print(json.dumps(objects))


def debit_interest(source, extra):
    rows = run_ib_lite(source)
    objects = filter_by_transaction_type(rows, 'Debit Interest')

    if extra == 'total':
        total_gross = 0
        total_net = 0
        for ob in objects:
            total_gross += float(ob['Gross Amount '])
            total_net += float(ob['Net Amount'])
        res = {
            "total_gross": ceil_float(total_gross),
            "total_net": ceil_float(total_net),
        }
        print(json.dumps(res))
    else:
        print(json.dumps(objects))


def deposit(source, extra):
    rows = run_ib_lite(source)
    objects = filter_by_transaction_type(rows, 'Deposit')
    if extra == None:
        print(json.dumps(objects))
        return

    if extra == 'total':
        total_net = 0
        for ob in objects:
            total_net += float(ob['Net Amount'])
        res = {
            "total_net": ceil_float(total_net),
        }
        print(json.dumps(res))
        return



def buy(source, extra):
    rows = run_ib_lite(source)
    objects = filter_by_transaction_type(rows, 'Buy')
    if extra == None:
        print(json.dumps(objects))
        return

    
    if extra == 'total':
        total_net = 0
        total = {}
        for ob in objects:
            total[ob['Price Currency']] = 0

        for ob in objects:
           total[ob['Price Currency']] += float(ob['Net Amount'])

        total[ob['Price Currency']] = ceil_float(total[ob['Price Currency']])
        print(json.dumps(total))
        return


def main():
    parser = argparse.ArgumentParser(
        description='Execute actions on CSV data using extr_script as backend.'
    )
    parser.add_argument(
        'command',
        choices=['transaction_types', 'buy', 'dividend', 'deposit', 'adjustment', 'debit_interest'],
        help='Command to execute'
    )
    parser.add_argument(
        '--source', '-s',
        required=True,
        help='Path to the CSV file'
    )
    parser.add_argument(
        '--extra', '-e',
        help='Additional artifact for specific command'
    )

    args = parser.parse_args()
    agr_command = args.command.lower()

    if agr_command == 'transaction_types':
        transaction_types(source=args.source)

    if agr_command == 'buy':
        buy(source=args.source, extra=args.extra)
    
    if agr_command == 'dividend':
        dividend(source=args.source, extra=args.extra)

    if agr_command == 'deposit':
            deposit(source=args.source, extra=args.extra)

    if agr_command == 'adjustment':
        adjustment(source=args.source, extra=args.extra)

    if agr_command == 'debit_interest':
        debit_interest(source=args.source, extra=args.extra)



if __name__ == '__main__':
    main()
