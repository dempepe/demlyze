# ib-work section

Here we develop handy scripts to parse IB data.

## extr.py

Main parser, no business logic, only parses the IB CSV;

This is the parser of `work_now.py`.

samples:

```sh
./extr.py -s sample.csv -c 'Symbol,Transaction Type' # Provide these columns in ini format
./extr.py -s sample.csv -ec 'Symbol,Transaction Type,Description' -j # Provide all columns except those in json format
./extr.py -s sample.csv -c 'Symbol' -x # in ini without the var names
```

# work_now.py

The actual work is done here. We have predefined set of actions that do various things like:

- grouping, formatting, calculating, etc

For now:

- we don't have complete relay to extractor script

samples:

```sh
# List all types in the SCV
./work_now.py transaction_types -s sample.csv | jq

# List all Deposit transaction types
./work_now.py deposit -s sample.csv | jq
./work_now.py deposit -s sample.csv -e total | jq # the total sum of deposits

# List all purchases
./work_now.py buy -s sample.csv -e total
./work_now.py buy -s sample.csv

# List all dividends type
./work_now.py dividend -s sample.csv | jq
./work_now.py dividend -s sample.csv -e total # total sum accumulated by dividends
./work_now.py dividend -s sample.csv -e total_taxes # total sum of paid taxes

# adjustment types, usually in FX
./work_now.py adjustment -s sample.csv

# be careful here, you can see interest paid purchases different from your main acc currency:
# This could happen if your account is type Margin. On type Cash, the conversions are usually automatic:
./work_now.py debit_interest -e total -s sample.csv | jq
```
