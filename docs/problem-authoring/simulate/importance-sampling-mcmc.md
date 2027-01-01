---
title: "Simulate Example: SumOfExponentials (MCMC Importance Sampling)"
description: "Importance sampling with a proposal built by Markov chain Monte Carlo (MCMC) for a failure probability near one in a million, and how to read the MCMC diagnostics."
---

# Simulate Example: SumOfExponentials (MCMC Importance Sampling)

This page documents a `simulate` run with importance sampling (`-i`) where the proposal distribution is built with Markov chain Monte Carlo (MCMC), and shows how to read the MCMC diagnostics. It uses the same problem as the [Importance Sampling](importance-sampling.md) example, whose proposal is centered at the design point, so the two methods can be compared.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.

## The Modeling Problem

This example is the benchmark of Engelund and Rackwitz (1993) described in the [Importance Sampling](importance-sampling.md#the-modeling-problem) example: 20 independent exponential variables, `X1` to `X20`, with a rate of 1, whose sum falls below `C` = 5.343. Its probability of failure is known exactly and is about one in a million.

An MCMC proposal is built in two steps. Markov chains start from points in the failure region and move through it, each step a random move that is kept only if it stays in the failure region. A kernel density estimation (KDE) fitted to the chains' samples then becomes the proposal distribution. The chains find the failure region by moving into it, so the method needs no design point, and it can find several separate parts of a failure region. This problem has one part, so the diagnostics show what they look like when all the chains sample the same region.

## Run Context

Problem module:

- [`problems/SumOfExponentials.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/SumOfExponentials.py)

Recorded result set: `Sum_of_Exponentials-768bf` (.xlsx, .json, .py, .pickle, .pdf) and `profile-768bf.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `is-mcmc`, a custom profile shown under [Profile Customization](#profile-customization) below.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy simulate is-mcmc -i
```

## Profile Customization

The profile was created with `brinkpy profile new` and changes two options:

```yaml
# profiles/is-mcmc.yaml
reliability_options:
  mc_seed: 1
  is_method: mcmc
```

`is_method: mcmc` builds the proposal with MCMC, and `mc_seed: 1` fixes the random numbers, so the same command gives the same results. The MCMC options keep their defaults: 8 chains, each running `is_mcmc_burnin + is_mcmc_chain_length × is_mcmc_thinning` = 200 + 500 × 3 = 1,700 steps. Brinkpy discards the first 200 steps of each chain, the burn-in, and keeps every third step after that, so each chain contributes 500 samples. With the default `is_mcmc_fit_method: kde`, a KDE is fitted to the 4,000 samples, and `is_kde_bandwidth` applies. `is_mcmc_fit_method: mixture` fits a Gaussian mixture instead. For every option, see [Importance Sampling Settings](../../profiles/profile-reference.md#importance-sampling-settings) and [MCMC Importance Sampling Settings](../../profiles/profile-reference.md#mcmc-importance-sampling-settings).

## Problem File Used

**Source:** Engelund, S., and Rackwitz, R. (1993). A benchmark study on importance sampling techniques in structural reliability. *Structural Safety*, 12(4), 255–276. [→](https://doi.org/10.1016/0167-4730(93)90056-7) Example 2 (Section 5.2), pp. 265–267, Table 2.

`SumOfExponentials.py` is the file of the [Importance Sampling](importance-sampling.md#problem-file-used) example. Its `ISplot` key turns on the MCMC and proposal figures that plot two of the variables (see [`ISplot`](../index.md#isplot)).

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Sum_of_Exponentials-768bf.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#monte-carlo).

### Header Information

| Field | Value |
|---|---|
| Problem | `Sum of Exponentials` |
| Request ID | `35437a0c0ee74e9a93d52bd15b6768bf` |
| Run time | `00 min 25.60 sec` |

### Deterministic Variables

| var_name | value |
|---|---:|
| C | 5.343 |

### Monte Carlo Results (with Importance Sampling)

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is | method | bandwidth | chains | length | burn_in | thinning |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---:|
| 4.783 | 8.626e−7 | 0.04866 | 0.05 | 26,000 | 0 | 13 | True | True | mcmc+kde | 0.7078 | 8 | 500 | 200 | 3 |

The `method` value `mcmc+kde` combines the sampling method (`is_method`) and the fitting method (`is_mcmc_fit_method`). The columns `chains`, `length`, `burn_in`, and `thinning` appear only for MCMC runs.

### MCMC Diagnostics

This table appears in the worksheet under **Importance sampling method-specific results (mcmc+kde)**. It summarizes the norm of the MCMC samples in standard normal space (u-space), that is, each sample's distance from the origin.

| mean | sd | eti89_lb | eti89_ub | ess_bulk | ess_tail | r_hat | mcse_mean | mcse_sd |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5.494 | 0.5394 | 4.681 | 6.401 | 231.6 | 340.7 | 1.030 | 0.03512 | 0.01435 |

For what each column means and how to use it, see [MCMC Diagnostics](../results-tables.md#mcmc-diagnostics).

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Monte Carlo: Creation of importance sampling proposal distribution required 16343 calls to the limit state function.
3. Monte Carlo: Completed 13 cycles with 2.00e+03 samples per cycle.
4. Monte Carlo: Load and resistance histograms are not available since the limit state function does not return load and resistance values.

!!! note "Comparison with the paper"
    Engelund and Rackwitz (1993) give the exact reliability index for `C` = 5.343 as 4.765 (Table 2), a probability of failure of Φ(−4.765) = 9.443 × 10⁻⁷. Brinkpy's MCMC importance sampling estimate above, 8.626 × 10⁻⁷ with β = 4.783, is 8.7% lower, 1.95 times its standard error of 4.20 × 10⁻⁸. The [Importance Sampling](importance-sampling.md) example, with the proposal centered at the design point, gives 9.396 × 10⁻⁷, and the two estimates differ by 1.35 standard errors of their difference.

## Interpretation Snapshot

- The estimate, 8.626 × 10⁻⁷, reached `cv = 0.049` with 26,000 importance samples in 13 cycles (note 3), and lies within two of its standard errors of the exact value. A `cv` of 0.05 means a standard error of about 5%, so a difference of this size happens in about one run in 20.
- `r_hat = 1.030` is close to 1: the eight chains sample the same distribution. In the rank plot of **Figure 4**, every chain's bars are roughly level, with no chain holding the low or the high ranks. This is what one part of the failure region looks like. When the chains sample separate parts at different distances from the origin, `r_hat` rises and the ranks separate (see [MCMC Diagnostics](../results-tables.md#mcmc-diagnostics)).
- The chains mix well after the burn-in: each trace moves around a stable level without trends (**Figures 1 to 3**), and the autocorrelation falls to about zero within 40 to 100 steps (**Figure 4**). `ess_bulk` of 232 and `ess_tail` of 341 are the numbers of effectively independent samples among the 4,000 kept.
- The samples' norms average 5.494, against a reliability index of 4.783: the chains sample the whole failure region, not only its most likely point.
- Building the proposal took 16,343 calls to the limit state function (note 2), and the estimate 26,000 more, about 42,000 in all. The [Importance Sampling](importance-sampling.md) example needed about 90,000, almost all of them importance samples: its proposal, centered at the design point, needs no calls to build, but needed more samples to reach the same `cv`. Fitting a KDE in 20 variables also takes time: this run took 25.6 seconds, against 2.3 for the other. When each call to the limit state function is expensive, the calls matter more than the seconds.

## Generated Figures

The PDF result file of this run, `Sum_of_Exponentials-768bf.pdf`, has 29 figures. The five below show the MCMC diagnostics and the result. The others show the MCMC samples and the proposal density in the plane of `X1` and `X2`, two of the 20 variables, and a histogram of each variable.

### Figures 1 to 3: Trace of Sample Norms in u-space

Each row shows one chain. The left plot traces the norm of the chain's samples at each MCMC step, with the burn-in steps shaded gray. The right plot shows the distribution of the norms after burn-in. Well-mixed chains move up and down around a stable level, without long trends.

![SumOfExponentials MCMC trace plots for chains 0 to 2](../images/sumexp-768bf-01-mcmc-trace-chains-0-2.png)

![SumOfExponentials MCMC trace plots for chains 3 to 5](../images/sumexp-768bf-02-mcmc-trace-chains-3-5.png)

![SumOfExponentials MCMC trace plots for chains 6 and 7](../images/sumexp-768bf-03-mcmc-trace-chains-6-7.png)

### Figure 4: Chain Convergence Diagnostics

The rank plot shows, for each chain, how its samples rank among the samples of all chains. When the chains sample the same distribution, the bars of every chain are roughly level. The autocorrelation plot shows how strongly each sample depends on earlier samples in the same chain. Faster decay toward zero means more independent information per sample, which gives a larger effective sample size (`ess_bulk`, `ess_tail`).

![SumOfExponentials MCMC chain convergence diagnostics](../images/sumexp-768bf-04-mcmc-convergence.png)

### Figure 29: Limit State Function Histogram (Importance Sampling)

The values of `g` at the importance samples. The samples with `g < 0` are the failures that the weighted estimate counts.

![SumOfExponentials limit state function histogram with MCMC importance sampling](../images/sumexp-768bf-05-lsf-histogram.png)
