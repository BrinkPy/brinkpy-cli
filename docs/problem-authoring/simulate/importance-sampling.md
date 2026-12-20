---
title: "Simulate Example: AuBeck2 (Importance Sampling)"
description: "A worked importance sampling example with the AuBeck2 problem: a brinkpy simulate run that estimates a small failure probability around the design point."
---

# Simulate Example: AuBeck2 (Importance Sampling)

This page documents a simulate run with importance sampling enabled (`-i`).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.

## The Modeling Problem

This example is a mathematical benchmark, not a physical model. Au and Beck (1999) designed it to test importance sampling methods on a failure region with several parts at the same distance from the origin. It is a series system of two components with two standard normal variables, `T1` and `T2`, and the constant `c` = 5:

```text
g1 = c - 1 - T2 + exp(-T1² / 10) + (T1 / 5)⁴
g2 = c² / 2 - T1 T2
```

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `T1` | First variable | none | Standard normal | 0 | 1 | |
| `T2` | Second variable | none | Standard normal | 0 | 1 | |

The system fails when either component fails. `g1` fails above a curve near `T2 = 5`, with its most probable failure point, its design point, at (0, 5). `g2` fails beyond the two branches of a hyperbola, with two design points, at (3.54, 3.54) and (−3.54, −3.54). All three design points are 5 from the origin, and the probability of failure of the system is about 9 × 10⁻⁷.

FORM finds one design point and approximates the failure region near it, so it misses the other two parts. Plain Monte Carlo would need about 10⁸ samples to estimate a probability this small with a coefficient of variation of 0.1. Importance sampling draws its samples from a proposal distribution concentrated on the failure region, so it needs far fewer, but only if the proposal covers all three parts.

## Run Context

Problem module:

- `problems/AuBeck2.py`

Recorded result set: `Au_and_Beck_2-08f85` (.xlsx, .json, .py, .pickle, .pdf) and `profile-08f85.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `default`
- `run_type: simulate`
- `include_mc: true`
- `mc_with_is: true`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy simulate -i
```

The `-i` flag enables **importance sampling (IS)**, which drastically reduces the number of samples needed to estimate very small failure probabilities by concentrating samples near the failure region.

!!! tip "Other proposal methods"
    This example uses the default proposal method, kernel density estimation (KDE). For a Markov chain Monte Carlo (MCMC) proposal distribution, see [MCMC Importance Sampling](importance-sampling-mcmc.md), which also runs this problem in a [short section](importance-sampling-mcmc.md#second-problem-aubeck2-parts-at-the-same-distance).

## Profile Customization

This example uses the `default` profile. Importance sampling and Monte Carlo behavior can be adjusted in a custom profile:

- Importance sampling: `reliability_options.is_method`, `is_kde_bandwidth`, `is_fit_samples`, `is_mixture_components`, `is_mcmc_*`. See [Importance Sampling Settings](../../profiles/profile-reference.md#importance-sampling-settings).
- Monte Carlo: `reliability_options.mc_n`, `mc_max_cv`, `mc_seed`, `mc_remove_oob`. See [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

## Problem File Used

**Source:** Au, S. K. and Beck, J. L., "A new adaptive importance sampling scheme for reliability calculations," *Structural Safety*, vol. 21, no. 2, 1999, pp. 135–158. [→](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf)

`AuBeck2.py` defines:

- Stochastic variables: `T1`, `T2`, both standard normal (μ = 0, σ = 1)
- Deterministic variables: `c = 5`
- A series system of the two components above, defined with the `SystemProblem` key by one function that returns the value of each component.

  The system fails when either component fails. Importance sampling evaluates both components at each sample and takes the smaller value as the value of the system. For the keys of a system and the function that returns both components, see [Systems: Overview and Keys](../systems/index.md#one-function-for-all-components).

- `ISplot` key defined, required for the importance sampling diagnostics plots

!!! note "`ISplot` key"
    The `ISplot` key works like `LSFplot` and `RFADplot`: it specifies the axis variables and plot extents used to render the IS proposal distribution diagnostics. When running with `-i`, Brinkpy uses `ISplot` to produce the **IS Proposal Diagnostics** figures (both u-space and x-space views), and with `is_method: mcmc` also the **MCMC: Samples by Chain** figures. If `ISplot` is absent, the diagnostics plots will not be generated.
    
    **Important:** If samples from the proposal distribution fall outside the specified plot limits, the axis ranges will be automatically expanded to include all samples. This ensures the entire sampled region is visible in the diagnostics plots.

```python
"ISplot": {
    "x_var": "T1",
    "x_lim": [-5.0, 5.0],
    "y_var": "T2",
    "y_lim": [-5.0, 5.0],
},
```

!!! note "Comparison with the paper"
    Au and Beck (1999) build the importance sampling proposal with Markov chain Monte Carlo (MCMC). Brinkpy's estimate differs from the published one for a known reason. See [MCMC Importance Sampling](importance-sampling-mcmc.md#second-problem-aubeck2-parts-at-the-same-distance) for the comparison.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Au_and_Beck_2-08f85.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#monte-carlo).

### Header Information

| Field | Value |
|---|---|
| Problem | `Au and Beck 2` |
| Request ID | `029f21720b7044ee93a64c3f3a908f85` |
| Run time | `00 min 01.44 sec` |

### Deterministic Variables

| var_name | value |
|---|---:|
| c | 5 |

### Stochastic Variables Definition

| var_name | var_type | mean | std | param1 | param2 |
|---|---|---:|---:|---:|---:|
| T1 | Normal | 0 | 1 | 0 | 1 |
| T2 | Normal | 0 | 1 | 0 | 1 |

### Monte Carlo Results (with Importance Sampling)

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is | method | bandwidth | fit_samples |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|
| 4.7730 | 9.077e−7 | 0.03691 | 0.05 | 4,000 | 0 | 2 | True | True | kde | 0.2817 | 2,000 |

### Monte Carlo Variable Statistics and Correlations (Proposal Samples)

!!! warning "Statistics describe the proposal samples"
    With importance sampling, the samples are drawn from the **proposal distribution**, which concentrates them near the failure region. The means, standard deviations, and correlations in this table describe those samples, so they do not match the original input distributions. This is expected.

    The histograms in **Figures 3, 4, and 5** also show the proposal samples, not the original input distributions.

| var_name | mean | std | %_oob | cor_x | T1 | T2 |
|---|---:|---:|---:|---|---:|---:|
| T1 | −0.2374 | 3.6246 | 0 | T1 | 1.0000 | 0.5441 |
| T2 | 2.4915 | 4.2771 | 0 | T2 | 0.5441 | 1.0000 |

### Notes Reported by Brinkpy

1. Validation (components 'g1', 'g2'): Limit state function 'LSF' output shape validation required 2 function calls.
2. Monte Carlo: Creation of importance sampling proposal distribution required 120000 calls to the limit state function.
3. Monte Carlo: Completed 2 cycles with `2.00e+03` samples per cycle.
4. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- The probability of failure is very small (`pf ≈ 9.08 × 10⁻⁷`, `beta ≈ 4.77`), so plain Monte Carlo is impractical: it would need on the order of 10⁸ samples for a coefficient of variation of 0.05. Importance sampling reaches `cv = 0.0369`, below `max_cv = 0.05`, with 4,000 weighted samples. After the first cycle of 2,000 samples the coefficient of variation was still above 0.05, so a second cycle ran (note 3).
- The same problem with an MCMC proposal gives `8.787 × 10⁻⁷` with `cv = 0.027` (see [MCMC Importance Sampling](importance-sampling-mcmc.md#second-problem-aubeck2-parts-at-the-same-distance)). The two estimates differ by 3.3%, 0.71 standard errors of their difference.
- Building the proposal distribution took 120,000 calls to the limit state function, to find failed samples and fit the KDE to them before the weighted sampling began.
- The failure region has three parts (**Figure 1**): the arc of `g1` along the top, the upper-right part of `g2`, and the lower-left part of `g2`, where both variables are negative. The KDE proposal covers all three. The `mpp_normal` method, centered on one design point per component, misses the lower-left part (see the [Systems Simulate Example](../systems/simulate.md#second-problem-aubeck2-a-component-with-two-design-points)).
- The variable statistics (`T1` mean ≈ −0.24, `T2` mean ≈ 2.49) describe the proposal samples, which are shifted toward the failure region. This is expected.

## Generated Figures

The PDF result file of this run is `Au_and_Beck_2-08f85.pdf`.

### Figure 1: IS Proposal Diagnostics (u-space)

The samples in the failure region that the KDE proposal distribution was fitted to, in standard normal space, colored by the proposal density. The red curve is the limit state surface, and the dash-dot curves are contours of the standard normal probability density.

![AuBeck2 IS proposal diagnostics u-space](../images/au2-08f85-01-is-proposal-u-space.png)

### Figure 2: IS Proposal Diagnostics (x-space)

The same samples in the original variable space (`T1`, `T2`).

![AuBeck2 IS proposal diagnostics x-space](../images/au2-08f85-02-is-proposal-x-space.png)

### Figure 3: IS Histogram — `T1`

![AuBeck2 IS histogram for T1](../images/au2-08f85-03-T1-histogram.png)

### Figure 4: IS Histogram — `T2`

![AuBeck2 IS histogram for T2](../images/au2-08f85-04-T2-histogram.png)

### Figure 5: Limit State Function Histogram (Importance Sampling)

![AuBeck2 limit state function histogram with IS](../images/au2-08f85-05-lsf-histogram.png)

