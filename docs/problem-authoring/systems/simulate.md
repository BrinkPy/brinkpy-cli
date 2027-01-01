---
title: "Systems Simulate Example: Dai 1 (Importance Sampling of a Series System)"
description: "Importance sampling of a series system with four components, with proposals centered on the design points and built by MCMC, and how their diagnostics behave."
---

# Systems Simulate Example: Dai 1 (Importance Sampling of a Series System)

This page documents `simulate` runs of a series system with importance sampling (`-i`) and two proposal methods. The first, `mpp_normal`, is centered on the design point of each component, so it reaches every part of the failure region without a search. The second, `mcmc`, builds the proposal from Markov chains that move through the failure region, and the page shows how its diagnostics behave when the chains sample separate parts. A last section runs the `AuBeck2` problem, where one component has two design points, with both methods. For the keys of a system problem, see [Systems: Overview and Keys](index.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.
    - The worksheet has one section per component. The tables below put the components side by side, one row or column per component.

## The Modeling Problem

This example is a mathematical benchmark, not a physical model. Dai et al. (2015) designed it to test importance sampling methods on a failure region with four separate parts. It is a series system of four components with two standard normal variables, `X1` and `X2`:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `X1` | First variable | none | Standard normal | 0 | 1 | |
| `X2` | Second variable | none | Standard normal | 0 | 1 | |

Each component fails in its own part of the variable space. `g1` and `g2` fail on opposite sides of the origin along the diagonal `X1 = X2`, at a distance of 3, and their limit state surfaces curve away from the origin. `g3` and `g4` fail on opposite sides along the other diagonal, at a distance of 3.5, and their surfaces are flat. Dai et al. (2015) report a probability of failure of 2.21 × 10⁻³.

The four parts are separate, so a method that searches the failure region can miss some of them. Here each component has its own design point, and the `mpp_normal` proposal method centers part of its proposal distribution on each one, so it reaches all four parts without a search. The [MCMC run](#second-proposal-mcmc) below finds them by starting its chains from points spread over the failure region.

## Run Context

Problem module:

- [`problems/Dai1.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/Dai1.py)

Recorded result set: `Dai_1-4fd55` (.xlsx, .json, .py, .pickle, .pdf) and `profile-4fd55.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `mpp-normal`, a custom profile shown under [Profile Customization](#profile-customization) below.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy simulate mpp-normal -i
```

The `mpp_normal` method needs the design points from FORM, so the CLI turns on FORM for this run and prints a warning that says so.

## Profile Customization

The importance sampling method is set in the profile, not on the command line. This run uses a profile named `mpp-normal`, which differs from the defaults only in this option:

```yaml
reliability_options:
  is_method: mpp_normal
```

To create and edit a profile, see [Profiles](../../profiles/index.md). For every option, see [Importance Sampling Settings](../../profiles/profile-reference.md#importance-sampling-settings).

## Problem File Used

**Source:** Dai, H., Zhang, H., Rasmussen, K. J. R., and Wang, W. (2015). Wavelet density-based adaptive importance sampling method. *Structural Safety*, 52, 161–169. Example 1. [→](https://doi.org/10.1016/j.strusafe.2014.02.003)

`Dai1.py` defines:

- Stochastic variables: `X1`, `X2`, both standard normal (μ = 0, σ = 1)
- No deterministic variables
- A series system of four components, defined by one function that returns the value of each component:

```python
"SystemProblem": {
    "logic": "series",
    "components": ["g1", "g2", "g3", "g4"],
    "LimitStateFunction": LSF,
    "LSFisVectorized": True,
    "LSFisSmooth": True,
    "LSFisParallelizable": True,
    "LSFreturnsGradient": False,
    "LSFreturnsHessian": False,
    "LSFreturnsLandR": False,
},
```

```python
def LSF(X, D):
    X1, X2 = X

    # Limit state of each component, in the order of "components"
    g1 = 3 + (X1 - X2) ** 2 / 10 - (X1 + X2) / np.sqrt(2)
    g2 = 3 + (X1 - X2) ** 2 / 10 + (X1 + X2) / np.sqrt(2)
    g3 = X1 - X2 + 7 / np.sqrt(2)
    g4 = X2 - X1 + 7 / np.sqrt(2)
    g = [g1, g2, g3, g4]

    return g, [], [], [], []
```

The [MCMC run](#second-proposal-mcmc) below shows the four parts in its Figure 5.

## How the Proposal Is Built

For a series system, the `mpp_normal` proposal is a mixture of standard normal distributions, one centered at the design point of each component, each weighted by its FORM probability of failure. For parallel systems and cut sets, see [Importance Sampling at the Design Points](index.md#importance-sampling-at-the-design-points). Building the proposal needs no calls to the limit state function beyond those of FORM. The `mcmc` method first searches for failed samples, which for this problem took 13,697 calls in the [MCMC run](#second-proposal-mcmc) below.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Dai_1-4fd55.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Header Information

| Field | Value |
|---|---|
| Problem | `Dai 1` |
| Request ID | `1621d2c990674890ac96a5bcef84fd55` |
| Run time | `00 min 01.22 sec` |

### Monte Carlo Results (with Importance Sampling)

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is | method |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 2.861 | 2.111e−3 | 0.03881 | 0.05 | 3,000 | 0 | 3 | True | True | mpp_normal |

### Monte Carlo Variable Statistics and Correlations (Proposal Samples)

!!! warning "Statistics describe the proposal samples"
    As with any importance sampling run, these statistics describe the samples drawn from the proposal distribution, not the original input distributions.

| var_name | mean | std | %_oob | cor_x | X1 | X2 |
|---|---:|---:|---:|---|---:|---:|
| X1 | −0.03619 | 2.399 | 0 | X1 | 1 | 0.4897 |
| X2 | −0.01034 | 2.385 | 0 | X2 | 0.4897 | 1 |

### Design Points of the Proposal

These tables appear in the worksheet under **Importance sampling method-specific results (mpp_normal)**. The first gives the weight of each design point in the mixture, which is its share of the FORM probabilities of failure. The second gives the design points in standard normal space (u-space), which are the centers of the standard normal distributions. See [Design Points of a System](../results-tables.md#design-points-of-a-system).

| design_point | weight |
|---|---:|
| g1 | 0.4265 |
| g2 | 0.4265 |
| g3 | 0.07350 |
| g4 | 0.07350 |

| var_name | g1 | g2 | g3 | g4 |
|---|---:|---:|---:|---:|
| X1 | 2.121 | −2.121 | −2.475 | 2.475 |
| X2 | 2.121 | −2.121 | 2.475 | −2.475 |

### System Results

These are the results of the FORM analysis that the proposal is built on, not of the simulation. Its system probability of failure, 3.164 × 10⁻³, is larger than the importance sampling estimate, because FORM puts a plane in place of the curved surfaces of `g1` and `g2` (see the [Interpretation Snapshot](#interpretation-snapshot)).

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 2.730 | 3.164e−3 | False | series | 31 |

| component_cor | g1 | g2 | g3 | g4 |
|---|---:|---:|---:|---:|
| g1 | 1 | −1 | 0 | 0 |
| g2 | −1 | 1 | 0 | 0 |
| g3 | 0 | 0 | 1 | −1 |
| g4 | 0 | 0 | −1 | 1 |

The worksheet gives correlations of 2 × 10⁻⁸ or less instead of `0`, from rounding.

### FORM Results of Each Component

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| g1 | 3.000 | 1.350e−3 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 6.000 |
| g2 | 3.000 | 1.350e−3 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 6.000 |
| g3 | 3.500 | 2.326e−4 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 4.950 |
| g4 | 3.500 | 2.326e−4 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 4.950 |

The worksheet also gives the design point and `alpha` of each component. The design points are the centers in [Design Points of the Proposal](#design-points-of-the-proposal).

### Notes Reported by Brinkpy

1. Monte Carlo: Running FORM/SORM to find the design point that the mpp_normal importance sampling method is centered on.
2. Validation (components 'g1', 'g2', 'g3', 'g4'): Limit state function 'LSF' output shape validation required 2 function calls.
3. Monte Carlo: Creation of importance sampling proposal distribution required 0 calls to the limit state function.
4. Monte Carlo: Completed 3 cycles with `1.00e+03` samples per cycle.
5. Monte Carlo: Load and resistance histograms are not available for system problems.

!!! note "Comparison with the paper"
    Dai et al. (2015) report 2.21 × 10⁻³ from 10⁶ direct Monte Carlo samples, with a standard error of about 2%. The `mpp_normal` importance sampling estimate above, 2.111 × 10⁻³ with `cv = 0.039`, is 4.5% lower, 1.05 standard errors of the difference between the two estimates. FORM gives 3.164 × 10⁻³, 43% higher, because the surfaces of `g1` and `g2` curve away from the origin (see the [Interpretation Snapshot](#interpretation-snapshot)).

## Interpretation Snapshot

- Importance sampling gives `pf` = 2.111 × 10⁻³ (`beta = 2.861`) with `cv = 0.039`, a standard error of about 8.2 × 10⁻⁵, 4.5% below Dai et al.'s Monte Carlo value, 2.21 × 10⁻³, 1.05 standard errors of the difference (see the comparison above). The run needed 3,000 samples, plus 31 calls to the limit state function for the analysis that found the design points (`lsf_calls`).
- The four components count 44 calls (`lsf_count`), more than the 31 actual calls, because they share one function, and a call at a point gives the values of all four (see [System Results](../results-tables.md#system-results)).
- The FORM system probability of failure, 3.164 × 10⁻³, is 43% higher than Dai et al.'s 2.21 × 10⁻³. For `g3` and `g4`, whose limit state surfaces are flat, FORM is exact: Φ(−3.5) = 2.326 × 10⁻⁴ each. The excess, about 9.5 × 10⁻⁴, comes from `g1` and `g2`, with 1.350 × 10⁻³ each. Their surfaces curve away from the origin, so the plane FORM puts in their place also includes points that don't fail. Importance sampling evaluates the limit state function itself, so the curvature doesn't affect it.
- SORM accounts for that curvature. An `analyze -s` run of the same file (`Dai_1-bc33a.xlsx`) gives SORM's system `pf` = 2.222 × 10⁻³ (`beta = 2.845`), 0.5% from Dai et al.'s value and 5.3% above the importance sampling estimate, 1.4 of its standard errors. SORM lowers `g1` and `g2` to 8.787 × 10⁻⁴ each and leaves `g3` and `g4` unchanged. It needed 127 calls to the limit state function, because the function returns no derivatives and SORM computes them by finite differences.
- The mixture weights in [Design Points of the Proposal](#design-points-of-the-proposal) are each component's share of the FORM probabilities of failure, so they share FORM's error. `g1` and `g2` get 0.4265 each, but with the SORM probabilities of failure above, each holds about 0.40 (8.787 × 10⁻⁴ of 2.222 × 10⁻³). The mixture weights only decide how many samples come from each center. Each sample also has its own weight, the ratio of the original density to the mixture density, which corrects for that choice, so the estimate is unbiased whatever the mixture weights are. They only need to put enough samples in every part of the failure region.
- The pairs `g1`, `g2` and `g3`, `g4` have correlations of `-1`, because each pair fails in opposite directions from the origin, and the pairs are uncorrelated with each other. A sample can't fail two components of a pair at the same time, so the system probability of failure is close to the sum of the four components'.
- The variable statistics describe the proposal samples, which spread over the four parts of the failure region, so their standard deviations are about 2.4.

## Generated Figures

The PDF result file of this run is `Dai_1-4fd55.pdf`. It also has the importance factors of each component as Figures 1 to 4 and the histogram of each variable as Figures 5 and 6, not shown here. The `mpp_normal` method draws no proposal diagnostics figures, because it isn't fitted to samples. The [`ISplot`](../index.md#isplot) key is used only by the other methods.

### Figure 7: Histogram of the System Limit State Function Values (Importance Sampling)

![Dai 1 system limit state function histogram with importance sampling](../images/dai1-4fd55-01-lsf-histogram.png)

For a series system, the value at each sample is the smallest of the four components' values. A large share of the proposal samples fail (blue bars, `g < 0`), because the proposal is centered on the limit state surfaces. Each sample's importance sampling weight then turns the failed samples into the probability of failure.

## Second Proposal: MCMC

This section runs the same problem with the `mcmc` proposal method. Markov chains start from points spread over the failure region and move through it, and a kernel density estimation (KDE) fitted to their samples becomes the proposal distribution. Each chain usually stays in the part where it starts, so the chains can find the four parts without design points, and the diagnostics show what happens when the chains sample different parts.

Recorded result set: `Dai_1-aba20` (.xlsx, .json, .py, .pickle, .pdf) and `profile-aba20.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`. It uses a profile named `mcmc` that differs from the defaults only in `is_method`:

```yaml
reliability_options:
  is_method: mcmc
```

```bash
brinkpy simulate mcmc -i
```

The MCMC options keep their defaults: 8 chains of 200 + 500 × 3 = 1,700 steps, each contributing 500 samples after the burn-in of 200 steps and a thinning of 3 (see [MCMC Importance Sampling Settings](../../profiles/profile-reference.md#mcmc-importance-sampling-settings)). This problem has four parts, and the default eight chains make it likely that every part gets at least one chain. The `ISplot` key of `Dai1.py` turns on the figures of the MCMC samples and the proposal (see [`ISplot`](../index.md#isplot)):

```python
"ISplot": {
    "x_var": "X1",
    "x_lim": [-8, 8],
    "y_var": "X2",
    "y_lim": [-8, 8],
},
```

### MCMC Run Results

The tables below are transcribed from the `Results` worksheet in `Dai_1-aba20.xlsx` (request ID `6cf1dba3cf9040c997c97085a94aba20`, run time 3.44 seconds).

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is | method | bandwidth | chains | length | burn_in | thinning |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|---:|---:|
| 2.842 | 2.238e−3 | 0.02932 | 0.05 | 2,000 | 0 | 1 | True | True | mcmc+kde | 0.2510 | 8 | 500 | 200 | 3 |

The MCMC diagnostics summarize the norm of the MCMC samples in standard normal space, that is, each sample's distance from the origin (see [MCMC Diagnostics](../results-tables.md#mcmc-diagnostics)):

| mean | sd | eti89_lb | eti89_ub | ess_bulk | ess_tail | r_hat | mcse_mean | mcse_sd |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3.641 | 0.3778 | 3.102 | 4.277 | 21.56 | 97.38 | 1.287 | 0.08089 | 8.435e−3 |

The statistics of the proposal samples are means of 0.6167 and 0.5755 and standard deviations of 2.467 and 2.569 for `X1` and `X2`, with a correlation of −0.1275.

Notes reported by Brinkpy:

1. Validation (components 'g1', 'g2', 'g3', 'g4'): Limit state function 'LSF' output shape validation required 2 function calls.
2. Monte Carlo: Creation of importance sampling proposal distribution required 13697 calls to the limit state function.
3. Monte Carlo: Completed 1 cycle with `2.00e+03` samples.
4. Monte Carlo: Load and resistance histograms are not available for system problems.

!!! note "Comparison with the paper"
    Dai et al. (2015) report 2.21 × 10⁻³ from 10⁶ direct Monte Carlo samples, with a standard error of about 2%. The MCMC importance sampling estimate above, 2.238 × 10⁻³ with `cv = 0.029`, is 1.3% higher, 0.4 standard errors of the difference between the two estimates. The `mpp_normal` estimate of the first run, 2.111 × 10⁻³, is 4.5% lower.

### MCMC Run Interpretation

- The estimate, `pf` ≈ 2.24 × 10⁻³ (`beta ≈ 2.84`), reached `cv = 0.0293` after one cycle of 2,000 samples (note 3). Building the proposal took 13,697 calls to the limit state function (note 2), which `mpp_normal` doesn't need.
- **Figure 5** shows where each chain went. Every part of the failure region has at least one chain: chains 1, 5, and 6 in the upper-right curved part, chain 0 in the lower-left curved part, chains 3 and 4 in the upper-left band, and chains 2 and 7 in the lower-right band.
- `r_hat = 1.287` is far above the 1.01 often recommended in the MCMC literature, and `ess_bulk` is only 22. Both come from the two distances: the chains in the curved parts stay just above 3 from the origin, and those in the bands just above 3.5 (**Figures 1 to 3**). In the rank plot of **Figure 4**, chains 0, 1, 5, and 6 hold all the low ranks and the other chains all the high ranks.
- Each chain mixes within its part: its trace moves around a stable level without trends, and its autocorrelation decays within about 20 steps (**Figure 4**). Longer chains would not lower `r_hat`, because the chains would still sample different parts.
- A high `r_hat` from separate parts does not make the result wrong. The MCMC samples only build the proposal distribution, and `cv` measures the precision of the probability of failure (see [MCMC Diagnostics](../results-tables.md#mcmc-diagnostics)). For one failure region, where all the chains sample the same part, see the [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md) example.
- The proposal distribution weights the samples of every chain equally, so each part gets a share of the proposal in proportion to its number of chains. The curved parts hold about 80% of the probability of failure, and here they have 4 of the 8 chains. In runs where fewer chains reach them, the proposal places fewer samples there and `cv` tends to be larger. The importance sampling weights keep the estimate correct either way.

### MCMC Run Figures

The PDF result file of this run is `Dai_1-aba20.pdf`. It also has the MCMC samples and the proposal in the original variable space as Figures 6 and 8, which match Figures 5 and 7 because both variables are standard normal, and the histogram of each variable as Figures 9 and 10.

#### Figures 1 to 3: Trace of Sample Norms in u-space

Each row shows one chain. The left plot traces the norm of the chain's samples at each MCMC step, with the burn-in steps shaded gray. The right plot shows the distribution of the norms after burn-in.

![Dai 1 MCMC trace plots for chains 0 to 2](../images/dai1-aba20-01-mcmc-trace-chains-0-2.png)

![Dai 1 MCMC trace plots for chains 3 to 5](../images/dai1-aba20-02-mcmc-trace-chains-3-5.png)

![Dai 1 MCMC trace plots for chains 6 and 7](../images/dai1-aba20-03-mcmc-trace-chains-6-7.png)

#### Figure 4: Chain Convergence Diagnostics

The rank plot shows, for each chain, how its samples rank among the samples of all chains. When the chains sample the same distribution, the bars of every chain are roughly level. The autocorrelation plot shows how strongly each sample depends on earlier samples in the same chain.

![Dai 1 MCMC chain convergence diagnostics](../images/dai1-aba20-04-mcmc-convergence.png)

#### Figure 5: MCMC Samples by Chain (u-space)

The MCMC samples kept after burn-in and thinning, in standard normal space, with one color per chain (the same colors as in Figure 4). The red curve is the limit state surface, and the dash-dot curves are contours of the standard normal probability density.

![Dai 1 MCMC samples by chain u-space](../images/dai1-aba20-05-mcmc-chains-u-space.png)

#### Figure 7: IS Proposal Diagnostics (u-space)

The same MCMC samples, colored by the density of the proposal distribution fitted to them.

![Dai 1 MCMC-KDE proposal diagnostics u-space](../images/dai1-aba20-07-is-proposal-u-space.png)

#### Figure 11: Limit State Function Histogram (Importance Sampling)

![Dai 1 MCMC limit state function histogram with IS](../images/dai1-aba20-11-lsf-histogram.png)

## Second Problem: AuBeck2 (A Component with Two Design Points)

This section runs the `AuBeck2` problem ([`problems/AuBeck2.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/AuBeck2.py)), the series system of Au and Beck (1999) shown in [One Function for All Components](index.md#one-function-for-all-components), with two standard normal variables, `T1` and `T2`, and `c` = 5. Its component `g1 = c − 1 − T2 + exp(−T1²/10) + (T1/5)⁴` fails above a curve near `T2` = 5, and `g2 = c²/2 − T1 × T2` fails beyond both branches of a hyperbola, so the failure region has three parts, all about 5 from the origin.

With the `mpp-normal` profile of the first run (`Au_and_Beck_2-4ddbc.xlsx`), it gave:

| beta | pf | cv | size | method |
|---:|---:|---:|---:|---|
| 4.839 | 6.529e−7 | 0.04481 | 4,000 | mpp_normal |

The mixture has two centers, one for each component, each with a weight of 0.5:

| var_name | g1 | g2 |
|---|---:|---:|
| T1 | 0 | 3.536 |
| T2 | 5.000 | 3.536 |

- The second component, `g2 = c²/2 - T1·T2` with `c = 5`, fails where `T1·T2 > 12.5`. That happens in two parts, one where both variables are positive and one where both are negative. Each part has its own design point, (3.54, 3.54) and (−3.54, −3.54), both at a distance of 5 from the origin. FORM finds one design point per component, here the first, so the mixture has no center near the second.
- The estimate, 6.529 × 10⁻⁷, matches the probability of failure without the part where both variables are negative: 0.9 standard errors of the difference from Brinkpy's estimate of the probability of failing with `T2 ≥ 0`, 6.822 × 10⁻⁷, and 6.3% below Au and Beck's published 6.97 × 10⁻⁷ for that region. It is 29% below the MCMC estimate over the whole failure region below, 9.186 × 10⁻⁷, 6.9 standard errors of the difference: it leaves out the part the mixture misses.
- The small `cv` doesn't reveal the missing part. It measures the precision of the estimate over the parts the proposal reaches. Few samples ever land in a part the proposal leaves out, so the estimate is too low with a small `cv`.

!!! tip "When to use `mpp_normal` for a system"
    `mpp_normal` is efficient when each component has one design point, which FORM finds: it needs no samples to build the proposal and few to reach the target `cv`. When a component may fail in more than one part of the variable space, as `g2` here, use `mcmc`, whose chains start from points spread over the failure region, and check the **MCMC: Samples by Chain** figures for every part, as below.

With the `mcmc` profile of the [second proposal](#second-proposal-mcmc) above (`Au_and_Beck_2-b02aa.xlsx`), the same problem gave:

| beta | pf | cv | r_hat | ess_bulk | ess_tail |
|---:|---:|---:|---:|---:|---:|
| 4.771 | 9.186e−7 | 0.02762 | 1.023 | 599.5 | 1,110 |

- **AuBeck2 Figure 5** shows that the chains split over the three parts: chains 2, 3, 4, 6, and 7 on the arc along the top (component `g1`), chain 0 in the upper-right part (component `g2`), and chains 1 and 5 in the lower-left part (also `g2`). The arc and the upper-right part meet, so a chain can move from one to the other, as chains 2 and 7 do.
- `r_hat = 1.023` is close to 1. Chains in different parts have similar norms, so the parts don't raise it, and `r_hat` alone can't show whether the chains found every part. **AuBeck2 Figure 5** shows that.
- Building the proposal with MCMC took 13,918 limit state function calls. That cost matters most when each call is expensive.

!!! note "Comparison with the paper"
    Au and Beck (1999) build the proposal distribution with MCMC and publish `pf` = 6.97 × 10⁻⁷. The paper names two design points, (0, 5) and (5/√2, 5/√2), and its figures show only `T2 ≥ 0`. The second limit state, c²/2 − `T1`·`T2`, also fails where both variables are negative, so there is a third design point, (−5/√2, −5/√2), at the same distance from the origin. That is the lower-left part in **AuBeck2 Figure 5**.

    With `T2` bounded below by 0 (`"lb": [-np.inf, 0.0]` in `StochasticVariables`), the region the paper's figures show, the `mcmc` profile (`Au_and_Beck_2_T2_bounded-da2df.xlsx`) gives `pf` = 1.362 × 10⁻⁶ with `cv = 0.025`. That is the probability of failure given `T2 ≥ 0`, because Brinkpy removes the samples outside the bounds (see [Bounds and Truncation](../index.md#bounds-and-truncation)). To get it, Brinkpy divided by the probability of `T2 ≥ 0`, which it estimated as 0.5008 and reports in a note. Multiplied back, the probability of failing with `T2 ≥ 0`, the quantity the paper publishes, is 6.822 × 10⁻⁷, 2.1% below the published value. Over all values of the variables, the MCMC estimate above, 9.186 × 10⁻⁷, is 35% above 6.822 × 10⁻⁷: the lower-left part adds about a quarter of the probability of failure.

### AuBeck2 Figure 5: MCMC Samples by Chain (u-space)

Figure 5 of the PDF result file of the `mcmc` run, `Au_and_Beck_2-b02aa.pdf`.

![AuBeck2 MCMC samples by chain u-space](../images/au2-b02aa-01-mcmc-chains-u-space.png)

**Source:** Au, S. K., and Beck, J. L. (1999). A new adaptive importance sampling scheme for reliability calculations. *Structural Safety*, 21(2), 135–158. [→](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf)
