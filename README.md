# Supply Chain Analytics Toolkit
[![Python Tests](https://github.com/TheGeorgeJr11/supply-chain-analytics-portfolio/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/TheGeorgeJr11/supply-chain-analytics-portfolio/actions/workflows/tests.yml)

A Python-based decision-support toolkit for inventory planning, warehouse operations, demand forecasting and procurement. It translates supply chain management concepts into reusable calculations, with an interactive command-line interface, synthetic datasets and automated tests.

**7 analytical modules · 270 automated test methods · No third-party Python dependencies**

## Business applications

| Module | Business question |
| --- | --- |
| Economic Order Quantity (EOQ) | How much should we order? |
| Safety Stock | How much buffer inventory should we maintain? |
| Reorder Point | When should we replenish inventory? |
| ABC Inventory Analysis | Which products warrant closer inventory control? |
| Warehouse KPI Analysis | How efficiently is the warehouse operating? |
| Demand Forecasting | What demand should we anticipate next period? |
| Supplier Performance Analysis | Which comparable supplier scores highest against our priorities? |

## Quick start

Compatible with Python 3.10, 3.11, 3.12, 3.13 and 3.14, verified through GitHub Actions on Ubuntu Linux.

All 270 automated tests passed across all five Python versions, representing 1,350 successful test executions.

Developed in Visual Studio Code using Git and GitHub. No external Python packages are required.

Open a terminal in the repository directory and run:

```bash
python toolkit.py
```

On Windows, if Python is available through the `py` launcher, use `py toolkit.py` instead. Run from the repository directory so the sample CSV filenames resolve correctly.

```text
SUPPLY CHAIN ANALYTICS TOOLKIT

1. Economic Order Quantity (EOQ)
2. Safety Stock Calculator
3. Reorder Point Calculator
4. ABC Inventory Analysis
5. Warehouse KPI Analysis
6. Demand Forecasting
7. Supplier Performance Analysis
0. Exit Toolkit
```

Choose a number, enter the requested inputs, then press Enter to return to the menu. Select `0` to exit. Invalid menu selections are handled without terminating the application. Each analytical module can also be executed independently, for example `python eoq_calculator.py`.

## Analytical methods and examples

### 1. Economic Order Quantity

EOQ minimises the theoretical annual ordering and holding costs under the classical inventory model.

- EOQ = sqrt(2 × annual demand × ordering cost / annual holding cost per unit)
- Orders per year = annual demand / EOQ
- Average cycle inventory = EOQ / 2
- Total relevant annual cost = annual ordering cost + annual holding cost

Example: annual demand 10,000 units, ordering cost 50 per order, annual holding cost 2 per unit.

| Output | Result |
| --- | ---: |
| EOQ | 707.11 units |
| Orders per year | 14.14 |
| Average cycle inventory | 353.55 units |
| Annual ordering cost | 707.11 |
| Annual holding cost | 707.11 |
| Total relevant annual cost | 1,414.21 |

Assumes constant demand and costs, instantaneous batch replenishment and no stockouts. Purchase costs, quantity discounts and order-size constraints are excluded. Fractional quantities are theoretical planning values; monetary inputs must use consistent currency.

### 2. Safety Stock

Estimates buffer inventory for variable demand and fixed supplier lead time.

- Safety stock = Z × daily demand standard deviation × sqrt(lead time in days)
- Z is the standard normal quantile for the target cycle service level.
- Expected lead-time demand = average daily demand × lead time
- Theoretical reorder point = expected lead-time demand + calculated safety stock

Example: daily demand 100 units, daily demand standard deviation 20 units, lead time 5 days and target cycle service level 95%.

| Output | Result |
| --- | ---: |
| Z-score | 1.6449 |
| Expected lead-time demand | 500 units |
| Calculated safety stock | 73.56 units |
| Recommended safety stock | 74 units |
| Recommended reorder point | 574 units |

Assumes independent daily demand with stable variability, approximately normal lead-time demand and fixed lead time. Supported cycle service levels are 50% to below 100%; a target is not a guarantee of realised service performance.

### 3. Reorder Point

Determines whether replenishment should be triggered based on inventory position rather than stock on hand alone.

- Reorder point = average daily demand × lead time + safety stock
- Inventory position = stock on hand + incoming stock − backorders
- Inventory gap = inventory position − recommended reorder point
- Reorder when inventory position is at or below the recommended reorder point.

Example: daily demand 100 units, lead time 5 days, safety stock 74 units, stock on hand 450, incoming stock 100 and backorders 20.

| Output | Result |
| --- | ---: |
| Recommended reorder point | 574 units |
| Inventory position | 530 units |
| Inventory gap | −44 units |
| Recommendation | REORDER NOW |

The inventory gap is not the recommended order quantity. The model assumes continuous inventory monitoring and accurately recorded stock, incoming orders and backorders. Shipment arrival timing, capacity and supplier minimum order quantities are not modelled.

**Rounding convention:** Safety stock and reorder point recommendations are each rounded upward to whole units. For consistent theoretical calculations across modules, use the unrounded `safety_stock` value returned by `calculate_safety_stock()` in `calculate_reorder_point()`. Using the rounded safety stock recommendation instead may raise the final threshold by one unit. The CLI displays calculated safety stock to two decimals, so use the Python function when full precision is needed.

### 4. ABC Inventory Analysis

Classifies products by annual consumption value (annual demand × unit cost), ranking highest values first. Equal values are ordered by product ID. Classification uses cumulative value share **before** adding the current product: A below 80%, B from 80% to below 95%, and C from 95% onward or for zero-value products.

Sample file: `sample_inventory.csv`

| Class | Products | Annual consumption value | Share |
| --- | ---: | ---: | ---: |
| A | 2 | 80,000 | 80% |
| B | 2 | 15,000 | 15% |
| C | 1 | 5,000 | 5% |
| Total | 5 | 100,000 | 100% |

Required columns: `product_id`, `product_name`, `annual_demand`, `unit_cost`.

Identifiers must be unique and non-empty; demand and cost must be finite and non-negative, with positive total consumption value. Actual category shares may differ from thresholds. Equal-value products can fall into different categories, and floating-point precision may affect exact boundary cases. Product criticality, profitability and supply risk are not considered.

### 5. Warehouse KPI Analysis

Aggregates operational data across reporting dates, calculating rates from total numerators and denominators rather than averaging daily percentages. A zero denominator produces `N/A`.

Sample file: `sample_warehouse.csv` (seven synthetic daily records).

| KPI | Definition | Sample result |
| --- | --- | ---: |
| Orders dispatched | Total dispatched orders | 9,020 |
| On-time dispatch rate | On-time dispatches / dispatches | 97.98% |
| Picking accuracy | Correctly picked units / units picked | 99.57% |
| Picking productivity | Units picked / picking labour hours | 150.33 units/hour |
| Order fulfilment rate | Fulfilled orders / received orders | 96.47% |
| Labour cost per dispatched order | Total labour cost / dispatches | 1.24 |

Percentage metrics are multiplied by 100. Labour costs use a consistent currency.

Required columns: `date`, `orders_received`, `orders_dispatched`, `orders_dispatched_on_time`, `orders_fulfilled`, `units_picked`, `picking_errors`, `picking_labour_hours`, `total_labour_cost`.

Dates must be unique, counts whole and non-negative, and related quantities logically consistent. Fulfilled orders refer to the same defined daily workload as received orders; cross-day backlog fulfilment is not modelled. Picking errors represent incorrectly picked units. On-time dispatch measures dispatched orders only, not overdue orders still awaiting dispatch. Missing reporting dates are not automatically filled.

### 6. Demand Forecasting

Compares three one-period-ahead forecasting methods:

- **Naive:** most recent actual demand.
- **Simple moving average:** mean of the latest specified number of observations.
- **Simple exponential smoothing:** updated level = alpha × actual demand + (1 − alpha) × previous level; initial level equals the first observation.

Historical forecasts use earlier observations only. Methods are compared over the same evaluation periods, starting after the initial moving average window. The method with the lowest historical mean absolute error (MAE) is recommended. Exact ties follow the method order above.

Sample file: `sample_demand.csv` (11 synthetic monthly observations). Use window `3` and alpha `0.3`.

| Metric | Naive | Moving average | Exponential smoothing |
| --- | ---: | ---: | ---: |
| MAE | 106.25 | 116.67 | 161.27 |
| RMSE | 115.92 | 133.59 | 174.01 |
| MAPE | 7.88% | 8.48% | 11.74% |
| Bias | −68.75 | −116.67 | −161.27 |
| Next-period forecast | 1,600.00 | 1,483.33 | 1,423.05 |

Recommended illustrative forecast: **1,600 units**, using the naive method. MAE is mean absolute error; RMSE is root mean squared error; MAPE is mean absolute percentage error, excluding zero actual demand; bias is mean forecast minus actual. MAPE is unavailable if all evaluation actuals are zero.

Required columns: `date`, `demand`. Demand must be finite and non-negative; dates unique. The window must be a positive integer with at least one additional observation, and alpha must be greater than zero and at most one.

Supported sequences are consecutive daily, weekly, or monthly observations (same calendar day or month-end). Records are sorted before interval validation. Frequency is inferred, so missing periods cannot always be detected if the remaining records resemble another supported frequency. The module does not model explicit trends, seasonality, external factors or prediction intervals. Method selection uses historical rolling evaluation, not an independent final holdout; historical accuracy does not guarantee future performance.

### 7. Supplier Performance Analysis

Compares suppliers using a configurable weighted scorecard. Custom finite, non-negative weights are normalised to sum to one, and suppliers are ranked by unrounded weighted scores, with supplier ID breaking exact ties.

| Criterion | Scoring rule | Default weight |
| --- | --- | ---: |
| Cost | Lowest unit cost / supplier unit cost × 100 | 30% |
| Delivery | On-time deliveries / delivered orders × 100 | 25% |
| Quality | Non-defective units / received units × 100 | 25% |
| Lead time | Shortest lead time / supplier lead time × 100 | 10% |
| Fulfilment | Delivered orders / placed orders × 100 | 10% |

Sample file: `sample_suppliers.csv`. Enter `y` to use default weights.

| Rank | Supplier | Weighted score / 100 |
| ---: | --- | ---: |
| 1 | Alpha Supplies | 93.93 |
| 2 | Gamma Industries | 93.69 |
| 3 | Beta Trading | 90.07 |
| 4 | Delta Distribution | 86.71 |

Alpha ranks highest despite Beta offering the lowest unit cost. The small margin over Gamma illustrates why weight sensitivity and due diligence matter.

Required columns: `supplier_id`, `supplier_name`, `unit_cost`, `orders_placed`, `orders_delivered`, `on_time_deliveries`, `units_received`, `defective_units`, `average_lead_time_days`.

Compare equivalent products, commercial terms, units, currencies and reporting cohorts. IDs must be unique, counts whole and consistent, and numerical inputs finite and non-negative. Cost, lead time, orders placed, orders delivered and units received must be positive. Suppliers with zero deliveries or receipts cannot be evaluated by this version. Cost and lead-time scores depend on the comparison group. Total landed cost, compliance, financial health, sustainability and wider supply risk are not modelled. A ranking is not purchasing authorisation.

## Software architecture and data validation

`toolkit.py` routes menu selections to the seven independent modules. Calculation functions are reusable independently of their interactive interfaces. The four CSV-based modules use `csv_utils.py` for shared structural validation before their own business-rule checks.

The CSV loader supports UTF-8 with or without a byte-order mark, quoted fields and additional named columns. It rejects missing or duplicate headers, blank headers, missing or extra fields, blank required values, empty datasets and malformed CSV detected by the parser. Required header names are exact. Use the supplied sample files as templates.

## Testing and quality assurance

Run the complete suite from the project directory:

```bash
python -m unittest discover -v
```

For a compact summary, use `python -m unittest discover -q`.

| Test group | Test methods |
| --- | ---: |
| EOQ | 13 |
| Safety stock | 19 |
| Reorder point | 20 |
| ABC analysis | 25 |
| Warehouse KPIs | 32 |
| Demand forecasting | 38 |
| Supplier analysis | 42 |
| Shared CSV validation | 21 |
| QA regression tests | 12 |
| CSV integration tests | 20 |
| Numerical accuracy and consistency | 14 |
| Unified interface tests | 14 |
| **Total** | **270** |

The latest developer-reported local run passed all 270 tests. Final release verification is pending. Tests cover representative calculations, validation, regressions, CSV integration and menu routing using mocked inputs. All seven tools have also been manually exercised through the unified menu. Passing tests does not guarantee correctness under all inputs or business conditions.

## Project structure

```text
supply-chain-analytics-toolkit/
├── toolkit.py
├── csv_utils.py
├── eoq_calculator.py
├── safety_stock_calculator.py
├── reorder_point_calculator.py
├── abc_analysis.py
├── warehouse_kpi_analysis.py
├── demand_forecasting.py
├── supplier_analysis.py
├── sample_inventory.csv
├── sample_warehouse.csv
├── sample_demand.csv
├── sample_suppliers.csv
├── test_eoq_calculator.py
├── test_safety_stock_calculator.py
├── test_reorder_point_calculator.py
├── test_abc_analysis.py
├── test_warehouse_kpi_analysis.py
├── test_demand_forecasting.py
├── test_supplier_analysis.py
├── test_csv_utils.py
├── test_qa_regressions.py
├── test_csv_integration.py
├── test_numerical_accuracy.py
├── test_toolkit.py
├── .gitignore
└── README.md
```

## Scope and responsible use

This is an independent educational portfolio project, not a production ERP, WMS or automated purchasing system. All sample datasets are synthetic; no confidential employer or customer data is included. Calculations use floating-point arithmetic, and extreme numerical inputs may exceed supported ranges. Real business decisions require validated data, appropriate model assumptions and professional judgement.

## Author

**Akhil George**  
MSc Procurement, Logistics and Supply Chain Management — University of Salford, United Kingdom.

Professional background in UK warehouse operations, e-commerce fulfilment and operational team coordination. Developed this independent portfolio project with AI-assisted coding and iterative local testing to apply supply chain knowledge to practical analytical problems.

## Project status and licence

**Status:** Published - 6 December 2026.

All seven analytical modules and the unified command-line interface are implemented. All 270 automated tests passed during final local verification, including testing of the exported portfolio copy.

The project is released under the [MIT Licence](LICENSE).

[View the public GitHub repository](https://github.com/TheGeorgeJr11/supply-chain-analytics-portfolio).
## Application demonstrations

The following screenshots show actual application output using synthetic sample datasets.

### Main application menu

Access all seven analytical modules through a unified command-line interface.

![Supply Chain Analytics Toolkit main menu](screenshots/main-menu.png)

### Warehouse KPI analysis

Evaluate warehouse productivity, dispatch performance, picking accuracy, order fulfilment and labour costs.

![Warehouse KPI analysis results](screenshots/warehouse-kpi.png)

### Supplier performance analysis

Compare suppliers using weighted criteria covering cost, delivery, quality, lead time and fulfilment.

![Supplier performance analysis results](screenshots/supplier-performance.png)
