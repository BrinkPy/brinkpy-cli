---
title: "Analyze Example: HeterogeneousSoilHead (Strongly Curved Limit State)"
description: "A worked example from groundwater flow with 12 variables and a strongly curved limit state, where Monte Carlo gives the reference probability for FORM and SORM."
---

# Analyze Example: HeterogeneousSoilHead (Strongly Curved Limit State)

FORM replaces the limit state surface with a plane at the design point, and SORM with a paraboloid. Both are accurate when the surface is close to that shape over the region that holds most of the probability, and both can miss by a large margin when it isn't. This page documents two `analyze` runs with SORM and Monte Carlo enabled (`-s -m`) on a groundwater flow problem with 12 variables, where FORM underestimates the probability by 38% to 52% and SORM overestimates it by 28% to 50%. A Monte Carlo simulation with 200,000 samples gives the reference value.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

Water flows steadily through a soil column of length `L` = 100 cm made of 10 sections of 10 cm each. Each section has its own hydraulic conductivity, `K1` to `K10`, numbered from the upstream end, and the fluid potentials (heads) at the two ends, `phi0` and `phiL`, are random too. The same flow passes through every section, so by Darcy's law the head drops across each section in proportion to its length divided by its conductivity. The head at a distance `x` from the upstream end is

```python
phi = phi0 + (phiL - phi0) * A / T
```

where `T` is the sum of the section length divided by the conductivity over all 10 sections, and `A` is the same sum up to `x`. The same formula gives the temperature inside a wall made of layers or the voltage along resistors in series. The event of interest is that the head at `x` = 45 cm exceeds a target head `phi_target`:

```python
g = phi_target - phi
```

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `K1` to `K10` | Hydraulic conductivity of each section | cm/s | Lognormal | 19.32 | 32.06 | 1.659 |
| `phi0` | Head at the upstream end | cm | Normal | 0 | 5 | |
| `phiL` | Head at the downstream end | cm | Normal | 100 | 10 | 0.1 |

The 10 conductivities are independent, with the same distribution: the natural logarithm of each has a mean of 2.3 and a standard deviation of 1.15, so their median is 9.974 cm/s. Sitar et al. take these values from an earlier Monte Carlo study, in which the base 10 logarithm of the conductivity has a mean of 1 and a standard deviation of 0.5. Conductivities of soils vary over orders of magnitude, which the lognormal distribution and the coefficient of variation of 1.659 reflect. The head depends only on the ratios of the conductivities, so their unit doesn't affect the results.

With all conductivities equal and the end heads at their means, the head at 45 cm would be 45 cm, midway between the target heads of 10 cm and 90 cm used below. The head is a ratio of sums of the reciprocals of 10 widely scattered conductivities, so `g` is far from linear in the standard normal variables that FORM and SORM work in. Two targets show both tails of the distribution of the head: the head exceeds 10 cm with a probability close to 1, so the informative probability there is its complement, that the head stays below 10 cm, while it exceeds 90 cm with a probability below 1%. For a problem where FORM is exact, see [CutSlopeDrawdown](probability-of-exceedance.md), Example 1 of the same paper. For one where SORM agrees with Monte Carlo, see [PileAxialCapacity](sorm-monte-carlo.md).

## Run Context

Problem module:

- [`problems/HeterogeneousSoilHead.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/HeterogeneousSoilHead.py)

Recorded result sets, each in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`:

- Target of 10 cm: `Heterogeneous_Soil_Head-97fd0` (.xlsx, .json, .py, .pickle, .pdf) and `profile-97fd0.yaml`
- Target of 90 cm: `Heterogeneous_Soil_Head-2251f` (.xlsx, .json, .py, .pickle, .pdf) and `profile-2251f.yaml`
- SORM with the `Taylor2` approximation, discussed in the [Interpretation Snapshot](#interpretation-snapshot): `Heterogeneous_Soil_Head-bc3de` for 10 cm and `Heterogeneous_Soil_Head-963d7` for 90 cm (.xlsx, .json, .py, .pickle, .pdf), with `profile-bc3de.yaml` and `profile-963d7.yaml`

Profiles used: `mc-200k` for the two main runs and `taylor2` for the two `Taylor2` runs, custom profiles shown under [Profile Customization](#profile-customization) below.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command, for each run:

```bash
brinkpy analyze mc-200k -s -m
```

Option meaning in this command:

- `mc-200k` is the name of the custom profile.
- `-s` enables SORM (second-order reliability analysis).
- `-m` enables Monte Carlo simulation.

The packaged file sets `phi_target` to 10 cm. For the runs with a target of 90 cm, change its value in `DeterministicVariables` to 90. The two `Taylor2` runs use `brinkpy analyze taylor2 -s`, without Monte Carlo.

## Profile Customization

The `mc-200k` profile is the `default` profile with a fixed Monte Carlo sample size and seed:

```yaml
reliability_options:
  mc_n: 200000
  mc_seed: 1
```

With the default profile, Monte Carlo stops when the coefficient of variation of its estimate of `pf` falls below `mc_max_cv` = 0.05. For the target of 10 cm, `pf` is close to 1, so that happens after the first cycle of 1,000 samples, while the small probability `1 - pf` is still poorly known: its coefficient of variation is `pf / (1 - pf)` times larger, about 67 times, and only about 15 of the 1,000 samples have the head below 10 cm. A fixed sample of 200,000 gives `1 - pf` a coefficient of variation of 0.018 at 10 cm and `pf` one of 0.024 at 90 cm, small enough to measure the errors of FORM and SORM. See [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

The `taylor2` profile is the `default` profile with the second-order Taylor expansion of the limit state function in place of the paraboloid:

```yaml
reliability_options:
  sor_approximation: Taylor2
```

To create a profile, see [Profiles](../../profiles/index.md). SORM behavior can be adjusted with `reliability_options.sor_method`, `sor_approximation`, and `sor_fit_method` (see [SORM Settings](../../profiles/profile-reference.md#sorm-settings)).

## Problem File Used

**Source:** Sitar, N., Cawlfield, J. D., and Der Kiureghian, A. (1987). First-order reliability approach to stochastic analysis of subsurface flow and contaminant transport. *Water Resources Research*, 23(5), 794–804. Example 3 and Table 3, pp. 800–801. [→](https://doi.org/10.1029/WR023i005p00794)

`HeterogeneousSoilHead.py` defines `L`, `x`, and `phi_target` as deterministic variables, the conductivities by the mean and standard deviation of their logarithm (`param1` = 2.3 and `param2` = 1.15), and the two heads by their mean and standard deviation. Its limit state function is vectorized, so Monte Carlo evaluates all samples in one call. It reads the 10 conductivities as one slice, `K = X[:M]` with `M = 10`, and the two heads as `X[M]` and `X[M + 1]`. It reshapes the section lengths so that they broadcast against `K` both for a single point, where `K` has shape `(10,)`, and for a batch, where it has shape `(10, n_samples)`, and sums over the sections with `np.sum(..., axis=0)`, which gives one value per point in both cases. It returns the head `phi` as the load, `phi_target` as the resistance, their difference `g`, and the analytic gradient of `g`. It returns no Hessian, so SORM computes the curvatures by finite differences. Sitar et al. write the head with their Equations 25 and 26, which give the same values as the formula above.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheets in `Heterogeneous_Soil_Head-97fd0.xlsx` and `Heterogeneous_Soil_Head-2251f.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Target of 10 cm

#### Header Information

| Field | Value |
|---|---|
| Problem | `Heterogeneous Soil Head` |
| Request ID | `91cd5fc984ea49ebad9d6efe17297fd0` |
| Run time | `00 min 03.07 sec` |

#### Deterministic Variables

| var_name | value |
|---|---:|
| L | 100 |
| x | 45 |
| phi_target | 10 |

#### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| -2.451 | 0.9929 | 9 | 9 | 8 | 9 | 0 | 9 | 1 | equality_constrained_sqp | -0.4795 |

#### SORM Results

| beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| -2.076 | 0.9810 | -9.236 | -134.0 | inf | -2.834 | -0.08210 | Hyperboloid | SOSPA_H | Paraboloid | FiniteDiff | 37 |

#### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| -2.176 | 0.9852 | 2.738e-04 | 0.05 | 200,000 | 0 | 1 | False | False |

#### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| K1 | LogNormal | 19.32 | 32.06 | 23.69 | 0.7521 | -0.3068 | -0.3068 |
| K2 | LogNormal | 19.32 | 32.06 | 23.69 | 0.7521 | -0.3068 | -0.3068 |
| K3 | LogNormal | 19.32 | 32.06 | 23.69 | 0.7521 | -0.3068 | -0.3068 |
| K4 | LogNormal | 19.32 | 32.06 | 23.69 | 0.7521 | -0.3068 | -0.3068 |
| K5 | LogNormal | 19.32 | 32.06 | 16.60 | 0.4429 | -0.1807 | -0.1807 |
| K6 | LogNormal | 19.32 | 32.06 | 4.510 | -0.6902 | 0.2816 | 0.2816 |
| K7 | LogNormal | 19.32 | 32.06 | 4.510 | -0.6902 | 0.2816 | 0.2816 |
| K8 | LogNormal | 19.32 | 32.06 | 4.510 | -0.6902 | 0.2816 | 0.2816 |
| K9 | LogNormal | 19.32 | 32.06 | 4.510 | -0.6902 | 0.2816 | 0.2816 |
| K10 | LogNormal | 19.32 | 32.06 | 4.510 | -0.6902 | 0.2816 | 0.2816 |
| phi0 | Normal | 0 | 5 | -5.103 | -1.021 | 0.4163 | 0.4163 |
| phiL | Normal | 100 | 10 | 96.43 | -0.3567 | 0.1455 | 0.1455 |

#### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of limit state function 'LSF' analytic gradient required 4 function calls.
3. Validation: SORM used sor_fit_method = 'FiniteDiff' because the limit state function does not return both its gradient and Hessian.
4. Monte Carlo: Completed 1 cycle with `2.00e+05` samples.

!!! note "Comparison with the paper"
    For a target of 10 cm, Sitar et al. give β = -2.451 and pf ≈ 0.993, with the design point and the sensitivities of all 12 variables. Brinkpy's FORM β and pf above agree with them. The design point agrees within 0.01 for all variables except `K5`, 16.63 in the paper against 16.60, and the sensitivities agree to the 3 printed digits except those of `K5`, 0.180 against 0.181, and `phiL`, 0.146 against 0.145. Brinkpy's `importance` column is the same vector as the paper's sensitivities. The paper prints their magnitudes, while Brinkpy gives each its sign.

### Target of 90 cm

#### Header Information

| Field | Value |
|---|---|
| Problem | `Heterogeneous Soil Head` |
| Request ID | `4999b08e4cf94004b79f978442e2251f` |
| Run time | `00 min 02.07 sec` |

#### Deterministic Variables

| var_name | value |
|---|---:|
| L | 100 |
| x | 45 |
| phi_target | 90 |

#### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 2.561 | 5.224e-03 | 11 | 11 | 10 | 11 | 0 | 11 | 1 | equality_constrained_sqp | 0.3301 |

#### SORM Results

| beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| 2.239 | 0.01257 | -259.0 | 40.55 | inf | -2.641 | 0.2713 | Hyperboloid | SOSPA_H | Paraboloid | FiniteDiff | 37 |

#### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2.392 | 8.375e-03 | 0.02433 | 0.05 | 200,000 | 0 | 1 | False | False |

#### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| K1 | LogNormal | 19.32 | 32.06 | 3.783 | -0.8430 | -0.3292 | -0.3292 |
| K2 | LogNormal | 19.32 | 32.06 | 3.783 | -0.8430 | -0.3292 | -0.3292 |
| K3 | LogNormal | 19.32 | 32.06 | 3.783 | -0.8430 | -0.3292 | -0.3292 |
| K4 | LogNormal | 19.32 | 32.06 | 3.783 | -0.8430 | -0.3292 | -0.3292 |
| K5 | LogNormal | 19.32 | 32.06 | 14.37 | 0.3172 | 0.1239 | 0.1239 |
| K6 | LogNormal | 19.32 | 32.06 | 20.14 | 0.6110 | 0.2386 | 0.2386 |
| K7 | LogNormal | 19.32 | 32.06 | 20.14 | 0.6110 | 0.2386 | 0.2386 |
| K8 | LogNormal | 19.32 | 32.06 | 20.14 | 0.6110 | 0.2386 | 0.2386 |
| K9 | LogNormal | 19.32 | 32.06 | 20.14 | 0.6110 | 0.2386 | 0.2386 |
| K10 | LogNormal | 19.32 | 32.06 | 20.14 | 0.6110 | 0.2386 | 0.2386 |
| phi0 | Normal | 0 | 5 | 0.8495 | 0.1699 | 0.06635 | 0.06635 |
| phiL | Normal | 100 | 10 | 113.1 | 1.311 | 0.5119 | 0.5119 |

The notes reported by Brinkpy are the same as for the target of 10 cm.

!!! note "Comparison with the paper"
    For a target of 90 cm, Sitar et al. give β = 2.561 and pf ≈ 0.005. Brinkpy's FORM β and pf above agree with them, and so do the sensitivities, to every printed digit. The design point agrees within 0.03: the largest differences are `K5`, 14.34 in the paper against 14.37, `K6` to `K10`, 20.15 against 20.14, and `phiL`, 113.10 against 113.11. Sitar et al. compare the distribution of the head from FORM with the earlier Monte Carlo study only in a figure, so the paper gives no Monte Carlo probabilities to compare with the table below.

## Comparison of the Three Methods

The small probability is `1 - pf` at 10 cm, the probability that the head stays below 10 cm, and `pf` at 90 cm. The standard error of the Monte Carlo estimate is `cv` times `pf`.

| Target | Small probability | Monte Carlo | Standard error | FORM | SORM (`SOSPA_H`) |
|---|---|---:|---:|---:|---:|
| 10 cm | `1 - pf` | 0.01478 | 2.698e-04 | 0.007114 (-52%) | 0.01897 (+28%) |
| 90 cm | `pf` | 8.375e-03 | 2.038e-04 | 5.224e-03 (-38%) | 0.01257 (+50%) |

The percentages are the differences from Monte Carlo. They are 15 to 28 standard errors, so they are errors of FORM and SORM, not sampling noise.

## Interpretation Snapshot

- FORM underestimates both small probabilities and SORM overestimates both. Neither is accurate enough here to replace the Monte Carlo simulation, which costs 200,000 evaluations of the limit state function, against fewer than 60 calls for FORM and SORM together (`lsf_count` and `glsf_count` of FORM plus `lsf_count` of SORM).
- SORM finds a surface curved in both directions (`lsf_class` = Hyperboloid), with principal curvatures from -0.3786 to 0.2744 at 90 cm. The lowest value of 1 + β k is 0.03051 at 90 cm and 0.2062 at 10 cm (for a negative β, with the curvatures' signs reversed), so the paraboloid opens almost as fast as a sphere of radius β around the origin. The paraboloid matches the surface only near the design point, and with curvatures this strong it holds much more probability than the surface does farther away.
- The error comes from the paraboloid, not from the formula that computes its probability. With `sor_method: IFFT`, which computes the probability of the fitted paraboloid numerically, SORM gives 0.01896 at 10 cm and 0.01258 at 90 cm, the same as `SOSPA_H` to 3 digits. The curvatures depend on how they are obtained, so other values of `sor_fit_method` give other results. With `Kiureghian`, which fits the paraboloid to points of the surface farther from the design point, `IFFT` gives 0.01476 at 10 cm, 0.1% below Monte Carlo, but 6.553e-03 at 90 cm, 22% below it.
- The second-order Taylor expansion (`sor_approximation: Taylor2`) does better than the paraboloid, but not well enough. The paraboloid keeps only the curvatures of the surface in the 11 directions tangent to it at the design point, and treats `g` as linear along the direction from the origin to the design point. `Taylor2` keeps the full second-order expansion of `g` in all 12 directions, so it also captures how the head bends along that direction. The two `Taylor2` runs give `1 - pf = 0.01567` at 10 cm, 6.0% above Monte Carlo (3.3 standard errors), and `pf = 0.01112` at 90 cm, 33% above it (13.5 standard errors), with the same 37 calls to the limit state function as the paraboloid. At 90 cm the surface changes shape beyond what any second-order expansion at the design point can represent. No SORM setting is accurate at both targets.
- At the design point for 10 cm, the most likely way for the head at 45 cm to stay below 10 cm, the upstream sections `K1` to `K4` are 2.4 times more conductive than the median and the downstream sections `K6` to `K10` 2.2 times less, and `phi0` is 5.1 cm below its mean. Most of the head is then lost downstream of 45 cm, so the head there stays close to the upstream head. For 90 cm it is the opposite: the upstream sections are 2.6 times less conductive than the median, the downstream ones 2.0 times more, and `phiL` is 13 cm above its mean.
- The conductivities together account for 81% of the squared importance at 10 cm and 73% at 90 cm. The boundary head on the side of the target accounts for most of the rest: `phi0` for 17% at 10 cm and `phiL` for 26% at 90 cm. `K5` matters less than the other conductivities because its section, from 40 to 50 cm, lies partly upstream and partly downstream of 45 cm.
- The variables are independent, so `alpha` and `importance` are equal.

## Generated Figures

The PDF result file of each run has the SORM SOSPA plot as Figure 1, the importance factors as Figure 2, the Monte Carlo histograms of the 12 variables as Figures 3 to 14, and the histogram of the limit state function values as Figure 15. Only the figures below are shown here.

### Figure 2: Importance Factors, Target of 90 cm

![HeterogeneousSoilHead importance factors for a target of 90 cm](../images/heterogeneous-soil-head-2251f-02.png)

The pie chart shows the squared importance factors. `phiL` has the largest single share, 26.2%, and each of `K1` to `K4` has 10.8%.

### Figure 16: Load and Resistance Histogram, Target of 10 cm

![HeterogeneousSoilHead load and resistance histogram for a target of 10 cm](../images/heterogeneous-soil-head-97fd0-16.png)

The load is the head at 45 cm from the 200,000 Monte Carlo samples, and the resistance is the target, the vertical line at 10 cm. Most values of the head lie between 0 and 100 cm, and the samples to the left of the line, 1.478% of them, are those where it stays below the target.

### Figure 16: Load and Resistance Histogram, Target of 90 cm

![HeterogeneousSoilHead load and resistance histogram for a target of 90 cm](../images/heterogeneous-soil-head-2251f-16.png)

The same distribution of the head, with the target at 90 cm. The samples to the right of the line, 0.8375% of them, are those where the head exceeds the target.
