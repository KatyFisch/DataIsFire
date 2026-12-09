# SNOMED CT cohort queries (ECL)

Expression Constraint Language (ECL) queries that define patient cohorts by meaning, not by exact code.
Run them in the **Expression Constraint Language** tab of the [SNOMED CT Browser](https://browser.ihtsdotools.org) (International Edition).

## 1. Any pneumonia

```
<< 233604007 |Pneumonia|
```

- Concepts returned: 189
- Matches in our data: Erika (pat-001), via `385093006 |Community acquired pneumonia|`, a descendant of Pneumonia

## 2. Any diabetes except type 1

```
<< 73211009 |Diabetes mellitus| MINUS << 46635009 |Diabetes mellitus type 1|
```

- Concepts returned: 97
- Matches in our data: Max (pat-002), via `44054006 |Diabetes mellitus type 2|`

## 3. Findings in the lung

```
<< 404684003 |Clinical finding| : 363698007 |Finding site| = << 39607008 |Lung structure|
```

- Concepts returned: 1453
- Matches in our data: Erika (pat-001), because Community acquired pneumonia has Finding site = Lung structure
