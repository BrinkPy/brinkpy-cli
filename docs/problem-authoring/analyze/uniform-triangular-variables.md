---
title: "Analyze Example: AssemblyHallEvacuation (Uniform and Triangular Variables)"
description: "A worked example of fire evacuation safety with uniform, triangular, lognormal, and normal variables, comparing FORM, SORM, and Monte Carlo failure probabilities."
---

# Analyze Example: AssemblyHallEvacuation (Uniform and Triangular Variables)

This page documents an `analyze` run with both SORM and Monte Carlo enabled (`-s -m`) on a problem from fire safety engineering, whose variables have uniform, triangular, lognormal, and normal distributions.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

A fire starts in an assembly hall, such as a theater, a restaurant, or a shopping center. The people inside are safe if they leave before the smoke comes down to 1.6 m above the floor. The time available is the smoke filling time `Ms × S`, and the time needed is the sum of the detection time `MD × Dt`, the time people take to respond `R`, and the time they take to walk out through the doors `ME × E`. Evacuation fails when the time needed exceeds the time available:

```python
S = 1.67 * alpha**-0.26 * H**0.44 * A**0.54
Dt = 5.36 * alpha**-0.478 * H**0.7
E = N * A / (F * W)

g = Ms * S - MD * Dt - R - ME * E
```

The fire grows as `Q = alpha × t²`, with a fire growth rate `alpha`. `S` and `Dt` are response surfaces, equations fitted to the results of a fire model and of a detector model over the range of the variables. `E` is the time for `N × A` people to pass through doors of total width `W` = 4.8 m at a flow of `F` = 1.0 person per second per meter of width. The model factors `Ms`, `MD`, and `ME` correct each time for the error of its model.

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `alpha` | Fire growth rate | kW/s² | Uniform, from 1e−3 to 0.1 | 0.0505 | 0.02858 | 0.5659 |
| `R` | Response time | s | Lognormal | 130 | 120 | 0.9231 |
| `N` | Number of people per square meter | persons/m² | Triangular, from 0.1 to 1.0, mode 0.8 | 0.6333 | 0.1929 | 0.3046 |
| `A` | Floor area | m² | Uniform, from 200 to 1,200 | 700 | 288.7 | 0.4124 |
| `H` | Room height | m | Uniform, from 3 to 12 | 7.5 | 2.598 | 0.3464 |
| `Ms` | Model factor of the smoke filling time | | Normal | 1.35 | 0.11 | 0.08148 |
| `MD` | Model factor of the detection time | | Normal | 1 | 0.2 | 0.2 |
| `ME` | Model factor of the movement time | | Normal | 1 | 0.3 | 0.3 |

The variables describe a whole class of buildings, not one hall, so the room size and the fire are uncertain over wide ranges. The authors chose the uniform and triangular distributions by judgment, with bounds that keep every value physically possible. The response time comes from a survey of fire officers, and its coefficient of variation near 1 shows how widely people's behavior varies. `Ms` has a mean of 1.35 because the fire model underestimates the smoke filling time measured in full-scale tests.

The authors analyze eight scenarios, each a branch of an event tree in which the fire alarm, the sprinklers, and the emergency doors work or fail. This example is scenario 6: the alarm works, there is no sprinkler, and all doors are available. Its probability of failure is conditional on a fire having started in that scenario.

The limit state function is smooth, but the transformation of uniform, triangular, and lognormal variables to standard normal variables is not linear, so the limit state surface is curved in standard normal space. SORM accounts for the curvature, and Monte Carlo, which needs few samples for a probability of failure near 0.2, checks both. [SORM + Monte Carlo](sorm-monte-carlo.md) shows the same methods with bounded beta variables.

## Run Context

Problem module:

- [`problems/AssemblyHallEvacuation.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/AssemblyHallEvacuation.py)

Recorded result set: `Assembly_Hall_Evacuation-733a2` (.xlsx, .json, .py, .pickle, .pdf) and `profile-733a2.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `default`.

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

**Source:** Magnusson, S. E., Frantzich, H., and Harada, K. (1996). Fire safety design based on calculations: Uncertainty analysis and safety verification. *Fire Safety Journal*, 27(4), 305–334. Sections 6 and 7, pp. 320–321. [→](https://doi.org/10.1016/S0379-7112(96)00050-1)

The paper summarizes a project report, which gives the flow `F` and the standard deviation of `Ms`: Magnusson, S. E., Frantzich, H., and Harada, K. (1995). *Fire Safety Design Based on Calculations: Uncertainty Analysis and Safety Verification* (Report LUTVDG/TVBB--3078--SE). Department of Fire Safety Engineering, Lund University. Appendix C, Figure C5, p. 120. [→](https://www.lunduniversity.lu.se/publication/84d00213-3d56-486a-8211-ef5ea6725c85)

`AssemblyHallEvacuation.py` defines `F` and `W` as deterministic variables. It defines the uniform variables by their bounds (`lb` and `ub`), the triangular variable by its mode (`param1`) and bounds, and the lognormal and normal variables by their mean and standard deviation, with `-np.inf` and `np.inf` for the bounds those variables do not have. Its limit state function returns the time available `Ms × S` as the resistance, the time needed `MD × Dt + R + ME × E` as the load, their difference `g`, and the analytic gradient of `g`.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Assembly_Hall_Evacuation-733a2.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Header Information

| Field | Value |
|---|---|
| Problem | `Assembly Hall Evacuation` |
| Request ID | `8926bc2deb4c419fa9f69d70d89733a2` |
| Run time | `00 min 00.41 sec` |

### Deterministic Variables

| var_name | value |
|---|---:|
| F | 1 |
| W | 4.8 |

### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 0.8701 | 0.1921 | 11 | 11 | 10 | 10 | 0 | 15 | 2 | tr_interior_point | 0.01076 |

### SORM Results

| beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| 0.7533 | 0.2256 | −438.6 | −37.16 | 86.81 | −3.250 | −0.1884 | Hyperboloid | SOSPA_H | Paraboloid | FiniteDiff | 48 |

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 0.7790 | 0.2180 | 0.04235 | 0.05 | 2,000 | 0 | 1 | True | False |

### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| alpha | Uniform | 0.0505 | 0.02858 | 0.05734 | 0.1740 | 0.2000 | 0.2000 |
| R | LogNormal | 130 | 120 | 165.2 | 0.6975 | 0.8017 | 0.8017 |
| N | Triangular | 0.6333 | 0.1929 | 0.6916 | 0.1397 | 0.1606 | 0.1606 |
| A | Uniform | 700 | 288.7 | 569.9 | −0.3320 | −0.3816 | −0.3816 |
| H | Uniform | 7.5 | 2.598 | 6.600 | −0.2534 | −0.2913 | −0.2913 |
| Ms | Normal | 1.35 | 0.11 | 1.334 | −0.1467 | −0.1686 | −0.1686 |
| MD | Normal | 1 | 0.2 | 1.017 | 0.08475 | 0.09740 | 0.09740 |
| ME | Normal | 1 | 0.3 | 1.040 | 0.1325 | 0.1523 | 0.1523 |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of limit state function 'LSF' analytic gradient required 5 function calls.
3. Validation: SORM used sor_fit_method = 'FiniteDiff' because the limit state function does not return both its gradient and Hessian.
4. Monte Carlo: Completed 1 cycle with `2.00e+03` samples.

!!! note "Comparison with the paper and the report"
    The paper gives β = 0.870 and pf = 0.19 for scenario 6. The report's spreadsheet gives pf = 19.212% and the design point below. Brinkpy's FORM results above agree with both:

    | Source | alpha | R | N | A | H | Ms | MD | ME |
    |---|---:|---:|---:|---:|---:|---:|---:|---:|
    | Report | 0.05734 | 165.2 | 0.6916 | 569.9 | 6.600 | 1.334 | 1.017 | 1.040 |
    | Brinkpy | 0.05734 | 165.2 | 0.6916 | 569.9 | 6.600 | 1.334 | 1.017 | 1.040 |

    The paper calls its method first-order second-moment, but the report's spreadsheet (Appendix C) replaces each variable that is not normal with a normal one that has the same density and distribution function at the design point. This is the Rackwitz–Fiessler form of FORM, so the two methods give the same result.

    The paper's list of distributions differs from the inputs of the spreadsheet in two places. It gives a standard deviation of 0.1 for `Ms`, where the report derives 0.11 (Appendix D) and uses it. It also lists a lognormal detection time with mean 10 s and standard deviation 5 s, which the report uses for the scenarios without a working alarm. In scenario 6 the alarm works, and the detection time is the equation for `Dt` above. The paper does not give `F`, which the spreadsheet sets to 1.0.

    The paper's simulation of scenario 6, with 1,000 Latin hypercube samples, gives pf = 0.229. Brinkpy's SORM result above, 0.2256, is within 2% of it.

## Interpretation Snapshot

- FORM gives `beta = 0.8701` (`pf ≈ 0.1921`). SORM gives a smaller reliability index, `beta = 0.7533`, and therefore a larger probability of failure, `pf ≈ 0.2256`. A larger β always means a smaller probability of failure, since `pf = Φ(-β)`.
- Monte Carlo (`pf = 0.2180` with `cv = 0.04235`, so a standard error of about 9.2 × 10⁻³) lies 0.8 standard errors from SORM and 2.8 standard errors from FORM. The SORM estimate is more accurate than FORM for this problem. The principal curvatures of the limit state surface range from −0.31 to 0.15 (`k` in the Excel file), with both signs, so the surface is a hyperboloid rather than a plane.
- At the mean values, the time available is 409 s and the time needed 314 s. At the FORM design point, the most likely way the evacuation fails, both are 331 s. People take 165 s to respond, 27% more than the mean of 130 s, and the room is smaller than average (570 m² and 6.6 m high), so the smoke fills it sooner. The response time is half of the time needed at the design point.
- The response time dominates the importance factors (0.80, so 64% of the total when squared), followed by the floor area (−0.38) and the room height (−0.29). The authors draw the same conclusion: human behavior controls evacuation safety, and better data on response times would reduce the uncertainty most. The three model factors together account for about 6% of the squared total, so the uncertainty about the models matters much less than the variability among buildings and people.
- With `mc_n` set to `null`, Brinkpy chose the number of samples from the SORM probability of failure (see [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings)). The run used 2,000 samples in one cycle and reached `cv = 0.04235`, below the target of 0.05, so it stopped. For a more precise estimate, set a smaller `mc_max_cv` (see [Precision of the default settings](../simulate/classic-monte-carlo.md#interpretation-snapshot)).

## Generated Figures

The PDF result file of this run is `Assembly_Hall_Evacuation-733a2.pdf`. It also has a Monte Carlo histogram for each of the other seven variables, as Figure 3 and Figures 5 to 10, not shown here.

### Figure 1: SORM SOSPA Cumulant Generating Function and Derivatives

![AssemblyHallEvacuation SORM SOSPA cumulant generating function and derivatives](../images/assembly-hall-evacuation-733a2-01.png)

### Figure 2: Importance Factors

![AssemblyHallEvacuation importance factors](../images/assembly-hall-evacuation-733a2-02.png)

### Figure 4: Monte Carlo Histogram - R (LogNormal Distribution)

![AssemblyHallEvacuation Monte Carlo histogram for R](../images/assembly-hall-evacuation-733a2-04.png)

### Figure 11: Histogram of Limit State Function Values

![AssemblyHallEvacuation limit state function histogram](../images/assembly-hall-evacuation-733a2-11.png)

### Figure 12: Load and Resistance Histogram

![AssemblyHallEvacuation load and resistance histogram](../images/assembly-hall-evacuation-733a2-12.png)
