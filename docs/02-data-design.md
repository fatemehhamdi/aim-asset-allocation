# Task 2 — Data design draft

## Research decision

The introduction proposes dynamically allocating capital across assets. The corresponding model output is a portfolio weight for each asset at each decision date. The market universe, base currency, rebalancing frequency, and return horizon are open.

## Proposed data structure

Start with a long-format table of daily observations. Each row represents one asset on one trading date. Daily observations can support a weekly or monthly decision schedule after we choose it.

| Field | Definition |
| --- | --- |
| `asset_id` | Project identifier for a specific instrument or series. The asset catalog records its ticker or series code, market, asset class, and source. |
| `trade_date` | Session date in the source market's calendar. Together with `asset_id`, it uniquely identifies an observation in the research dataset. |
| `value` | Closing price, adjusted closing price, or index level. The asset catalog states the exact measure and its treatment of distributions and splits. |
| `currency` | Currency underlying the price or index series. Returns will be expressed in a common base currency before cross-market comparisons. |

Store the source and download date alongside each extract. Document the source's availability timing before building features. The observations available at the time of a decision will supply the model inputs. Returns realized after simulated execution will supply portfolio rewards and evaluation data.

## Before collecting a sample

1. Choose whether the first version covers Iranian markets, global markets, or both. Set the base currency for that scope.
2. Identify an investable instrument or a documented proxy for each exposure. Check common historical coverage, price adjustments, and market calendars against the source documentation.
3. Set the decision and execution schedule and the return horizon. Verify a small extract for unique keys, missing observations, and consistent return calculations.
