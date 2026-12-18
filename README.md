# IA 418 Lab One: Credit Card Fraud Pattern Analysis

Code for a university lab on detecting card fraud: card testing, card-not-present fraud and account takeover.

## Datasets
| | Dataset | Source |
|---|---|---|
| A | ULB credit card fraud (real, anonymised) | [Kaggle: mlg-ulb/creditcardfraud](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) |
| B | Lab transaction log (**simulated**) | Created by `make_log.py` in this repository |
| C | IBM credit card transactions (simulated by IBM), October 2019 | [Kaggle: ealtman2019/credit-card-transactions](https://www.kaggle.com/datasets/ealtman2019/credit-card-transactions) |

Dataset A has no card numbers, IP addresses, locations or merchant categories, so dataset B was simulated to cover those fields. All banks in it are fictional and all IP addresses come from ranges reserved for testing (RFC 5737 and RFC 2544). The three attacks in it were planted on purpose so the detection methods could be tested.

## Rebuild dataset B
```
pip install pandas numpy
python make_log.py
```
The script uses a fixed random seed, so it always produces the same `data/transactions_log.csv` and `data/bin_table.csv` that are included here.

## Run the notebook
Download datasets A and C from the links above and place them in `data/` as `creditcard.csv` and `ibm_oct2019.csv` (October 2019 rows of the IBM file). Then open `IA418_Lab1.ipynb` in Jupyter and run the cells in order.
