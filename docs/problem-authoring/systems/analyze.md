---
title: "Systems Analyze Example: RigidPlasticFrame (FORM, SORM, and Monte Carlo)"
description: "A worked series system example with three failure modes: component and system reliability from FORM and SORM, component correlations, and a Monte Carlo check."
---

# Systems Analyze Example: RigidPlasticFrame (FORM, SORM, and Monte Carlo)

This page documents an `analyze` run of a series system with SORM and Monte Carlo enabled (`-s -m`). The system has three failure modes, each defined by its own limit state function. For the keys of a system problem, see [Systems: Overview and Keys](index.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.
    - The worksheet has one section per component. The tables below put the components side by side, one row or column per component.

## The Modeling Problem

A single-bay portal frame, 10 m wide and 5 m high and fixed at both column bases, carries a horizontal load `T6` at the top of the left column and a vertical load `T7` at midspan of the beam. The frame is rigid-plastic: it stays rigid until plastic hinges form at enough of its five critical sections to turn it into a mechanism, which then collapses. `T1` to `T5` are the plastic moment capacities of these sections: `T1` and `T5` at the column bases, `T2` and `T4` at the corners, and `T3` at midspan. The frame can collapse in three ways, and each mechanism has its own limit state function, the work done by the plastic moments minus the work done by the loads:

```text
mode1 = T1 + 2 T3 + 2 T4 + T5 - 5 T6 - 5 T7   (combined mechanism)
mode2 = T1 + T2 + T4 + T5 - 5 T6              (sway mechanism)
mode3 = T2 + 2 T3 + T4 - 5 T7                 (beam mechanism)
```

The coefficients of the plastic moments, 1 or 2, are the rotations of the hinges as multiples of the rotation of the mechanism. The factor 5 is the height of the frame and half its span, the distances that turn a rotation of the mechanism into the displacement of each load. The source gives only these dimensions, so any consistent units of force work: the table uses kN. The variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `T1` to `T5` | Plastic moment capacities of the five critical sections | kN·m | Lognormal | 60 | 6 | 0.10 |
| `T6` | Horizontal load | kN | Gumbel (largest values) | 20 | 6 | 0.30 |
| `T7` | Vertical load | kN | Gumbel (largest values) | 25 | 7.5 | 0.30 |

The frame fails when any mechanism forms, so it is a series system of the three modes. The modes share variables, so their failures are correlated, and the probability of failure of the frame is less than the sum of theirs. The example shows how Brinkpy combines the FORM and SORM results of the components into the reliability of the system, and Monte Carlo checks the combination.

## Run Context

Problem module:

- `problems/RigidPlasticFrame.py`

Recorded result set: `Rigid_Plastic_Frame-ebfda` (.xlsx, .json, .py, .pickle, .pdf) and `profile-ebfda.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `default`
- `run_type: analyze`
- `include_sorm: true`
- `include_mc: true`
- `mc_with_is: false`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy analyze -s -m
```

Option meaning in this command:

- `-s` enables SORM (second-order reliability analysis) for each component.
- `-m` enables Monte Carlo simulation of the system.

## Profile Customization

This example uses the `default` profile. SORM and Monte Carlo behavior can be adjusted in a custom profile, as for a problem with one limit state function. See [SORM Settings](../../profiles/profile-reference.md#sorm-settings) and [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings).

## Problem File Used

**Source:** Au, S. K. and Beck, J. L., "A new adaptive importance sampling scheme for reliability calculations," *Structural Safety*, 1999, vol. 21, no. 2, p. 135–158, Example 3. [→](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf)

`RigidPlasticFrame.py` defines:

- Stochastic variables: `T1` to `T7`, as in the table above
- No deterministic variables
- A series system of three components, each with its own function that returns its gradient and Hessian:

```python
def mode1(X, D):
    T1, T2, T3, T4, T5, T6, T7 = X
    g = T1 + 2 * T3 + 2 * T4 + T5 - 5 * T6 - 5 * T7
    ...

def mode2(X, D):
    ...
    g = T1 + T2 + T4 + T5 - 5 * T6
    ...

def mode3(X, D):
    ...
    g = T2 + 2 * T3 + T4 - 5 * T7
    ...
```

Each mode uses only some of the variables: `mode1` doesn't use `T2`, `mode2` doesn't use `T3` and `T7`, and `mode3` doesn't use `T1`, `T5`, and `T6`. The `SystemProblem` key of the file is shown in [A Separate Function for Each Component](index.md#a-separate-function-for-each-component).

!!! note "Comparison with the paper"
    Au and Beck (1999) take this frame from Schuëller, Bucher, Bourgund, and Ouypornprasert (1989), who show the three mechanisms only in a figure and give the exact probability of failure as 2.0 × 10⁻². Brinkpy's Monte Carlo gives 0.0213 with `cv = 0.048`, 1.2 standard errors from it, and SORM gives 0.0214, 7% higher.

    Au and Beck's equation (30) prints the sway mechanism as `T1 + 2 T2 + T4 + T5 - 5 T6`. In a sway mechanism, all four hinges rotate by the same angle, so the coefficient of `T2` is 1, as in `mode2` above. Dai et al. (2015) write the sway mechanism of the same frame, with other statistics, with a coefficient of 1 as well (their Example 2). With the printed coefficient of 2, the sway mechanism is about 12 times less likely to form, with a probability of failure of 1.4 × 10⁻⁴ instead of 1.6 × 10⁻³.

    **Source of the frame:** Schuëller, G. I., Bucher, C. G., Bourgund, U., and Ouypornprasert, W., "On efficient computational schemes to calculate structural failure probabilities," *Probabilistic Engineering Mechanics*, vol. 4, no. 1, 1989, pp. 10–18. [→](https://doi.org/10.1016/0266-8920(89)90003-9)

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Rigid_Plastic_Frame-ebfda.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Header Information

| Field | Value |
|---|---|
| Problem | `Rigid Plastic Frame` |
| Request ID | `b3e238195fcb4b98843d532e62febfda` |
| Run time | `00 min 02.20 sec` |

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 2.026 | 0.02138 | True | series | 428 |

| component_cor | mode1 | mode2 | mode3 |
|---|---:|---:|---:|
| mode1 | 1 | 0.5203 | 0.8516 |
| mode2 | 0.5203 | 1 | 0.01180 |
| mode3 | 0.8516 | 0.01180 | 1 |

### FORM Results of Each Component

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| mode1 | 2.323 | 0.01008 | 7 | 6 | 7 | 7 | 7 | 7 | 1 | equality_constrained_sqp | 0.05643 |
| mode2 | 2.935 | 0.001666 | 9 | 7 | 9 | 9 | 9 | 9 | 1 | equality_constrained_sqp | 0.07765 |
| mode3 | 2.238 | 0.01262 | 7 | 6 | 7 | 7 | 7 | 7 | 1 | equality_constrained_sqp | 0.05856 |

### SORM Results of Each Component

| component | beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| mode1 | 2.196 | 0.01405 | -734.3 | -31.85 | inf | -4.601 | -0.1884 | Hyperboloid | SOSPA_H | Paraboloid | AnalyticAll | 0 |
| mode2 | 2.947 | 0.001604 | 130.2 | 252.0 | inf | 130.2 | 0.02381 | Convex ellipsoid | SOSPA_H | Paraboloid | AnalyticAll | 0 |
| mode3 | 2.247 | 0.01233 | -2,977 | 322.7 | inf | 88.58 | 0.01859 | Hyperboloid | SOSPA_H | Paraboloid | AnalyticAll | 0 |

`maxR` is infinite because each component is flat in the directions of the variables it doesn't use (see [SORM Results](../results-tables.md#sorm-results)).

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2.029 | 0.02125 | 0.04799 | 0.05 | 20,000 | 0 | 1 | True | False |

### Stochastic Variable Inputs and FORM Design Point Outputs

The worksheet gives this table for each component. The `alpha` columns of the three components are side by side here.

| var_name | var_type | mean | std | alpha (mode1) | alpha (mode2) | alpha (mode3) |
|---|---|---:|---:|---:|---:|---:|
| T1 | LogNormal | 60 | 6 | -0.07113 | -0.07702 | 0 |
| T2 | LogNormal | 60 | 6 | 0 | -0.07702 | -0.07661 |
| T3 | LogNormal | 60 | 6 | -0.1400 | 0 | -0.1507 |
| T4 | LogNormal | 60 | 6 | -0.1400 | -0.07702 | -0.07661 |
| T5 | LogNormal | 60 | 6 | -0.07113 | -0.07702 | 0 |
| T6 | GumbelMax | 20 | 6 | 0.5046 | 0.9881 | 0 |
| T7 | GumbelMax | 25 | 7.5 | 0.8343 | 0 | 0.9826 |

### Notes Reported by Brinkpy

1. Validation (component 'mode1'): Limit state function 'mode1' output shape validation required 2 function calls.
2. Validation (component 'mode2'): Limit state function 'mode2' output shape validation required 2 function calls.
3. Validation (component 'mode3'): Limit state function 'mode3' output shape validation required 2 function calls.
4. Validation (component 'mode1'): Validation of limit state function 'mode1' analytic gradient and Hessian required 133 function calls.
5. Validation (component 'mode2'): Validation of limit state function 'mode2' analytic gradient and Hessian required 133 function calls.
6. Validation (component 'mode3'): Validation of limit state function 'mode3' analytic gradient and Hessian required 133 function calls.
7. Validation (component 'mode1'): SORM used sor_fit_method = 'AnalyticAll' because the limit state function returns both its gradient and Hessian.
8. SORM (component 'mode1'): Some alpha components are zero (variables with no influence at the design point), so a tiny perturbation (about 1e-8) was added to alpha to compute the rotation matrix. Its effect on the results is negligible.
9. Validation (component 'mode2'): SORM used sor_fit_method = 'AnalyticAll' because the limit state function returns both its gradient and Hessian.
10. SORM (component 'mode2'): Some alpha components are zero (variables with no influence at the design point), so a tiny perturbation (about 1e-8) was added to alpha to compute the rotation matrix. Its effect on the results is negligible.
11. Validation (component 'mode3'): SORM used sor_fit_method = 'AnalyticAll' because the limit state function returns both its gradient and Hessian.
12. SORM (component 'mode3'): Some alpha components are zero (variables with no influence at the design point), so a tiny perturbation (about 1e-8) was added to alpha to compute the rotation matrix. Its effect on the results is negligible.
13. Monte Carlo: Completed 1 cycle with `2.00e+04` samples.
14. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- The system reliability index from SORM, `beta = 2.026` (`pf = 0.0214`), agrees with Monte Carlo, `beta = 2.029` (`pf = 0.0213` with `cv = 0.048`, a standard error of about 0.0010). The two probabilities differ by 0.1 standard errors.
- The weakest component alone, `mode1` with `pf = 0.0141` from SORM, would underestimate the probability of failure of the system by about 34%. The sum of the three components' probabilities, 0.0280, would overestimate it by about 31%. The system lies between the two because `mode1` and `mode3` are strongly correlated (`0.852`): both depend mostly on the vertical load `T7`, so a large load at midspan tends to form both mechanisms. `mode2`, the sway mechanism, depends mostly on the horizontal load `T6`. Its probability of failure, 0.0016, is about 13 times smaller than the system's, and it shares `T6` with `mode1` (correlation `0.520`), so it adds little.
- A variable that a component doesn't use has `alpha = 0` in that component, for example `T2` in `mode1`. SORM then perturbs the zero components of `alpha` slightly, which notes 8, 10, and 12 report. The correlations between components come from these `alpha` vectors, so components that share no variable are uncorrelated.
- For `mode1`, SORM gives a larger probability of failure than FORM (`0.0141` against `0.0101`), because its limit state surface curves toward the origin in one direction (radius `-4.6`). For `mode2` and `mode3`, SORM and FORM agree closely.
- `lsf_calls = 428` is the cost of the run. Most of it, 399 calls, went to checking the analytic gradients and Hessians that each component returns (notes 4 to 6, see [Derivative Checking](../../profiles/profile-reference.md#derivative-checking)). FORM needed 7 to 9 calls per component, and SORM none, because it used the returned Hessians.

## Generated Figures

The PDF result file of this run is `Rigid_Plastic_Frame-ebfda.pdf`. It also has the SORM saddlepoint plot of each component as Figures 1 to 3 and the Monte Carlo histogram of each variable as Figures 7 to 13, not shown here.

### Figure 4: Importance Factors of `mode1`

![RigidPlasticFrame importance factors of mode1](../images/rigid-plastic-frame-ebfda-04-importance-mode1.png)

### Figure 5: Importance Factors of `mode2`

![RigidPlasticFrame importance factors of mode2](../images/rigid-plastic-frame-ebfda-05-importance-mode2.png)

### Figure 6: Importance Factors of `mode3`

![RigidPlasticFrame importance factors of mode3](../images/rigid-plastic-frame-ebfda-06-importance-mode3.png)

Each component has its own importance factors, from its own design point. The loads dominate: `T7` and `T6` in `mode1`, `T6` in `mode2`, and `T7` in `mode3`.

### Figure 14: Histogram of the System Limit State Function Values

![RigidPlasticFrame system limit state function histogram](../images/rigid-plastic-frame-ebfda-14-lsf-histogram.png)

For a series system, the value at each Monte Carlo sample is the smallest of the three components' values. The blue bars (`g < 0`) are the failed samples, whatever mode failed.
