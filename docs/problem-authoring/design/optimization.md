---
title: "Objective Optimization Example: MemberDesignDeadLive.py"
description: "A worked reliability-based design optimization example that minimizes a design objective function subject to a target reliability index with brinkpy design."
---

# Objective Optimization Example: `MemberDesignDeadLive.py`

This page documents a full `design` run where the objective function is minimized subject to a target reliability constraint.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - Advanced solver diagnostics (for example `br_mult`, `lsf_mult`, and `bnds_mult` Lagrange multipliers) are included in the Excel/JSON result files and are not shown in the tables below.

**SORM-based reliability constraint:** Pass `--use-sorm` (or `-s`) to the `design` command to use SORM-based reliability instead of FORM-based reliability when matching the optimization result to the target reliability. The problem file structure is identical for both methods.

## The Modeling Problem

A structural member has a cross section of area `z` in m², the design variable, and a material strength `R`. It carries a permanent load `G`, such as the weight of the structure, and a variable load `Q`, such as a load from use, snow or wind. The member fails when the load exceeds its resistance, the strength times the area:

```text
g = z R - G - Q
```

The design finds the smallest area `z` that reaches a reliability index of 3.8. The variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `R` | Material strength | kN/m² | Lognormal | 1 | 0.15 | 0.15 |
| `G` | Permanent load | kN | Normal | 2 | 0.2 | 0.10 |
| `Q` | Variable load | kN | Gumbel (largest values) | 3 | 1.2 | 0.40 |

The permanent load hardly varies. The variable load varies most, and the Gumbel distribution of largest values describes its largest value over a period of time. Design codes don't ask engineers for a reliability analysis. They check designs with partial factors applied to characteristic values: here the 5% fractile of the strength, the median of the permanent load, and the 98% fractile of the variable load. The example finds the optimal area and, from its design point, the partial factors that a code check would need to give the same design, as in Sørensen's notes on these Level 1 methods.

## Run Context

Problem module:

- `problems/MemberDesignDeadLive.py`

Recorded result set: `Member_Design_Dead_Live-90946` (.xlsx, .json, .py) and `profile-90946.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `default`
- `run_type: design`
- `use_sorm: false`, because the command was run without `--use-sorm`. The saved profile records it as `include_sorm: false`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy design
```

## Plot Behavior For `design` Runs

Brinkpy does not generate plots as part of `design` runs (including objective optimization).
This keeps outputs manageable when a problem defines multiple design cases.

If plots are needed, run `analyze` or `simulate` afterward using the optimized design parameters and enable the desired plot/report options.

## Profile Customization

This example uses the `default` profile. Objective optimization can be adjusted in a custom profile through `reliability_options.design_xtol`, `design_gtol`, `design_maxiter`, and `design_random_start`. See [Design Optimization Settings](../../profiles/profile-reference.md#design-optimization-settings). The reliability constraint uses the [FORM and Inverse FORM Settings](../../profiles/profile-reference.md#form-and-inverse-form-settings), and the [SORM Settings](../../profiles/profile-reference.md#sorm-settings) also apply when using `--use-sorm`.

## Problem File Used

**Source:** Sørensen, J. D., *Notes in Structural Reliability Theory and Risk Analysis*, Aalborg University, 2004, Note 8, Example 1, pp. 141–142. [→](https://filelist.tudelft.nl/TBM/Over%20faculteit/Afdelingen/Values%2C%20Technology%20and%20Innovation/People/Full%20Professors/Pieter%20van%20Gelder/Citations/citatie215.pdf)

### `DesignProblem` Keys Used in This Example

Keys specific to objective optimization (the design objective function, the design variables, and their bounds):

```python
"DesignObjectiveFunction": DOF,
"DOFisVectorized": True,
"DOFisSmooth": True,
"DOFreturnsGradient": True,
"DOFreturnsHessian": True,
"DesignVariables": ["z"],
"InitialGuess": [1],
"lb": [0.0],
"ub": [np.inf],
```

Keys shared with Inverse FORM (the reliability target and the fractiles for characteristic values, which are optional in objective optimization):

```python
"TargetBeta": 3.8,
"fractiles": [0.05, 0.5, 0.98],
```

In this example, the objective function is `DOF(d, D) = z`, so the solver seeks the minimum feasible value of `z` while satisfying the reliability target.

`DesignProblem.cases` is not explicitly defined in `MemberDesignDeadLive.py`, so Brinkpy creates a `default` case from `StochasticVariables`.

!!! note "Comparison with the notes"
    Brinkpy's results agree with Sørensen's. For a target reliability index of 3.8 and a coefficient of variation of 0.4 for `Q`, he finds `z` = 15.6 and the design point (r\*, g\*, q\*) = (0.76, 2.04, 9.83), against Brinkpy's 15.58 and (0.7612, 2.040, 9.820). His characteristic value of `Q`, 6.12, and his partial factors of `G` and `Q`, 1.02 and 1.61, match Brinkpy's 6.111, 1.02, and 1.607. Two differences come from the notes, not from the calculation:

    - Sørensen divides the characteristic value of a resistance by its design value, so his partial factor of `R`, 0.77 / 0.76 = 1.01, is the reciprocal of Brinkpy's 0.9837. Without rounding, 0.7738 / 0.7612 = 1.017: his 1.01 comes from rounding both values to two decimals.
    - The notes print the characteristic value of `G` as 1.0, but their partial factor of `G`, 1.02, is 2.04 / 2.0, with the median of `G`, 2.0, that Brinkpy uses.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Member_Design_Dead_Live-90946.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#design).

### Header Information

| Field | Value |
|---|---|
| Problem | `Member Design Dead Live` |
| Request ID | `1881bff564cd4a5797f61f8ed5790946` |
| Run time | `00 min 00.15 sec` |

### Design Data (Default Case)

| obj_value | target_beta | actual_beta | target_pf | actual_pf | use_sorm | dof_count | beta_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 15.58 | 3.8 | 3.8 | 7.235e-05 | 7.236e-05 | False | 7 | 16 | 11 | 2 | tr_interior_point |

### Design Variables Result

| var_name | opt_value | lb | ub |
|---|---:|---:|---|
| z | 15.58 | 0 | inf |

### Design Point Stochastic Variables Result

| var_name | x | fractile | char_value | partial_factor |
|---|---:|---:|---:|---:|
| R | 0.7612 | 0.05 | 0.7738 | 0.9837 |
| G | 2.04 | 0.5 | 2 | 1.02 |
| Q | 9.82 | 0.98 | 6.111 | 1.607 |

### Load and Resistance Partial Factors

| Load | Resistance |
|---:|---:|
| 1.462 | 0.9837 |

### FORM Results (At Optimum)

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---:|---:|---:|---:|---:|---:|---:|---|
| 3.8 | 7.236e-05 | 96 | 96 | 96 | 96 | 96 | equality_constrained_sqp |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Design problem validation required 2 calls to the design objective function.
3. Validation: Validation of limit state function 'LSF' analytic gradient and Hessian required 37 function calls.
4. Validation: Validation of the design objective function's analytic gradient and Hessian required 18 function calls.

## Interpretation Snapshot

- The optimizer converged in `11` iterations and found `z = 15.58`.
- Reliability target matching is tight: `actual_beta` is 3.799975 against `target_beta = 3.8`, which rounds to the 3.8 shown in the table.
- The design area of 15.58 m² gives a mean resistance of 15.58 kN, about three times the mean total load of 5 kN.
- At the design point, the variable load is 9.82 kN, more than three times its mean of 3 kN, while the strength, 0.761 kN/m², is 24% below its mean and the permanent load, 2.04 kN, is barely above its mean. The member fails mainly through a large variable load, the variable with the largest coefficient of variation and the long upper tail of the Gumbel distribution. That is why its partial factor, 1.607, is much larger than those of the strength and the permanent load, 0.9837 and 1.02.
- The objective and design variable are the same in this problem (`obj_value = z`), so objective minimization directly maps to minimizing `z` under reliability constraints.
