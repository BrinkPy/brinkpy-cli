---
title: "Analyze Example: CutSlopeDrawdown (Probability of Exceeding a Target)"
description: "A worked example from groundwater flow: the probability that the drawdown time behind a cut slope exceeds a target time, with correlated normal variables."
---

# Analyze Example: CutSlopeDrawdown (Probability of Exceeding a Target)

Many reliability questions ask how likely a predicted quantity is to exceed a target: a concentration above a regulatory limit, a delay above a deadline, a settlement above an allowable value. This page documents two `analyze` runs with SORM and Monte Carlo enabled (`-s -m`) on such a problem from groundwater flow, with two correlated normal variables, at two target values.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

A cut is made in a soil layer saturated with water, whose water table lies `h0` = 30 m above an impervious base. After the cut is made, the water drains into it and the water table drops. The time for the water table to drop to half its height at a distance `d` = 50 m from the face of the cut is

```python
t = (d / (2 * zeta))**2 * S / (K * h0)
```

where `S` is the storage coefficient of the soil, `K` its hydraulic conductivity, and `zeta = erf⁻¹(0.5)`, rounded to 0.477 in the source. With these values, `t = 91.56 × S / K` days. The event of interest is that the drawdown takes longer than a target time `t_target`:

```python
g = t_target - t
```

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `S` | Storage coefficient | | Normal | 0.05 | 0.005 | 0.1 |
| `K` | Hydraulic conductivity | m/day | Normal | 0.1 | 0.01 | 0.1 |

The two soil properties are correlated, with a correlation coefficient of 0.5. Sitar et al. keep the distributions and the correlation of an earlier Monte Carlo study of the same problem, to compare their results with it. At the mean values, the drawdown takes 45.78 days.

`g` is negative when `S / K` exceeds `t_target / 91.56`, so for positive `K` the limit state surface is the straight line `S = (t_target / 91.56) × K`. The transformation of normal variables to standard normal variables is linear, so the surface stays a plane in standard normal space, and FORM is exact. Only negative values of `K` break this, and their probability, about 10⁻²³, is negligible. Each run gives the probability that the drawdown time exceeds one target, so two targets give two points of its distribution.

## Run Context

Problem module:

- [`problems/CutSlopeDrawdown.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CutSlopeDrawdown.py)

Recorded result sets, each in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`:

- Target of 60 days: `Cut_Slope_Drawdown-3b443` (.xlsx, .json, .py, .pickle, .pdf) and `profile-3b443.yaml`
- Target of 40 days: `Cut_Slope_Drawdown-ef12e` (.xlsx, .json, .py, .pickle, .pdf) and `profile-ef12e.yaml`

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command, for each run:

```bash
brinkpy analyze -s -m
```

Option meaning in this command:

- `-s` enables SORM (second-order reliability analysis).
- `-m` enables Monte Carlo simulation.

The packaged file sets `t_target` to 60 days. For the second run, change its value in `DeterministicVariables` to 40.

## Profile Customization

This example uses the `default` profile. SORM and Monte Carlo behavior can be adjusted in a custom profile:

- SORM behavior: `reliability_options.sor_method`, `sor_approximation`, `sor_fit_method`, `sor_fdm`. See [SORM Settings](../../profiles/profile-reference.md#sorm-settings).
- Monte Carlo behavior: `reliability_options.mc_n`, `mc_max_cv`, `mc_seed`, `mc_remove_oob`. See [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

## Problem File Used

**Source:** Sitar, N., Cawlfield, J. D., and Der Kiureghian, A. (1987). First-order reliability approach to stochastic analysis of subsurface flow and contaminant transport. *Water Resources Research*, 23(5), 794–804. Example 1 and Table 1, pp. 798–799. [→](https://doi.org/10.1029/WR023i005p00794)

`CutSlopeDrawdown.py` defines `d`, `h0`, `zeta`, and `t_target` as deterministic variables, and the two normal variables by their mean and standard deviation, with the correlation in `cor_list` as `["S", "K", 0.5]`. Its limit state function returns the drawdown time `t` as the load, `t_target` as the resistance, their difference `g`, and the analytic gradient and Hessian of `g`.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheets in `Cut_Slope_Drawdown-3b443.xlsx` and `Cut_Slope_Drawdown-ef12e.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Target of 60 Days

#### Header Information

| Field | Value |
|---|---|
| Problem | `Cut Slope Drawdown` |
| Request ID | `a88013bc672a4bfdaa72b39f9123b443` |
| Run time | `00 min 00.55 sec` |

#### Deterministic Variables

| var_name | value |
|---|---:|
| d | 50 |
| h0 | 30 |
| zeta | 0.477 |
| t_target | 60 |

#### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 2.618 | 4.420e-03 | 5 | 5 | 4 | 5 | 5 | 5 | 1 | equality_constrained_sqp | 0.7917 |

#### SORM Results

| beta | pf | minR | Ravg | maxR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| 2.618 | 4.420e-03 | inf | -3.938e+07 | inf | -2.539e-08 | Plane | SOSPA_H | Paraboloid | AnalyticAll | 0 |

#### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2.619 | 4.410e-03 | 0.04751 | 0.05 | 100,000 | 0 | 1 | True | False |

#### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| S | Normal | 0.05 | 0.005 | 0.05380 | 0.7609 | 0.2906 | 0.6066 |
| K | Normal | 0.1 | 0.01 | 0.08211 | -2.505 | -0.9568 | -0.7950 |

#### Correlations

| var 1 | var 2 | cor_x | cor_z |
|---|---|---:|---:|
| S | K | 0.5 | 0.5 |

#### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of limit state function 'LSF' analytic gradient and Hessian required 13 function calls.
3. Validation: SORM used sor_fit_method = 'AnalyticAll' because the limit state function returns both its gradient and Hessian.
4. Monte Carlo: Completed 1 cycle with `1.00e+05` samples.

!!! note "Comparison with the paper"
    For a target of 60 days, Sitar et al. give β = 2.62 and pf ≈ 0.004, with the design point `S` = 0.054 and `K` = 0.082 and the sensitivities 0.607 for `S` and 0.795 for `K`. Brinkpy's FORM results above agree to every printed digit. Brinkpy's `importance` column is the same vector as the paper's sensitivities. The paper prints their magnitudes, while Brinkpy gives `K` a negative sign because a larger conductivity shortens the drawdown.

### Target of 40 Days

#### Header Information

| Field | Value |
|---|---|
| Problem | `Cut Slope Drawdown` |
| Request ID | `77b92d6763dc4145960968b88c2ef12e` |
| Run time | `00 min 00.40 sec` |

#### Deterministic Variables

| var_name | value |
|---|---:|
| d | 50 |
| h0 | 30 |
| zeta | 0.477 |
| t_target | 40 |

#### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| -1.339 | 0.9097 | 4 | 4 | 3 | 4 | 4 | 4 | 1 | equality_constrained_sqp | -0.6530 |

#### SORM Results

| beta | pf | minR | Ravg | maxR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| -1.339 | 0.9097 | inf | 1.021e+06 | inf | 9.792e-07 | Plane | SOSPA_H | Paraboloid | AnalyticAll | 0 |

#### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| -1.311 | 0.9050 | 0.01025 | 0.05 | 1,000 | 0 | 1 | True | False |

#### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| S | Normal | 0.05 | 0.005 | 0.04600 | -0.7994 | 0.5970 | 0.7531 |
| K | Normal | 0.1 | 0.01 | 0.1053 | 1.074 | -0.8022 | -0.6580 |

The correlations and the notes reported by Brinkpy are the same as for the target of 60 days.

!!! note "Comparison with the paper"
    For a target of 40 days, Sitar et al. give β = -1.339 and pf ≈ 0.910, with the design point `S` = 0.046 and `K` = 0.105 and the sensitivities 0.753 for `S` and 0.658 for `K`. Brinkpy's FORM results above agree to every printed digit, with the same sign convention as for 60 days.

## Interpretation Snapshot

- The probability of failure here is the probability that the drawdown takes longer than the target: 0.9097 for 40 days and 4.420e-03 for 60 days. A target below the mean time of 45.78 days is likely to be exceeded, so its β is negative. Running more targets traces the whole distribution of the drawdown time, as Sitar et al. do to plot its density.
- SORM finds a plane (`lsf_class` = Plane, curvature `Ks` near 0) and gives the same result as FORM, as expected for this limit state. Monte Carlo confirms it: for 60 days, `pf = 4.410e-03` with `cv = 0.04751` lies 0.05 standard errors from FORM, and for 40 days, `pf = 0.9050` lies 0.5 standard errors from it.
- For 60 days, the design point, the most likely way the drawdown takes longer than 60 days, has a storage coefficient 7.6% above its mean and a conductivity 18% below its mean. More water to drain and slower drainage both lengthen the drawdown. For 40 days, the design point lies on the other side of the means, with less storage and faster drainage.
- The conductivity matters more for the long target (importance -0.80 against 0.61) and the storage coefficient for the short one (0.75 against -0.66). Sitar et al. draw the same conclusion from these sensitivities.
- The `alpha` values differ from the `importance` values because of the correlation. `alpha` describes the design point in the uncorrelated standard normal space that FORM works in, while `importance` describes it in terms of the variables themselves (see [Results Tables Reference](../results-tables.md)). For independent variables the two are equal, as in [AssemblyHallEvacuation](uniform-triangular-variables.md).

## Generated Figures

These figures are from the run with a target of 60 days. Its PDF result file is `Cut_Slope_Drawdown-3b443.pdf`. It also has the SORM SOSPA plot as Figure 1 and the Monte Carlo histograms of `S` and `K` as Figures 3 and 4, not shown here.

### Figure 2: Importance Factors

![CutSlopeDrawdown importance factors](../images/cut-slope-drawdown-3b443-02.png)

### Figure 5: Histogram of Limit State Function Values

![CutSlopeDrawdown limit state function histogram](../images/cut-slope-drawdown-3b443-05.png)

### Figure 6: Load and Resistance Histogram

![CutSlopeDrawdown load and resistance histogram](../images/cut-slope-drawdown-3b443-06.png)
