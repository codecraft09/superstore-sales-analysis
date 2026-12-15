# Data

**File:** `Sample - Superstore.csv` (9,994 rows, 21 columns, orders from 2014 to 2017)

This is the widely used Sample Superstore dataset, originally distributed as a sample dataset by Tableau and also available on Kaggle.
It is included here so the project runs out of the box. If you prefer, you can replace it with a fresh download from Kaggle.

## Columns

Row ID, Order ID, Order Date, Ship Date, Ship Mode, Customer ID, Customer Name, Segment,
Country, City, State, Postal Code, Region, Product ID, Category, Sub-Category,
Product Name, Sales, Quantity, Discount, Profit

## Note

Load it with `encoding="latin1"`:

```python
df = pd.read_csv("data/Sample - Superstore.csv", encoding="latin1")
```

The cleaned version is written to `outputs/superstore_cleaned.csv` when you run `python src/analysis.py`.
