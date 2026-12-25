---
title: "Systems Simulate Example: Dai 1 (Importance Sampling at the Design Points)"
description: "Importance sampling of a series system with four components, with a proposal centered on each design point, and its limit when a component has two of them."
---

# Systems Simulate Example: Dai 1 (Importance Sampling at the Design Points)

This page documents a `simulate` run of a series system with importance sampling (`-i`) and the `mpp_normal` proposal method. For a system, this proposal is centered on the design point of each component, so it reaches every part of the failure region without a search. A short section at the end runs the `AuBeck2` problem, where one component has two design points and the proposal misses one of them. For the keys of a system problem, see [Systems: Overview and Keys](index.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.
    - The worksheet has one section per component. The tables below put the components side by side, one row or column per component.

## The Modeling Problem

This example is the mathematical benchmark of Dai et al. (2015), a series system of four components with two standard normal variables, `X1` and `X2`, described in the [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md#the-modeling-problem) example. Each component fails in its own part of the variable space. `g1` and `g2` fail on opposite sides of the origin along the diagonal `X1 = X2`, at a distance of 3, and their limit state surfaces curve away from the origin. `g3` and `g4` fail on opposite sides along the other diagonal, at a distance of 3.5, and their surfaces are flat. Dai et al. (2015) report a probability of failure of 2.21 × 10⁻³.

The four parts are separate, so a method that searches the failure region can miss some of them. Here each component has its own design point, and the `mpp_normal` proposal method centers part of its proposal distribution on each one, so it reaches all four parts without a search.

## Run Context

Problem module:

- `problems/Dai1.py`

Recorded result set: `Dai_1-4fd55` (.xlsx, .json, .py, .pickle, .pdf) and `profile-4fd55.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `mpp-normal`, a custom profile shown under [Profile Customization](#profile-customization) below
- `run_type: simulate`
- `include_mc: true`
- `mc_with_is: true`
- `is_method: mpp_normal`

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

**Source:** Dai, H., Zhang, H., Rasmussen, K. J. R., and Wang, W., "Wavelet density-based adaptive importance sampling method," *Structural Safety*, vol. 52, 2015, pp. 161–169, Example 1. [→](https://doi.org/10.1016/j.strusafe.2014.02.003)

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

The [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md#figure-5-mcmc-samples-by-chain-u-space) example shows the four parts in a figure.

!!! note "Comparison with the paper"
    Dai et al. (2015) report 2.21 × 10⁻³ from 10⁶ direct Monte Carlo samples, with a standard error of about 2%. The `mpp_normal` importance sampling estimate below, 0.002111 with `cv = 0.039`, is 4.5% lower, 1.05 standard errors of the difference between the two estimates. FORM gives 0.003164, 43% higher, because the surfaces of `g1` and `g2` curve away from the origin (see the [Interpretation Snapshot](#interpretation-snapshot)).

## How the Proposal Is Built

For a problem with one limit state function, `mpp_normal` samples a standard normal distribution centered at the design point (the most probable point, MPP) that FORM finds. For a system, the proposal is a mixture of standard normal distributions, one centered at each design point that leads to failure:

| `logic` | Centers of the mixture |
|---|---|
| `"series"` | The design point of each component |
| `"parallel"` | The joint design point of all the components |
| `"cut_sets"` | The design point of each cut set: its component's own for a cut set of one component, the joint design point of its components otherwise |

Each center is weighted by its probability of failure from FORM, or from SORM if the run includes SORM. A center whose probability of failure is 0, such as a group of components that can't fail together, is left out. If no center remains, the run stops with a message to use the `mcmc` method instead.

Building this proposal needs no calls to the limit state function beyond those of FORM. The `kde`, `mixture`, and `mcmc` methods first search for failed samples to fit the proposal to, which for this problem took 13,703 calls in the [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md) example.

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
| 2.861 | 0.002111 | 0.03881 | 0.05 | 3,000 | 0 | 3 | True | True | mpp_normal |

### Monte Carlo Variable Statistics and Correlations (Proposal Samples)

!!! warning "Statistics describe the proposal samples"
    As with any importance sampling run, these statistics describe the samples drawn from the proposal distribution, not the original input distributions.

| var_name | mean | std | %_oob | cor_x | X1 | X2 |
|---|---:|---:|---:|---|---:|---:|
| X1 | -0.03619 | 2.399 | 0 | X1 | 1 | 0.4897 |
| X2 | -0.01034 | 2.385 | 0 | X2 | 0.4897 | 1 |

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
| X1 | 2.121 | -2.121 | -2.475 | 2.475 |
| X2 | 2.121 | -2.121 | 2.475 | -2.475 |

### System Results

These are the results of the FORM analysis that the proposal is built on, not of the simulation. Its system probability of failure, 0.003164, is larger than the importance sampling estimate, because FORM puts a plane in place of the curved surfaces of `g1` and `g2` (see the [Interpretation Snapshot](#interpretation-snapshot)).

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 2.730 | 0.003164 | False | series | 31 |

| component_cor | g1 | g2 | g3 | g4 |
|---|---:|---:|---:|---:|
| g1 | 1 | -1 | 0 | 0 |
| g2 | -1 | 1 | 0 | 0 |
| g3 | 0 | 0 | 1 | -1 |
| g4 | 0 | 0 | -1 | 1 |

The worksheet gives correlations of `2e-8` or less instead of `0`, from rounding.

### FORM Results of Each Component

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| g1 | 3.000 | 0.001350 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 6.000 |
| g2 | 3.000 | 0.001350 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 6.000 |
| g3 | 3.500 | 2.326e-4 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 4.950 |
| g4 | 3.500 | 2.326e-4 | 3 | 3 | 11 | 0 | 0 | 3 | 1 | equality_constrained_sqp | 4.950 |

The worksheet also gives the design point and `alpha` of each component. The design points are the centers in [Design Points of the Proposal](#design-points-of-the-proposal).

### Notes Reported by Brinkpy

1. Monte Carlo: Running FORM/SORM to find the design point that the mpp_normal importance sampling method is centered on.
2. Validation (components 'g1', 'g2', 'g3', 'g4'): Limit state function 'LSF' output shape validation required 2 function calls.
3. Monte Carlo: Creation of importance sampling proposal distribution required 0 calls to the limit state function.
4. Monte Carlo: Completed 3 cycles with `1.00e+03` samples per cycle.
5. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- Importance sampling gives `pf = 0.002111` (`beta = 2.861`) with `cv = 0.039`, a standard error of about `8.2e-5`, 4.5% below Dai et al.'s Monte Carlo value, 2.21 × 10⁻³, 1.05 standard errors of the difference (see the comparison under [Problem File Used](#problem-file-used)). The run needed 3,000 samples, plus 31 calls to the limit state function for the analysis that found the design points (`lsf_calls`).
- The four components count 44 calls (`lsf_count`), more than the 31 actual calls, because they share one function, and a call at a point gives the values of all four (see [System Results](../results-tables.md#system-results)).
- The FORM system probability of failure, `0.003164`, is 43% higher than Dai et al.'s 2.21 × 10⁻³. For `g3` and `g4`, whose limit state surfaces are flat, FORM is exact: Φ(−3.5) = 2.326 × 10⁻⁴ each. The excess, about 0.00095, comes from `g1` and `g2`, with `0.001350` each. Their surfaces curve away from the origin, so the plane FORM puts in their place also includes points that don't fail. Importance sampling evaluates the limit state function itself, so the curvature doesn't affect it.
- SORM accounts for that curvature. An `analyze -s` run of the same file (`Dai_1-bc33a.xlsx`) gives SORM's system `pf = 0.002222` (`beta = 2.845`), 0.5% from Dai et al.'s value and 5.3% above the importance sampling estimate, 1.4 of its standard errors. SORM lowers `g1` and `g2` to `8.787e-4` each and leaves `g3` and `g4` unchanged. It needed 127 calls to the limit state function, because the function returns no derivatives and SORM computes them by finite differences.
- The mixture weights in [Design Points of the Proposal](#design-points-of-the-proposal) are each component's share of the FORM probabilities of failure, so they share FORM's error. `g1` and `g2` get 0.4265 each, but with the SORM probabilities of failure above, each holds about 0.40 (`8.787e-4` of `0.002222`). The mixture weights only decide how many samples come from each center. Each sample also has its own weight, the ratio of the original density to the mixture density, which corrects for that choice, so the estimate is unbiased whatever the mixture weights are. They only need to put enough samples in every part of the failure region.
- The pairs `g1`, `g2` and `g3`, `g4` have correlations of `-1`, because each pair fails in opposite directions from the origin, and the pairs are uncorrelated with each other. A sample can't fail two components of a pair at the same time, so the system probability of failure is close to the sum of the four components'.
- The variable statistics describe the proposal samples, which spread over the four parts of the failure region, so their standard deviations are about 2.4.

## Generated Figures

The PDF result file of this run is `Dai_1-4fd55.pdf`. It also has the importance factors of each component as Figures 1 to 4 and the histogram of each variable as Figures 5 and 6, not shown here. The `mpp_normal` method draws no proposal diagnostics figures, because it isn't fitted to samples. The [`ISplot`](../index.md#isplot) key is used only by the other methods.

### Figure 7: Histogram of the System Limit State Function Values (Importance Sampling)

![Dai 1 system limit state function histogram with importance sampling](../images/dai1-4fd55-01-lsf-histogram.png)

For a series system, the value at each sample is the smallest of the four components' values. A large share of the proposal samples fail (blue bars, `g < 0`), because the proposal is centered on the limit state surfaces. Each sample's importance sampling weight then turns the failed samples into the probability of failure.

## Second Problem: AuBeck2 (A Component with Two Design Points)

This section runs the `AuBeck2` problem (`problems/AuBeck2.py`), the series system of Au and Beck (1999) shown in [One Function for All Components](index.md#one-function-for-all-components) and described in the [Importance Sampling](../simulate/importance-sampling.md#the-modeling-problem) example, with the same profile. The run (`Au_and_Beck_2-4ddbc.xlsx`) gave:

| beta | pf | cv | size | method |
|---:|---:|---:|---:|---|
| 4.839 | 6.529e-7 | 0.04481 | 4,000 | mpp_normal |

The mixture has two centers, one for each component, each with a weight of 0.5:

| var_name | g1 | g2 |
|---|---:|---:|
| T1 | 0 | 3.536 |
| T2 | 5.000 | 3.536 |

- The second component, `g2 = c²/2 - T1·T2` with `c = 5`, fails where `T1·T2 > 12.5`. That happens in two parts, one where both variables are positive and one where both are negative. Each part has its own design point, (3.54, 3.54) and (-3.54, -3.54), both at a distance of 5 from the origin. FORM finds one design point per component, here the first, so the mixture has no center near the second.
- The estimate, `6.529e-7`, matches the probability of failure without the part where both variables are negative: 0.9 standard errors of the difference from Brinkpy's estimate of the probability of failing with `T2 ≥ 0`, `6.822e-7`, and 6.3% below Au and Beck's published `6.97e-7` for that region. It is 29% and 28% below Brinkpy's estimates over the whole failure region, `9.186e-7` with MCMC and `9.077e-7` with KDE, 6.9 and 5.7 standard errors of the difference: it leaves out the part the mixture misses. These estimates come from the [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md#second-problem-aubeck2-parts-at-the-same-distance) example, whose AuBeck2 Figure 5 shows the three parts of this failure region.
- The small `cv` doesn't reveal the missing part. It measures the precision of the estimate over the parts the proposal reaches. Few samples ever land in a part the proposal leaves out, so the estimate is too low with a small `cv`.

!!! tip "When to use `mpp_normal` for a system"
    `mpp_normal` is efficient when each component has one design point, which FORM finds: it needs no samples to build the proposal and few to reach the target `cv`. When a component may fail in more than one part of the variable space, as `g2` here, use `mcmc`, whose chains start from points spread over the failure region, and check the **MCMC: Samples by Chain** figures for every part (see [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md)).

**Source:** Au, S. K. and Beck, J. L., "A new adaptive importance sampling scheme for reliability calculations," *Structural Safety*, vol. 21, no. 2, 1999, pp. 135–158. [→](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf)
