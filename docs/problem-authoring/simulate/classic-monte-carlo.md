---
title: "Simulate Example: FootingBearingCapacity (Classic Monte Carlo)"
description: "A worked classic Monte Carlo example: the brinkpy simulate run, the failure probability estimate, its coefficient of variation, and the histogram plots."
---

# Simulate Example: FootingBearingCapacity (Classic Monte Carlo)

This page documents a simulate run in plain Monte Carlo mode (without importance sampling).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.

## The Modeling Problem

A rectangular footing, `B` = 5 m wide and `L` = 25 m long, rests at a depth `D` = 1.8 m below the ground surface. It carries a vertical load `Pv` and a horizontal load `Ph` applied at a height `h` = 2.5 m above its base. The horizontal load moves the resultant away from the center of the footing by the eccentricity `eb = Ph × h / Pv`, so only the effective width `Bp = B - 2 × eb` carries the load. The footing fails when the bearing pressure on the effective width, `Pv / Bp`, exceeds the bearing capacity of the soil, `qu`, so the limit state function is `qu - Pv / Bp`. The bearing capacity `qu` is the sum of three terms, from the cohesion of the soil, the weight of the soil above the base, and the weight of the soil below it. Each term has a bearing capacity factor, which grows quickly with the friction angle, and shape and inclination factors, which account for the length of the footing and the inclination of the load. The five random variables are normal:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `cp` | Effective cohesion of the soil | kPa | Normal | 15 | 4.5 | 0.30 |
| `fp` | Effective friction angle of the soil | degrees | Normal | 25 | 5 | 0.20 |
| `g` | Unit weight of the soil | kN/m³ | Normal | 20 | 2 | 0.10 |
| `Ph` | Horizontal load | kN/m | Normal | 400 | 40 | 0.10 |
| `Pv` | Vertical load | kN/m | Normal | 800 | 80 | 0.10 |

Three pairs are correlated. The cohesion and the friction angle have a correlation coefficient of −0.5, the friction angle and the unit weight 0.5, and the two loads 0.5.

The limit state function is strongly nonlinear, mostly through the bearing capacity factors, and its variables are correlated, so the limit state surface is curved and an approximation such as FORM's misses part of the failure region. Monte Carlo makes no approximation of the surface: it evaluates the limit state function at random samples and counts the failures. With a probability of failure of about 0.06, about 10,000 samples are enough.

## Run Context

Problem module:

- [`problems/FootingBearingCapacity.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FootingBearingCapacity.py)

Recorded result set: `Footing_Bearing_Capacity-92792` (.xlsx, .json, .py, .pickle, .pdf) and `profile-92792.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy simulate
```

Without options, `simulate` runs plain (crude) Monte Carlo, drawing its samples from the distributions of the variables. With `-i` (`--mc-with-is`), it uses importance sampling instead, as on the [Importance Sampling](importance-sampling.md) page. [Simulate](../../cli/simulate.md) lists all the options.

## Profile Customization

This example uses the `default` profile. Monte Carlo behavior can be adjusted in a custom profile through `reliability_options.mc_n`, `mc_max_cv`, `mc_seed`, and `mc_remove_oob`. See [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

## Problem File Used

**Source:** Chan, C. L., and Low, B. K. (2012). Practical second-order reliability analysis applied to foundation engineering. *International Journal for Numerical and Analytical Methods in Geomechanics*, 36(11), 1387–1409. Example 2, p. 1397. [→](https://doi.org/10.1002/nag.1057)

`FootingBearingCapacity.py` defines `B`, `L`, `D` and `h` as deterministic variables and the five variables of the table above, with their correlations as a full 5 × 5 matrix under the `cor` key (see the note below). Its limit state function returns the bearing capacity as the resistance, the bearing pressure `Pv / Bp` as the load, and their difference, without a gradient (`LSFreturnsGradient: False`).

!!! note "Using `cor` vs `cor_list`"
    `FootingBearingCapacity.py` specifies the correlation matrix as a full **n × n list of lists** under the `cor` key.
    This is an alternative to `cor_list`, which accepts a list of `[var1, var2, value]` entries.
    If neither `cor` nor `cor_list` is supplied, Brinkpy assumes zero correlation for all variables.
    Either key may be used; the full matrix form is convenient when many off-diagonal correlations are non-zero.

```python
"StochasticVariables": {
    "name": ["cp", "fp", "g", "Ph", "Pv"],
    "type": ["normal", "normal", "normal", "normal", "normal"],
    "cor": [
        [1.0, -0.5,  0.0,  0.0, 0.0],
        [-0.5, 1.0,  0.5,  0.0, 0.0],
        [0.0,  0.5,  1.0,  0.0, 0.0],
        [0.0,  0.0,  0.0,  1.0, 0.5],
        [0.0,  0.0,  0.0,  0.5, 1.0],
    ],
    "mean": [15.0, 25.0, 20.0, 400.0, 800.0],
    "std":  [4.5,  5.0,  2.0,  40.0,  80.0],
},
```

Because `LSFreturnsLandR: True`, Brinkpy generates a **Load and Resistance Histogram** in addition to the per-variable and LSF histograms.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Footing_Bearing_Capacity-92792.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#monte-carlo).

### Header Information

| Field | Value |
|---|---|
| Problem | `Footing Bearing Capacity` |
| Request ID | `0db28bd8f14a4dce9899e6a021892792` |
| Run time | `00 min 00.41 sec` |

### Deterministic Variables

| var_name | value |
|---|---:|
| B | 5 |
| L | 25 |
| D | 1.8 |
| h | 2.5 |

### Stochastic Variables Definition

| var_name | var_type | mean | std | param1 | param2 |
|---|---|---:|---:|---:|---:|
| cp | Normal | 15 | 4.5 | 15 | 4.5 |
| fp | Normal | 25 | 5 | 25 | 5 |
| g | Normal | 20 | 2 | 20 | 2 |
| Ph | Normal | 400 | 40 | 400 | 40 |
| Pv | Normal | 800 | 80 | 800 | 80 |

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1.546 | 0.0611 | 0.03920 | 0.05 | 10,000 | 0 | 1 | True | False |

### Monte Carlo Variable Statistics and Correlations

The sampled statistics confirm the input distributions and correlation structure.

| var_name | mean | std | %_oob | cor_x | cp | fp | g | Ph | Pv |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| cp | 15.07 | 4.487 | 0 | cp | 1 | −0.5034 | −0.0047 | −0.0175 | 0.0018 |
| fp | 24.99 | 5.020 | 0 | fp | −0.5034 | 1 | 0.5013 | 0.0179 | 0.0029 |
| g | 20.01 | 1.998 | 0 | g | −0.0047 | 0.5013 | 1 | 0.0343 | 0.0196 |
| Ph | 399.8 | 39.98 | 0 | Ph | −0.0175 | 0.0179 | 0.0343 | 1 | 0.4954 |
| Pv | 800.8 | 80.01 | 0 | Pv | 0.0018 | 0.0029 | 0.0196 | 0.4954 | 1 |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Monte Carlo: Completed 1 cycle with `1.00e+04` samples in total, sizing each cycle from the pf estimated so far.

!!! note "Comparison with the paper"
    Chan and Low (2012) estimate the probability of failure with 600,000 Monte Carlo samples as 0.06137. Brinkpy's estimate above, 0.0611 with `cv = 0.039` from 10,000 samples, agrees with it within 0.1 standard errors.

    The paper also gives FORM and SORM results. Brinkpy's FORM (`brinkpy analyze`) reproduces them exactly: β = 1.641, pf = 0.05042, and the same design point. FORM underestimates the probability of failure by 18% here, because the limit state surface curves toward the origin. Brinkpy's SORM gives 0.0597 with its default method (`SOSPA_H`), within the range of the paper's SORM formulas, 0.0586 to 0.0611. For the same formula, Brinkpy's results differ from the paper's by 1% to 2%, because Brinkpy computes the curvatures from the Hessian at the design point, while the paper fits them with its own procedure.

## Interpretation Snapshot

- `beta = 1.546`, `pf = 6.11%`: about one footing in 16 with these soil properties and loads would fail in bearing.
- FORM (`brinkpy analyze`) shows what drives the failure. At its design point, the friction angle drops from 25° to 18.5°, 1.3 standard deviations below its mean, and the unit weight, correlated with it, drops to 17.9 kN/m³. The cohesion, 14.9 kPa, stays near its mean, and the loads rise only slightly, to 423 and 808 kN/m. The bearing capacity factors grow quickly with the friction angle, so a low friction angle is the main cause of failure.
- The coefficient of variation (`cv = 0.0392`) is below `max_cv = 0.05`. A `simulate` run has no FORM estimate of pf, so Brinkpy starts with 10,000 samples and sizes the next cycles from the pf estimated so far (note 2). A pf of about 6% needs only about 9,000 samples for the target, so the first cycle was enough and the run stopped.
- The sampled correlations match the targets within the sampling error of 10,000 samples: `cor(cp, fp) ≈ −0.503`, `cor(fp, g) ≈ 0.501`, `cor(Ph, Pv) ≈ 0.495`.
- The limit state function returns NaN by design when `1 - Ph / (Pv + Bp × Lp × cp / tan(fp))` is not positive, in the inclination factors. This happens in about 1 of 100,000 samples, so this run had none. When it happens, Brinkpy reports the number of NaN values in a note and leaves those samples out of the statistics.

!!! note "Precision of the default settings"
    With the `default` profile, `mc_n` is `null` and `mc_max_cv` is 0.05, so Monte Carlo stops as soon as the coefficient of variation of pf is at most 0.05. For a more precise pf, set a smaller `mc_max_cv` in a custom profile. The number of samples grows with 1 / `mc_max_cv`², so halving `mc_max_cv` takes about four times as many samples. See [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

## Generated Figures

The PDF result file of this run is `Footing_Bearing_Capacity-92792.pdf`.

### Figure 1: Monte Carlo Histogram — `cp`

![FootingBearingCapacity Monte Carlo histogram for cp](../images/chan2-92792-01-cp-histogram.png)

### Figure 2: Monte Carlo Histogram — `fp`

![FootingBearingCapacity Monte Carlo histogram for fp](../images/chan2-92792-02-fp-histogram.png)

### Figure 3: Monte Carlo Histogram — `g`

![FootingBearingCapacity Monte Carlo histogram for g](../images/chan2-92792-03-g-histogram.png)

### Figure 4: Monte Carlo Histogram — `Ph`

![FootingBearingCapacity Monte Carlo histogram for Ph](../images/chan2-92792-04-Ph-histogram.png)

### Figure 5: Monte Carlo Histogram — `Pv`

![FootingBearingCapacity Monte Carlo histogram for Pv](../images/chan2-92792-05-Pv-histogram.png)

### Figure 6: Histogram of Limit State Function Values

![FootingBearingCapacity limit state function histogram](../images/chan2-92792-06-lsf-histogram.png)

### Figure 7: Load and Resistance Histogram

Generated because `LSFreturnsLandR: True` in the problem file.

![FootingBearingCapacity load and resistance histogram](../images/chan2-92792-07-load-resistance.png)
