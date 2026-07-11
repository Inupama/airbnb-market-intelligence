# Decision Log

This document records the key engineering decisions made throughout the project together with the reasoning behind each decision.

---

## Decision 1 - Dataset Selection

### Decision

The Amsterdam Inside Airbnb dataset was selected.

### Reason

Amsterdam contains a large number of listings and reviews while remaining computationally manageable. The dataset also includes listings, calendar availability, reviews, and neighbourhood information required for the assignment.

---

## Decision 2 - Missing Values

### Decision

Missing values were not automatically imputed.

### Reason

Missing review scores indicate that a listing has not yet been reviewed and therefore represent genuine missing information.

Missing bedroom values were retained because there was no reliable business rule to infer them.

Zero values were only used where zero has real business meaning.

---

## Decision 3 - Duplicate Records

### Decision

Duplicate primary keys were removed whenever detected.

### Reason

Duplicate identifiers would violate entity integrity and could distort summary statistics.

---

## Decision 4 - Calendar Records

### Decision

Calendar records referring to listings that no longer exist were removed.

### Reason

These orphan records cannot be linked to any valid listing and would reduce referential integrity.

---

## Decision 5 - Review Records

### Decision

Review records referring to missing listings were removed.

### Reason

Reviews without a valid listing cannot be analysed correctly.

---

## Decision 6 - Occupancy Proxy

### Decision

Occupancy was estimated using calendar availability.

### Reason

Inside Airbnb does not provide booking information.

Unavailable dates may represent bookings, host blocked dates or inactive inventory.

Therefore an occupancy proxy was calculated instead of actual occupancy.

---

## Decision 7 - Revenue Proxy

### Decision

Estimated revenue was calculated using

Listing Price × Unavailable Days

### Reason

Daily transaction values are unavailable.

The calculated value is therefore an analytical proxy rather than actual revenue.

---

## Decision 8 - Database

### Decision

DuckDB was selected as the analytical database.

### Reason

DuckDB provides excellent analytical SQL performance while requiring no server installation.

It integrates naturally with pandas.

---

## Decision 9  - Statistical Tests

### Decision

The Mann–Whitney U test was selected.

### Reason

Airbnb prices and ratings are not normally distributed.

The Mann–Whitney U test is appropriate for comparing two independent groups without assuming normality.

---

## Decision 10 - Outlier Treatment

### Decision

Extreme prices were excluded only from visualisations.

### Reason

Outliers remain valuable observations and were retained in the analytical dataset.

Only the charts were limited to the 99th percentile to improve readability.