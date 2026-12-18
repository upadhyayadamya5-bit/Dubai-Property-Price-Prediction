# Dubai Property Price Prediction

Predicts Dubai residential sale prices from Dubai Land Department (DLD) transaction data, with a Streamlit app for estimates.

**Live app:** https://dubai-property-price.streamlit.app/

![App](images/app_screenshot.png)

## Business question
How accurately can past transaction data predict what a property will sell for, and what drives price (size, area, off-plan vs ready)?

## Data
DLD transactions (Kaggle: "Dubai Real Estates 1969-2023"). Used the first 500,000 rows, filtered to residential sales (Unit and Villa) from 2015 to 2023, leaving about 168,000 sales.

## Approach
- Kept only sales ("Sell" and "Sell - Pre registration") and flagged off-plan sales
- Removed invalid values and the top and bottom 1% of price per sqm
- Predicted log(price) with Ridge, XGBoost and Random Forest
- Added a "last year's median price per sqm by area" feature
- Excluded price per sqm from the inputs to avoid data leakage

## Results
| Test | Median % error | R² |
|---|---|---|
| Random split (optimistic) | 7.3% | 0.84 |
| Train 2015-2022, test 2023 | 18.3% | 0.77 |
| Same, with last-year area price feature | **17.0%** | 0.74 |
| Ridge baseline (time split) | 19.8% | 0.46 |

The random split overstates accuracy, because similar sales from the same period appear in both train and test. The time-based split is the honest number.

## What drives price
![SHAP](images/shap_summary.png)

Most predictive power comes from the area's price level scaled by unit size. Off-plan status is the next strongest driver.

## Charts
![Price by bedrooms](images/price_by_bedrooms.png)

## Limitations
- Tree models can't predict beyond prices seen in training, so the model underestimates in fast-rising markets (2022-2023)
- Only the first 500,000 rows were used, not the full file
- The app fills metro, mall and master project as "unknown", so it is less precise than the full model
- Estimates only, not valuations

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```