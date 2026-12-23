# Data

This project uses the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle. The raw files are not in this repository.

1. Download the dataset from Kaggle (a free account is needed).
2. Unzip the CSV files into `data/raw/`.
3. Run `python src/build_db.py`. It stops with an error if a main file doesn't have the expected number of rows.

The dataset is shared under CC BY-NC-SA 4.0: credit Olist, no commercial use, and share anything derived from the data under the same terms. That covers the result tables, charts and dashboard here. Check the Kaggle page for the current terms before reusing them.
