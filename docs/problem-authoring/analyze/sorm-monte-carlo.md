---
title: "Analyze Example: PileAxialCapacity (SORM and Monte Carlo)"
description: "A worked example with the PileAxialCapacity problem that compares the FORM, SORM, and Monte Carlo estimates of the failure probability from one brinkpy analyze run."
---

# Analyze Example: PileAxialCapacity (SORM + Monte Carlo)

This page documents an `analyze` run with both SORM and Monte Carlo enabled (`-s -m`).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

A pile in clay carries a vertical load `Qv`. It resists the load by end bearing at its base and by adhesion along its shaft, and it fails when the load exceeds the sum of the two:

```text
g = 9 cp Ap + a cs As - Qv
```

`Ap = π d² / 4` is the area of the base and `As = π d L` the area of the shaft, for a pile of diameter `d` = 0.5 m and length `L` = 10 m. `cp` is the undrained shear strength of the clay at the base and `cs` along the shaft. 9 is the bearing capacity factor of the base, and the adhesion factor `a` = 1 takes the full shear strength along the shaft. The three random variables have beta distributions, bounded below and above:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `Qv` | Vertical load | kN | Beta, from 90 to 441 | 360 | 54 | 0.15 |
| `cp` | Undrained shear strength at the base | kPa | Beta, from 27.13 to 61.25 | 35 | 5.25 | 0.15 |
| `cs` | Undrained shear strength along the shaft | kPa | Beta, from 19.38 to 43.75 | 25 | 3.75 | 0.15 |

The two shear strengths describe the same clay, so they are correlated, with a correlation coefficient of 0.5. The bounds keep every value physically possible. The load is skewed toward its upper bound and the strengths toward their lower bounds, so the values that cause failure, a high load and low strengths, are the most likely ones within each range.

The limit state function is linear in the variables, but the transformation of beta variables to standard normal variables is not, so the limit state surface is curved in standard normal space, where FORM approximates it with a plane. With a probability of failure above 0.1, the curvature changes the result a lot: SORM accounts for it, and Monte Carlo, which needs few samples for a probability this large, checks both.

## Run Context

Problem module:

- `problems/PileAxialCapacity.py`

Recorded result set: `Pile_Axial_Capacity-4d5df` (.xlsx, .json, .py, .pickle, .pdf) and `profile-4d5df.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `default`
- `run_type: analyze`
- `include_sorm: true`
- `include_mc: true`
- `mc_with_is: false`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy analyze -s -m
```

Option meaning in this command:

- `-s` enables SORM (second-order reliability analysis).
- `-m` enables Monte Carlo simulation.

## Profile Customization

This example uses the `default` profile. SORM and Monte Carlo behavior can be adjusted in a custom profile:

- SORM behavior: `reliability_options.sor_method`, `sor_approximation`, `sor_fit_method`, `sor_fdm`. See [SORM Settings](../../profiles/profile-reference.md#sorm-settings).
- Monte Carlo behavior: `reliability_options.mc_n`, `mc_max_cv`, `mc_seed`, `mc_remove_oob`. See [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

## Problem File Used

**Source:** Chan, C. L. and Low, B. K., "Practical second-order reliability analysis applied to foundation engineering," *International Journal for Numerical and Analytical Methods in Geomechanics*, 2012, vol. 36, no. 11, p. 1387–1409, Example 3, p. 1399. [→](https://doi.org/10.1002/nag.1057)

`PileAxialCapacity.py` defines `d`, `L` and `a` as deterministic variables, and the beta variables of the table above by their shape parameters (`param1` and `param2`) and bounds (`lb` and `ub`), with the correlation in `cor_list` as `["cp", "cs", 0.5]`. Its limit state function returns the resistance `9 cp Ap + a cs As`, the load `Qv`, their difference `g`, and the analytic gradient of `g`.

!!! note "Comparison with the paper"
    Chan and Low (2012) give β = 0.9554 and pf = 0.1697 from FORM, with the design point (400.83, 31.80, 21.94), pf = 0.1248 from SORM, and pf = 0.1229 from Monte Carlo. Brinkpy's FORM gives β = 0.9543 and the design point (400.78, 31.77, 21.94). The small difference comes from the correlation of 0.5 between `cp` and `cs`. The paper applies it to the equivalent normal variables. Brinkpy applies it to the variables themselves, and the Nataf transformation turns it into 0.5145 in standard normal space. With a correlation that gives exactly 0.5 in standard normal space, Brinkpy reproduces the paper's FORM results to every printed digit.

    A Monte Carlo simulation of this problem file with 4 million samples gives pf = 0.1237, with a standard error of 0.0002. Brinkpy's SORM result, 0.1237, matches it. The 4,000-sample estimate below, 0.1353, is 2.1 of its standard errors above it. The paper's SORM result, 0.1248, is 0.9% higher. Its curvatures, 0.387 and 0.121, come from the paper's own fitting procedure, while Brinkpy's, 0.451 and 0.052, come from the Hessian at the design point.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Pile_Axial_Capacity-4d5df.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Header Information

| Field | Value |
|---|---|
| Problem | `Pile Axial Capacity` |
| Request ID | `b04abebaf024499baf882d7dc954d5df` |
| Run time | `00 min 00.58 sec` |

### Deterministic Variables

| var_name | value |
|---|---:|
| d | 0.5 |
| L | 10 |
| a | 1 |

### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 0.9543 | 0.1700 | 8 | 8 | 6 | 7 | 0 | 12 | 2 | tr_interior_point | 0.03079 |

### SORM Results

| beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| 1.157 | 0.1237 | 2.217 | 3.975 | 19.17 | 2.217 | 0.5032 | Convex ellipsoid | SOSPA_H | Paraboloid | FiniteDiff | 36 |

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1.102 | 0.1353 | 0.03998 | 0.05 | 4,000 | 0 | 1 | True | False |

### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| Qv | Beta | 360 | 54 | 400.8 | 0.6283 | 0.6585 | 0.6895 |
| cp | Beta | 35 | 5.25 | 31.77 | -0.4540 | -0.4757 | -0.1318 |
| cs | Beta | 25 | 3.75 | 21.94 | -0.5565 | -0.5832 | -0.7122 |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of limit state function 'LSF' analytic gradient required 4 function calls.
3. Validation: SORM used sor_fit_method = 'FiniteDiff' because the limit state function does not return both its gradient and Hessian.
4. Monte Carlo: Completed 1 cycle with `4.00e+03` samples.

## Interpretation Snapshot

- FORM gives `beta = 0.9543` (`pf ≈ 0.1700`). SORM and Monte Carlo give a larger reliability index (`beta = 1.157` and `1.102`) and therefore a smaller probability of failure (`pf ≈ 0.12` and `0.14`). A larger β always means a smaller probability of failure, since `pf = Φ(-β)`.
- Monte Carlo (`pf = 0.1353` with `cv = 0.0400`, so a standard error of about 0.0054) lies 2.1 standard errors above SORM (`pf = 0.1237`), while FORM (`pf = 0.1700`) lies 6.4 standard errors away. A difference of 2 standard errors happens in about one run in 20, and the 4-million-sample simulation in the note above confirms SORM's value. The SORM estimate is more accurate than FORM for this problem.
- At the FORM design point, the most likely way the pile fails, the load is 401 kN, 11% above its mean, and the shear strengths are 31.8 kPa at the base and 21.9 kPa along the shaft, 9% and 12% below their means. At the mean values, the shaft carries 393 kN of the capacity and the base only 62 kN, so the shear strength along the shaft matters far more than the one at the base (importance factors −0.71 against −0.13) and about as much as the load (0.69).
- With `mc_n` set to `null`, Brinkpy chose the number of samples from the SORM probability of failure (see [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings)). The run used 4,000 samples in one cycle and reached `cv = 0.0400`, below the target of 0.05, so it stopped. For a more precise estimate, set a smaller `mc_max_cv` (see [Precision of the default settings](../simulate/classic-monte-carlo.md#interpretation-snapshot)).

## Generated Figures

The PDF result file of this run is `Pile_Axial_Capacity-4d5df.pdf`.

### Figure 1: SORM SOSPA Cumulant Generating Function and Derivatives

![PileAxialCapacity SORM SOSPA cumulant generating function and derivatives](../images/chan3-4d5df-01.png)

### Figure 2: Importance Factors

![PileAxialCapacity importance factors](../images/chan3-4d5df-02.png)

### Figure 3: Monte Carlo Histogram - Qv (Beta Distribution)

![PileAxialCapacity Monte Carlo histogram for Qv](../images/chan3-4d5df-03.png)

### Figure 4: Monte Carlo Histogram - cp (Beta Distribution)

![PileAxialCapacity Monte Carlo histogram for cp](../images/chan3-4d5df-04.png)

### Figure 5: Monte Carlo Histogram - cs (Beta Distribution)

![PileAxialCapacity Monte Carlo histogram for cs](../images/chan3-4d5df-05.png)

### Figure 6: Histogram of Limit State Function Values

![PileAxialCapacity limit state function histogram](../images/chan3-4d5df-06.png)

### Figure 7: Load and Resistance Histogram

![PileAxialCapacity load and resistance histogram](../images/chan3-4d5df-07.png)
