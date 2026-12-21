# <>

## better lists:

- create new sheet named List
- every list is a colimn, so make one
- then on the target sheet, select a column
- Data > Data Validation > Dropdown from a range
- And define the list like this:
- Lists!A1:A8

In 'History', the columns are:
B: stock ticker
F: currency

## fetch from another sheet and populate all
- in example below: make sure you apply on A4 and all below are empty
=ARRAYFORMULA(IF(A4:A="","",XLOOKUP(A4:A,History!B:B,History!F:F,"Not found")))

- now the current price:
=MAP(A3:A, LAMBDA(ticker, IF(ticker="", "", GOOGLEFINANCE(ticker, "price"))))

- before the current price:
=if(isblank(A3), "", GOOGLEFINANCE(A3, "Price"))

## totals

