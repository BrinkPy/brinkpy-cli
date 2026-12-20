---
title: "Simulate Example: Dai 1 (MCMC Importance Sampling)"
description: "Importance sampling with a proposal built by Markov chain Monte Carlo (MCMC), on a problem whose failure region has four parts, and how to read the MCMC diagnostics."
---

# Simulate Example: Dai 1 (MCMC Importance Sampling)

This page documents a simulate run with importance sampling (`-i`) where the proposal distribution is built with Markov chain Monte Carlo (MCMC). The failure region of this problem has four separate parts, which shows how to read the MCMC diagnostics when the chains sample different parts. A short section at the end runs the `AuBeck2` problem from the [Importance Sampling](importance-sampling.md) example, whose failure region has parts at the same distance from the origin.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.

## The Modeling Problem

This example is a mathematical benchmark, not a physical model. Dai et al. (2015) designed it to test importance sampling methods on a failure region with four separate parts. It is a series system of four components with two standard normal variables, `X1` and `X2`:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `X1` | First variable | none | Standard normal | 0 | 1 | |
| `X2` | Second variable | none | Standard normal | 0 | 1 | |

Each component fails in its own part of the failure region. Components 1 and 2 fail in two curved parts, each 3 from the origin, on opposite sides along the diagonal `X1 = X2`. Components 3 and 4 fail in two straight bands, each 3.5 from the origin, on opposite sides along the other diagonal. Dai et al. (2015) report a probability of failure of 2.21 × 10⁻³.

FORM finds one design point, the most probable failure point, and misses the other three parts. Markov chain Monte Carlo (MCMC) builds the importance sampling proposal from chains that move through the failure region. Starting in different places, the chains can find the separate parts, and the example shows how the MCMC diagnostics behave when they do: the parts lie at different distances from the origin, so chains in different parts don't agree.

## Run Context

Problem module:

- `problems/Dai1.py`

Recorded result set: `Dai_1-aba20` (.xlsx, .json, .py, .pickle, .pdf) and `profile-aba20.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `mcmc`, a custom profile shown under [Profile Customization](#profile-customization) below
- `run_type: simulate`
- `include_mc: true`
- `mc_with_is: true`
- `is_method: mcmc`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy simulate mcmc -i
```

## Profile Customization

The importance sampling method is set in the profile, not on the command line. This run uses a profile named `mcmc` with these importance sampling settings:

```yaml
reliability_options:
  is_method: mcmc
  is_kde_bandwidth: scott
  is_mcmc_chains: 8
  is_mcmc_chain_length: 500
  is_mcmc_thinning: 3
  is_mcmc_burnin: 200
  is_mcmc_fit_method: kde
```

Only `is_method` differs from the defaults. Each chain starts from a different point of the failure region and usually stays in the part where it starts. This problem has four parts, and the default eight chains make it likely that every part gets at least one chain.

Each chain runs `is_mcmc_burnin + is_mcmc_chain_length × is_mcmc_thinning` steps, here 200 + 500 × 3 = 1,700 steps. Brinkpy discards the burn-in steps and keeps every third step after that, so each chain contributes 500 samples.

With `is_mcmc_fit_method: kde`, the MCMC samples are fitted with a kernel density estimation (KDE) to form the proposal distribution, so `is_kde_bandwidth` also applies. To create and edit a profile, see [Profiles](../../profiles/index.md). For every option, see [Importance Sampling Settings](../../profiles/profile-reference.md#importance-sampling-settings) and [MCMC Importance Sampling Settings](../../profiles/profile-reference.md#mcmc-importance-sampling-settings).

## Problem File Used

**Source:** Dai, H., Zhang, H., Rasmussen, K. J. R., and Wang, W., "Wavelet density-based adaptive importance sampling method," *Structural Safety*, vol. 52, 2015, pp. 161–169, Example 1. [→](https://doi.org/10.1016/j.strusafe.2014.02.003)

`Dai1.py` defines:

- Stochastic variables: `X1`, `X2`, both standard normal (μ = 0, σ = 1)
- No deterministic variables
- A series system of four components, defined with the `SystemProblem` key by one function that returns the value of each component:

```python
g1 = 3 + (X1 - X2) ** 2 / 10 - (X1 + X2) / np.sqrt(2)
g2 = 3 + (X1 - X2) ** 2 / 10 + (X1 + X2) / np.sqrt(2)
g3 = X1 - X2 + 7 / np.sqrt(2)
g4 = X2 - X1 + 7 / np.sqrt(2)
g = [g1, g2, g3, g4]
```

Importance sampling evaluates the four components at each sample and takes the smallest value as the value of the system. For the keys of a system, see [Systems: Overview and Keys](../systems/index.md), and for this problem with the `mpp_normal` method, see the [Systems Simulate Example](../systems/simulate.md).

The problem also defines the `ISplot` key, which turns on the importance sampling proposal diagnostic figures (see [`ISplot`](../index.md#isplot)):

```python
"ISplot": {
    "x_var": "X1",
    "x_lim": [-8, 8],
    "y_var": "X2",
    "y_lim": [-8, 8],
},
```

!!! note "Comparison with the paper"
    Dai et al. (2015) report 2.21 × 10⁻³ from 10⁶ direct Monte Carlo samples, with a standard error of about 2%. The MCMC importance sampling estimate below, 2.238 × 10⁻³ with `cv = 0.029`, is 1.3% higher, 0.4 standard errors of the difference between the two estimates.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Dai_1-aba20.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#monte-carlo).

### Header Information

| Field | Value |
|---|---|
| Problem | `Dai 1` |
| Request ID | `6cf1dba3cf9040c997c97085a94aba20` |
| Run time | `00 min 03.44 sec` |

### Stochastic Variables Definition

| var_name | var_type | mean | std | param1 | param2 |
|---|---|---:|---:|---:|---:|
| X1 | Normal | 0 | 1 | 0 | 1 |
| X2 | Normal | 0 | 1 | 0 | 1 |

### Monte Carlo Results (with Importance Sampling)

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is | method | bandwidth | chains | length | burn_in | thinning |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---:|
| 2.8425 | 2.238e−3 | 0.02932 | 0.05 | 2,000 | 0 | 1 | True | True | mcmc+kde | 0.2510 | 8 | 500 | 200 | 3 |

The `method` value `mcmc+kde` combines the sampling method (`is_method`) and the fitting method (`is_mcmc_fit_method`). The columns `chains`, `length`, `burn_in`, and `thinning` appear only for MCMC runs.

### Monte Carlo Variable Statistics and Correlations (Proposal Samples)

!!! warning "Statistics describe the proposal samples"
    As with any importance sampling run, these statistics describe the samples drawn from the proposal distribution, not the original input distributions. The histograms in **Figures 9 and 10** also show the proposal samples.

| var_name | mean | std | %_oob | cor_x | X1 | X2 |
|---|---:|---:|---:|---|---:|---:|
| X1 | 0.6167 | 2.4673 | 0 | X1 | 1.0000 | −0.1275 |
| X2 | 0.5755 | 2.5689 | 0 | X2 | −0.1275 | 1.0000 |

### MCMC Diagnostics

This table appears in the worksheet under **Importance sampling method-specific results (mcmc+kde)**. It summarizes the norm of the MCMC samples in standard normal space (u-space), that is, each sample's distance from the origin.

| mean | sd | eti89_lb | eti89_ub | ess_bulk | ess_tail | r_hat | mcse_mean | mcse_sd |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3.6408 | 0.3778 | 3.1025 | 4.2774 | 21.56 | 97.38 | 1.287 | 0.08089 | 0.008435 |

For what each column means and how to use it, see [MCMC Diagnostics](../results-tables.md#mcmc-diagnostics).

### Notes Reported by Brinkpy

1. Validation (components 'g1', 'g2', 'g3', 'g4'): Limit state function 'LSF' output shape validation required 2 function calls.
2. Monte Carlo: Creation of importance sampling proposal distribution required 13697 calls to the limit state function.
3. Monte Carlo: Completed 1 cycle with `2.00e+03` samples.
4. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- The probability of failure is `pf ≈ 2.24 × 10⁻³` (`beta ≈ 2.84`), and `cv = 0.0293` is well below `max_cv = 0.05` after one cycle of 2,000 samples (note 3). The estimate is within 0.4 standard errors of Dai et al.'s Monte Carlo value, 2.21 × 10⁻³ (see the comparison under [Problem File Used](#problem-file-used)).
- **Figure 5** shows where each chain went. Every part of the failure region has at least one chain: chains 1, 5, and 6 in the upper-right curved part, chain 0 in the lower-left curved part, chains 3 and 4 in the upper-left band, and chains 2 and 7 in the lower-right band.
- `r_hat = 1.287` is far above the 1.01 often recommended in the MCMC literature, and `ess_bulk` is only 22. Both come from the two distances: the chains in the curved parts stay just above 3 from the origin, and those in the bands just above 3.5 (**Figures 1 to 3**). In the rank plot of **Figure 4**, chains 0, 1, 5, and 6 hold all the low ranks and the other chains all the high ranks.
- Each chain mixes within its part: its trace moves around a stable level without trends, and its autocorrelation decays within about 20 steps (**Figure 4**). Longer chains would not lower `r_hat`, because the chains would still sample different parts.
- A high `r_hat` from separate parts does not make the result wrong. The MCMC samples only build the proposal distribution, and `cv` measures the precision of the probability of failure (see [MCMC Diagnostics](../results-tables.md#mcmc-diagnostics)).
- The proposal distribution weights the samples of every chain equally, so each part gets a share of the proposal in proportion to its number of chains. The curved parts hold about 80% of the probability of failure, and here they have 4 of the 8 chains. In runs where fewer chains reach them, the proposal places fewer samples there and `cv` tends to be larger. The importance sampling weights keep the estimate correct either way.

## Generated Figures

The PDF result file of this run is `Dai_1-aba20.pdf`.

### Figures 1 to 3: Trace of Sample Norms in u-space

Each row shows one chain. The left plot traces the norm of the chain's samples at each MCMC step, with the burn-in steps shaded gray. The right plot shows the distribution of the norms after burn-in. Well-mixed chains move up and down around a stable level, without long trends.

![Dai 1 MCMC trace plots for chains 0 to 2](../images/dai1-aba20-01-mcmc-trace-chains-0-2.png)

![Dai 1 MCMC trace plots for chains 3 to 5](../images/dai1-aba20-02-mcmc-trace-chains-3-5.png)

![Dai 1 MCMC trace plots for chains 6 and 7](../images/dai1-aba20-03-mcmc-trace-chains-6-7.png)

### Figure 4: Chain Convergence Diagnostics

The rank plot shows, for each chain, how its samples rank among the samples of all chains. When the chains sample the same distribution, the bars of every chain are roughly level. The autocorrelation plot shows how strongly each sample depends on earlier samples in the same chain. Faster decay toward zero means more independent information per sample, which gives a larger effective sample size (`ess_bulk`, `ess_tail`).

![Dai 1 MCMC chain convergence diagnostics](../images/dai1-aba20-04-mcmc-convergence.png)

### Figure 5: MCMC Samples by Chain (u-space)

The MCMC samples kept after burn-in and thinning, in standard normal space, with one color per chain (the same colors as in Figure 4). The red curve is the limit state surface, and the dash-dot curves are contours of the standard normal probability density.

![Dai 1 MCMC samples by chain u-space](../images/dai1-aba20-05-mcmc-chains-u-space.png)

### Figure 6: MCMC Samples by Chain (x-space)

The same samples in the original variable space (`X1`, `X2`). Because both variables are standard normal, this figure matches Figure 5.

![Dai 1 MCMC samples by chain x-space](../images/dai1-aba20-06-mcmc-chains-x-space.png)

### Figure 7: IS Proposal Diagnostics (u-space)

The same MCMC samples, colored by the density of the proposal distribution fitted to them.

![Dai 1 MCMC-KDE proposal diagnostics u-space](../images/dai1-aba20-07-is-proposal-u-space.png)

### Figure 8: IS Proposal Diagnostics (x-space)

The same as Figure 7, in the original variable space.

![Dai 1 MCMC-KDE proposal diagnostics x-space](../images/dai1-aba20-08-is-proposal-x-space.png)

### Figure 9: IS Histogram — `X1`

![Dai 1 MCMC IS histogram for X1](../images/dai1-aba20-09-X1-histogram.png)

### Figure 10: IS Histogram — `X2`

![Dai 1 MCMC IS histogram for X2](../images/dai1-aba20-10-X2-histogram.png)

### Figure 11: Limit State Function Histogram (Importance Sampling)

![Dai 1 MCMC limit state function histogram with IS](../images/dai1-aba20-11-lsf-histogram.png)

## Second Problem: AuBeck2 (Parts at the Same Distance)

This section runs a different problem, `AuBeck2` (`problems/AuBeck2.py`), the series system of Au and Beck (1999) used in the [Importance Sampling](importance-sampling.md) example (see its [Modeling Problem](importance-sampling.md#the-modeling-problem)). The Dai 1 parts above lie at two different distances from the origin, which raised `r_hat`. `AuBeck2` shows the opposite case: its failure region has three parts, all about 5 from the origin (**AuBeck2 Figure 5**, Figure 5 of this run's PDF result file, `Au_and_Beck_2-b02aa.pdf`). A run with the same `mcmc` profile (`Au_and_Beck_2-b02aa.xlsx`) gave:

| beta | pf | cv | r_hat | ess_bulk | ess_tail |
|---:|---:|---:|---:|---:|---:|
| 4.7705 | 9.186e−7 | 0.02762 | 1.023 | 599.5 | 1110 |

- **AuBeck2 Figure 5** shows that the chains split over the three parts: chains 2, 3, 4, 6, and 7 on the arc along the top (component `g1`), chain 0 in the upper-right part (component `g2`), and chains 1 and 5 in the lower-left part (also `g2`). The arc and the upper-right part meet, so a chain can move from one to the other, as chains 2 and 7 do.
- `r_hat = 1.023` is close to 1. Chains in different parts have similar norms, so the parts don't raise it, and `r_hat` alone can't show whether the chains found every part. **AuBeck2 Figure 5** shows that.
- The KDE run on the [Importance Sampling](importance-sampling.md) page gives `9.077e−7` with `cv = 0.037`, 1.2% lower, 0.26 standard errors of the difference. Building the proposal with MCMC took 13,918 limit state function calls, about 9 times fewer than with KDE. That matters most when each call is expensive.

!!! note "Comparison with the paper"
    Au and Beck (1999) build the proposal distribution with MCMC and publish `pf = 6.97e−7`. The paper names two design points, (0, 5) and (5/√2, 5/√2), and its figures show only `T2 ≥ 0`. The second limit state, c²/2 − `T1`·`T2`, also fails where both variables are negative, so there is a third design point, (−5/√2, −5/√2), at the same distance from the origin. That is the lower-left part in **AuBeck2 Figure 5**.

    With `T2` bounded below by 0 (`"lb": [-np.inf, 0.0]` in `StochasticVariables`), the region the paper's figures show, the same profile (`Au_and_Beck_2_T2_bounded-da2df.xlsx`) gives `pf = 1.362e−6` with `cv = 0.025`. That is the probability of failure given `T2 ≥ 0`, because Brinkpy removes the samples outside the bounds (see [Bounds and Truncation](../index.md#bounds-and-truncation)). To get it, Brinkpy divided by the probability of `T2 ≥ 0`, which it estimated as 0.5008 and reports in a note. Multiplied back, the probability of failing with `T2 ≥ 0`, the quantity the paper publishes, is 6.822e−7, 2.1% below the published value. Over all values of the variables, the MCMC estimate above, `9.186e−7`, and the KDE estimate on the [Importance Sampling](importance-sampling.md) page, `9.077e−7`, are 35% and 33% above 6.822e−7: the lower-left part adds about a quarter of the probability of failure.

    **Source:** Au, S. K. and Beck, J. L., "A new adaptive importance sampling scheme for reliability calculations," *Structural Safety*, vol. 21, no. 2, 1999, pp. 135–158. [→](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf)

### AuBeck2 Figure 5: MCMC Samples by Chain (u-space)

![AuBeck2 MCMC samples by chain u-space](../images/au2-b02aa-01-mcmc-chains-u-space.png)
