---
title: "Simulate Example: SumOfExponentials (Importance Sampling)"
description: "Importance sampling for a failure probability near one in a million in 20 variables, where FORM and SORM are far off, compared with the exact benchmark result."
---

# Simulate Example: SumOfExponentials (Importance Sampling)

This page documents a `simulate` run with importance sampling (`-i`), together with FORM and SORM (`-f -s`), on a problem whose probability of failure is about one in a million.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

This example is a mathematical benchmark, not a physical model. Engelund and Rackwitz (1993) include it in a set of standard tests for importance sampling methods, each with an exact solution. Twenty independent variables, `X1` to `X20`, each exponential with a rate of 1, add up to less than a threshold `C` = 5.343:

```python
g = np.sum(X, axis=0) - C
```

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `X1` to `X20` | Independent variables, all with the same distribution | none | Exponential, rate 1 | 1 | 1 | 1 |

The same sum gives, for example, the total life of 20 spare parts used one after another, each with an exponential life: the system fails before the required time `C`. The sum has a gamma distribution with a shape of 20, so its probability of falling below `C` is known exactly. Engelund and Rackwitz list the values of `C` for probabilities from 10⁻¹ to 10⁻⁶. This example uses their smallest, `C` = 5.343.

The limit state is linear in the variables, but the transformation of exponential variables to standard normal variables is not, so the limit state surface is strongly curved in standard normal space. FORM replaces it with a plane at the design point and SORM with a paraboloid, and both can be far off. Plain Monte Carlo would need about 4 × 10⁸ samples for a coefficient of variation of 0.05. Importance sampling draws its samples near the design point instead, where the failures are, and weights each sample to correct for it.

## Run Context

Problem module:

- [`problems/SumOfExponentials.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/SumOfExponentials.py)

Recorded result set: `Sum_of_Exponentials-845f6` (.xlsx, .json, .py, .pickle, .pdf) and `profile-845f6.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `is-mpp-normal`, a custom profile shown under [Profile Customization](#profile-customization) below.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy simulate is-mpp-normal -i -f -s
```

`-i` enables importance sampling, and `-f` and `-s` add FORM and SORM, whose estimates the page compares with the simulation.

!!! tip "Other proposal methods"
    This example uses a normal proposal distribution centered at the design point (`mpp_normal`). For a proposal built by Markov chain Monte Carlo (MCMC), which can find several separate parts of the failure region, see [MCMC Importance Sampling](importance-sampling-mcmc.md).

## Profile Customization

The profile was created with `brinkpy profile new` and changes one option (see [Importance Sampling Settings](../../profiles/profile-reference.md#importance-sampling-settings)):

```yaml
# profiles/is-mpp-normal.yaml
reliability_options:
  is_method: mpp_normal
```

`mpp_normal` centers a standard normal proposal distribution at the design point that FORM finds. The default, `kde`, fits a proposal to samples in the failure region. With 20 variables, proposals fitted to samples lose efficiency, while a proposal centered at the design point remains usable (see the paragraph after the [Importance Sampling Settings](../../profiles/profile-reference.md#importance-sampling-settings) table). Monte Carlo behavior can also be adjusted through `mc_n`, `mc_max_cv`, and `mc_seed` (see [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings)).

## Problem File Used

**Source:** Engelund, S., and Rackwitz, R. (1993). A benchmark study on importance sampling techniques in structural reliability. *Structural Safety*, 12(4), 255–276. [→](https://doi.org/10.1016/0167-4730(93)90056-7) Example 2 (Section 5.2), pp. 265–267, Table 2.

`SumOfExponentials.py` defines the 20 variables by their mean alone, because an exponential variable has one parameter, and `C` as a deterministic variable, so a different `C` gives a different probability level. The limit state function returns its gradient, a vector of ones, and its Hessian, a matrix of zeros.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Sum_of_Exponentials-845f6.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#monte-carlo).

### Header Information

| Field | Value |
|---|---|
| Problem | `Sum of Exponentials` |
| Request ID | `bfa1d347ecd54686807d13f02d1845f6` |
| Run time | `00 min 02.30 sec` |

### Deterministic Variables

| var_name | value |
|---|---:|
| C | 5.343 |

### Monte Carlo Results (with Importance Sampling)

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is | method |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 4.766 | 9.396e−7 | 0.04095 | 0.05 | 90,000 | 0 | 3 | True | True | mpp_normal |

### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 3.239 | 5.994e−4 | 6 | 6 | 6 | 6 | 6 | 6 | 1 | equality_constrained_sqp | 3.614 |

### SORM Results

| beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| 4.821 | 7.156e−7 | 3.975 | 3.975 | 3.975 | 3.975 | 4.780 | Convex paraboloid | SOSPA_H | Paraboloid | AnalyticAll | 0 |

### Stochastic Variable Inputs and FORM Design Point Outputs

All 20 variables have the same values:

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| X1 to X20 | Exponential | 1 | 1 | 0.2672 | −0.7243 | −0.2236 | −0.2236 |

### Monte Carlo Variable Statistics (Proposal Samples)

!!! warning "Statistics describe the proposal samples"
    With importance sampling, the samples are drawn from the **proposal distribution**, which concentrates them near the failure region. The statistics in the Excel file describe those samples, so they do not match the original distributions. For all 20 variables, the means are between 0.4866 and 0.4920, the standard deviations between 0.6152 and 0.6278, and the correlations between −0.0102 and 0.0102, against a mean and standard deviation of 1 and no correlation in the problem.

### Notes Reported by Brinkpy

1. Monte Carlo: Running FORM/SORM to find the design point that the mpp_normal importance sampling method is centered on.
2. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
3. Validation: Validation of limit state function 'LSF' analytic gradient and Hessian required 37 function calls.
4. Validation: SORM used sor_fit_method = 'AnalyticAll' because the limit state function returns both its gradient and Hessian.
5. Monte Carlo: Creation of importance sampling proposal distribution required 0 calls to the limit state function.
6. Monte Carlo: Completed 3 cycles with 3.00e+04 samples per cycle.
7. Monte Carlo: Load and resistance histograms are not available since the limit state function does not return load and resistance values.

!!! note "Comparison with the paper"
    Engelund and Rackwitz (1993) give the exact reliability index for `C` = 5.343 as 4.765 (Table 2), a probability of failure of Φ(−4.765) = 9.443 × 10⁻⁷. Brinkpy's importance sampling estimate above, 9.396 × 10⁻⁷ with β = 4.766, differs from it by 0.5%, 0.12 times its standard error of 3.85 × 10⁻⁸. The radius of curvature of the limit state surface at the design point, 3.975 in the SORM results above, matches the magnitude of the paper's 3.976, which the paper lists with a negative sign.

## Interpretation Snapshot

- Importance sampling reached `cv = 0.041` with 90,000 samples in 3 cycles, a few thousand times fewer than the 4 × 10⁸ plain Monte Carlo would need. Its estimate, 9.396 × 10⁻⁷, agrees with the exact value.
- FORM's probability of failure, 5.994 × 10⁻⁴, is about 635 times the exact value, and SORM's, 7.156 × 10⁻⁷, is 24% below it. In standard normal space the limit state surface curves around the design point, and neither a plane nor a paraboloid fitted at one point follows it well enough at this probability level.
- The design point has every variable at 0.2672, which is 5.343 / 20: the failure is most likely when all 20 variables are equally small. The 20 importance factors are equal, each 5% of the total (**Figure 1**).
- Creating the proposal needed no calls to the limit state function (note 5), because `mpp_normal` uses the design point that FORM found in 6 calls. The whole run took 2.3 seconds.
- The proposal samples of each variable have a mean near 0.49, against 1 in the problem, because the proposal is centered at the design point (**Figure 2**). The importance sampling weights correct for the shift.

## Generated Figures

The PDF result file of this run, `Sum_of_Exponentials-845f6.pdf`, has 23 figures: the SORM cumulant generating function, the importance factors, a histogram of each of the 20 variables, and the histogram of the limit state function. The three below summarize them.

### Figure 1: Importance Factors

![SumOfExponentials importance factors, 20 equal shares of 5%](../images/sumexp-845f6-01-importance-factors.png)

### Figure 2: Importance Sampling Histogram of `X1`

The proposal samples of `X1`, with the bars below the design point value, 0.27, in red and that value marked on the axis. The other 19 variables look the same.

![SumOfExponentials importance sampling histogram of X1](../images/sumexp-845f6-02-X1-histogram.png)

### Figure 3: Limit State Function Histogram (Importance Sampling)

The values of `g` at the proposal samples. The samples with `g < 0`, in blue, are the failures that the weighted estimate counts.

![SumOfExponentials limit state function histogram with importance sampling](../images/sumexp-845f6-03-lsf-histogram.png)
