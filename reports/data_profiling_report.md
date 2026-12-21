# Data Profiling Report (raw data)


## customers
- Records: **215**, Columns: **6**
- Fully duplicate rows: **0**
- Duplicate `customer_id` values: **15**

|                   |   missing |   missing_% |   unique | inferred_dtype   |
|:------------------|----------:|------------:|---------:|:-----------------|
| customer_id       |         0 |        0    |      200 | string           |
| customer_name     |         5 |        2.33 |      124 | string           |
| Email             |         0 |        0    |      209 | string           |
| City              |         4 |        1.86 |        9 | string           |
| State             |         0 |        0    |        9 | string           |
| registration_date |         0 |        0    |      186 | string           |

## products
- Records: **41**, Columns: **5**
- Fully duplicate rows: **1**
- Duplicate `product_id` values: **1**

|               |   missing |   missing_% |   unique | inferred_dtype   |
|:--------------|----------:|------------:|---------:|:-----------------|
| product_id    |         0 |        0    |       40 | string           |
| product_name  |         0 |        0    |       40 | string           |
| category      |         2 |        4.88 |        6 | string           |
| unit_price    |         0 |        0    |       40 | string           |
| supplier_name |         3 |        7.32 |        6 | string           |

## stores
- Records: **5**, Columns: **5**
- Fully duplicate rows: **0**
- Duplicate `store_id` values: **0**

|               |   missing |   missing_% |   unique | inferred_dtype   |
|:--------------|----------:|------------:|---------:|:-----------------|
| store_id      |         0 |           0 |        5 | string           |
| store_name    |         0 |           0 |        5 | string           |
| city          |         0 |           0 |        5 | string           |
| state         |         0 |           0 |        5 | string           |
| store_manager |         0 |           0 |        5 | string           |

## sales
- Records: **5060**, Columns: **9**
- Fully duplicate rows: **59**
- Duplicate `transaction_id` values: **60**

|                  |   missing |   missing_% |   unique | inferred_dtype   |
|:-----------------|----------:|------------:|---------:|:-----------------|
| transaction_id   |         0 |        0    |     5000 | string           |
| customer_id      |        20 |        0.4  |      181 | string           |
| product_id       |         0 |        0    |       41 | string           |
| store_id         |         0 |        0    |        6 | string           |
| transaction_date |         4 |        0.08 |      766 | string           |
| quantity         |        41 |        0.81 |       10 | string           |
| unit_price       |        40 |        0.79 |       42 | string           |
| discount         |        30 |        0.59 |      359 | string           |
| payment_mode     |        20 |        0.4  |        4 | string           |

## Invalid values in sales

|                                     |   rows |
|:------------------------------------|-------:|
| quantity not numeric (non-null)     |     10 |
| quantity <= 0                       |     60 |
| quantity missing                    |     41 |
| unit_price <= 0                     |     50 |
| unit_price missing                  |     40 |
| discount < 0                        |     26 |
| discount > quantity*unit_price      |    104 |
| discount missing                    |     30 |
| transaction_date not ISO yyyy-mm-dd |     41 |

## Customer emails
- Invalid / missing emails: **10**
- City spellings found: ['Bengaluru', 'Bombay', 'Chennai', 'Delhi', 'Hyderabad', 'Mumbai', 'New Delhi', 'bangalore', 'hyderabad']