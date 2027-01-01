---
description: "A worked inverse FORM example: the design point values and partial factors of a foundation settlement design for a target reliability index, in four cases."
---

# Inverse FORM Example: `FoundationSettlementDesign.py`

This page documents a `design` run that uses Inverse FORM to find the design point values and partial factors of a settlement design for a target reliability index of 2, in four design cases.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bsr_mult` and `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

**Inverse SORM:** Pass `--use-sorm` (or `-s`) to the `design` command to switch the solution algorithm from Inverse FORM to Inverse SORM. The example on this page was run without this flag (Inverse FORM). The problem file structure is identical for both methods.

## The Modeling Problem

A structure rests on a layer of sand over a normally consolidated clay layer of thickness `H`. The pressure of the structure compresses the clay, and the foundation settles as the clay consolidates. Ang and Tang (1984) take the consolidation settlement from Peck et al. (1974), neglecting secondary consolidation, as `S = Cc × H / (1 + e0) × log10((p0 + Δp) / p0)`. `Cc` is the compression index of the clay, `e0` its void ratio before loading, `p0` the initial effective overburden pressure at the middle of the clay layer, and `Δp` the pressure added by the structure. The problem groups these into two variables, the generalized flexibility factor `Y = Cc × H / (1 + e0)` and the pressure ratio `M = Δp / p0`, so that `S = Y × log10(1 + M)`, and multiplies the settlement by a model correction factor `N`. The design limits the settlement to 1 in, so the limit state function, in inches, is:

```python
g = 1 - N * Y * np.log10(1 + M)
```

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `N` | Model correction factor of the settlement formula | none | Normal | 1 | 0.1 | 0.10 |
| `M` | Ratio of the design pressure to the initial overburden pressure, `Δp / p0` | none | Normal | 0.05 | 0.0105 | 0.21 |
| `Y` | Generalized flexibility factor, `Cc × H / (1 + e0)` | in | Normal | 25.8 | 6.708 | 0.26 |

The variables are uncorrelated, and the table gives case 2. The four cases change the means of `M` and `Y` together, from (0.01, 126) to (0.50, 3.22): a stiffer clay under a larger pressure ratio, or a more flexible one under a smaller ratio. In every case the settlement at the mean values is about 0.55 in. Inverse FORM finds, for each case, the design point that gives a reliability index of 2 and the partial factors that a design check would apply to the means. The cases show how much the partial factors change when the means change by a factor of 50.

## Run Context

Problem module:

- [`problems/FoundationSettlementDesign.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FoundationSettlementDesign.py)

Recorded result set: `Foundation_Settlement_Design-bb301` (.xlsx, .json, .py) and `profile-bb301.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy design
```

## Plot Behavior For `design` Runs

Brinkpy does not generate plots as part of `design` runs (including Inverse FORM).
This keeps outputs manageable when multiple design cases are included in one run.

If you need plots, use the resulting design parameters in a follow-up `analyze` or `simulate` run and enable plot/report options there.

## Profile Customization

This example uses the `default` profile. Inverse FORM behavior can be adjusted in a custom profile through `reliability_options.form_xtol`, `form_gtol`, `form_maxiter`, and `form_random_start`. See [FORM and Inverse FORM Settings](../../profiles/profile-reference.md#form-and-inverse-form-settings). When using Inverse SORM (`--use-sorm`), the [SORM Settings](../../profiles/profile-reference.md#sorm-settings) also apply.

## Problem File Used

**Source:** Ang, A. H.-S., and Tang, W. H. (1984). *Probability Concepts in Engineering Planning and Design, Vol. II: Decision, Risk, and Reliability*. John Wiley and Sons. Example 6.24, p. 428.

## Extracted Results Worksheet Tables

For the meaning of each column, see [Results Tables Reference](../results-tables.md#design).

Run summary:

| Field | Value |
|---|---|
| Request ID | `88e8e39280bf4724a24c4ef8de7bb301` |
| Target beta | `2.000` |
| Target pf | `0.02275` |
| Cases | `1`, `2`, `3`, `4` |

The workbook repeats the following tables for each design case. On this page, the cases are combined into one table with a `case` column.

Case-by-case inverse FORM results:

| case | beta | pf | lsf_value | lsf_count | glsf_count | hlsf_count | beta_count | hbeta_count | nit | min_tries | min_method |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 2.000 | 0.02275 | −1.177e−3 | 6 | 6 | 6 | 6 | 6 | 6 | 1 | equality_constrained_sqp |
| 2 | 2.000 | 0.02275 | −3.227e−4 | 5 | 6 | 6 | 5 | 5 | 6 | 1 | equality_constrained_sqp |
| 3 | 2.000 | 0.02275 | −1.776e−3 | 6 | 6 | 6 | 5 | 5 | 6 | 1 | equality_constrained_sqp |
| 4 | 2.000 | 0.02275 | −8.712e−4 | 6 | 6 | 6 | 5 | 5 | 6 | 1 | equality_constrained_sqp |

Design point stochastic variables result (all cases):

| case | var_name | x | fractile | char_value | partial_factor |
|---|---|---:|---:|---:|---:|
| 1 | N | 1.07 | 0.5 | 1 | 1.07 |
| 1 | M | 0.01259 | 0.5 | 0.01 | 1.259 |
| 1 | Y | 172.3 | 0.5 | 126 | 1.367 |
| 2 | N | 1.07 | 0.5 | 1 | 1.07 |
| 2 | M | 0.06278 | 0.5 | 0.05 | 1.256 |
| 2 | Y | 35.35 | 0.5 | 25.8 | 1.37 |
| 3 | N | 1.071 | 0.5 | 1 | 1.071 |
| 3 | M | 0.1252 | 0.5 | 0.1 | 1.252 |
| 3 | Y | 18.26 | 0.5 | 13.3 | 1.373 |
| 4 | N | 1.075 | 0.5 | 1 | 1.075 |
| 4 | M | 0.6145 | 0.5 | 0.5 | 1.229 |
| 4 | Y | 4.477 | 0.5 | 3.22 | 1.39 |

Load and resistance partial factors:

- The workbook has no load and resistance partial factors table, because `FoundationSettlementDesign.py` sets `LSFreturnsLandR = False`. When the limit state function returns the load and resistance, the design results also include their partial factors (see [Load and Resistance Partial Factors](../results-tables.md#load-and-resistance-partial-factors)).

!!! note "Comparison with the book"
    Brinkpy's partial factors agree with the book's to within 0.4% in all four cases. The cases differ in the means of `M` and `Y`, and every partial factor uses the mean as its characteristic value (`fractiles` of 0.5):

    | case | mean of `M` | mean of `Y` | `M`, book | `M`, Brinkpy | `Y`, book | `Y`, Brinkpy | `N`, book | `N`, Brinkpy |
    |---|---:|---:|---:|---:|---:|---:|---:|---:|
    | 1 | 0.01 | 126 | 1.262 | 1.259 | 1.362 | 1.367 | 1.071 | 1.070 |
    | 2 | 0.05 | 25.8 | 1.258 | 1.256 | 1.367 | 1.370 | 1.071 | 1.070 |
    | 3 | 0.10 | 13.3 | 1.253 | 1.252 | 1.370 | 1.373 | 1.072 | 1.071 |
    | 4 | 0.50 | 3.22 | 1.228 | 1.229 | 1.391 | 1.390 | 1.075 | 1.075 |

Notes:

- This example demonstrates the `DesignProblem.cases` structure for running multiple reliability design scenarios in one command.
- Every case uses different case-level input statistics. `lsf_value` is close to zero in every case, so each design meets the target reliability (β = 2.0) exactly.
- The partial factors hardly change from case to case, about 1.07 for `N`, 1.23 to 1.26 for `M`, and 1.37 to 1.39 for `Y`, although the mean of `M` changes by a factor of 50 and that of `Y` by a factor of 39. In every case, the settlement at the mean values is about 0.55 in and the coefficients of variation are the same. `Y`, the flexibility of the clay, has the largest coefficient of variation, 0.26, and needs the largest partial factor.

## Recommended Authoring Pattern

1. Start with a single case, without `cases`, to validate setup and derivatives. Brinkpy then runs one case named `default`.
2. Add `cases` when you need scenario sweeps under a common target reliability.
