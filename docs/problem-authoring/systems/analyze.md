---
title: "Systems Analyze Example: RigidPlasticFrame (FORM, SORM, and Monte Carlo)"
description: "A worked series system example with three failure modes: component and system reliability from FORM and SORM, component correlations, and a Monte Carlo check."
---

# Systems Analyze Example: RigidPlasticFrame (FORM, SORM, and Monte Carlo)

This page documents an `analyze` run of a series system with SORM and Monte Carlo enabled (`-s -m`). The system has three failure modes, each defined by its own limit state function. For the keys of a system problem, see [Systems: Overview and Keys](index.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The worksheet has one section per component. The tables below put the components side by side, one row or column per component.

## The Modeling Problem

A single-bay portal frame, 10 m wide and 5 m high and fixed at both column bases, carries a horizontal load `T6` at the top of the left column and a vertical load `T7` at midspan of the beam. The frame is rigid-plastic: it stays rigid until plastic hinges form at enough of its five critical sections to turn it into a mechanism, which then collapses. `T1` to `T5` are the plastic moment capacities of these sections: `T1` and `T5` at the column bases, `T2` and `T4` at the corners, and `T3` at midspan. The frame can collapse in three ways, and each mechanism has its own limit state function, the work done by the plastic moments minus the work done by the loads:

```text
mode1 = T1 + 2 T3 + 2 T4 + T5 - 5 T6 - 5 T7   (combined mechanism)
mode2 = T1 + 2 T2 + T4 + T5 - 5 T6            (sway mechanism)
mode3 = T2 + 2 T3 + T4 - 5 T7                 (beam mechanism)
```

The factor 5 is the height of the frame and half its span, the distances that turn a rotation of the mechanism into the displacement of each load. The source gives only these dimensions, so any consistent units of force work: the table uses kN. The variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `T1` to `T5` | Plastic moment capacities of the five critical sections | kN·m | Lognormal | 60 | 6 | 0.10 |
| `T6` | Horizontal load | kN | Gumbel (largest values) | 20 | 6 | 0.30 |
| `T7` | Vertical load | kN | Gumbel (largest values) | 25 | 7.5 | 0.30 |

The frame fails when any mechanism forms, so it is a series system of the three modes. The modes share variables, so their failures are correlated, and the probability of failure of the frame is less than the sum of theirs. The example shows how Brinkpy combines the FORM and SORM results of the components into the reliability of the system, and Monte Carlo checks the combination.

## Run Context

Problem module:

- `problems/RigidPlasticFrame.py`

Recorded result set: `Rigid_Plastic_Frame-52628` (.xlsx, .json, .py, .pickle, .pdf) and `profile-52628.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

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
    g = T1 + 2 * T2 + T4 + T5 - 5 * T6
    ...

def mode3(X, D):
    ...
    g = T2 + 2 * T3 + T4 - 5 * T7
    ...
```

Each mode uses only some of the variables: `mode1` doesn't use `T2`, `mode2` doesn't use `T3` and `T7`, and `mode3` doesn't use `T1`, `T5`, and `T6`. The `SystemProblem` key of the file is shown in [A Separate Function for Each Component](index.md#a-separate-function-for-each-component).

!!! note "Comparison with the paper"
    Au and Beck (1999) take this frame from Schuëller, Bucher, Bourgund, and Ouypornprasert (1989), and give its exact probability of failure as 2.0 × 10⁻². Brinkpy's SORM gives 0.0203, and Monte Carlo 0.0190 with `cv = 0.044`, both in agreement with it. FORM alone gives 0.0176, 12% low, mainly because the limit state surface of `mode1` curves toward the origin (see the [Interpretation Snapshot](#interpretation-snapshot)).

    **Source of the frame:** Schuëller, G. I., Bucher, C. G., Bourgund, U., and Ouypornprasert, W., "On efficient computational schemes to calculate structural failure probabilities," *Probabilistic Engineering Mechanics*, vol. 4, no. 1, 1989, pp. 10–18. [→](https://doi.org/10.1016/0266-8920(89)90003-9)

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Rigid_Plastic_Frame-52628.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md).

### Header Information

| Field | Value |
|---|---|
| Problem | `Rigid Plastic Frame` |
| Request ID | `7bd608fecc7d466da4add88439f52628` |
| Run time | `00 min 02.11 sec` |

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 2.0476 | 0.02030 | True | series | 429 |

| component_cor | mode1 | mode2 | mode3 |
|---|---:|---:|---:|
| mode1 | 1 | 0.5156 | 0.8516 |
| mode2 | 0.5156 | 1 | 0.01452 |
| mode3 | 0.8516 | 0.01452 | 1 |

### FORM Results of Each Component

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| mode1 | 2.3235 | 0.01008 | 7 | 6 | 7 | 7 | 7 | 7 | 1 | equality_constrained_sqp | 0.05643 |
| mode2 | 3.6293 | 1.421e-4 | 10 | 7 | 10 | 10 | 10 | 10 | 1 | equality_constrained_sqp | 0.07997 |
| mode3 | 2.2376 | 0.01262 | 7 | 6 | 7 | 7 | 7 | 7 | 1 | equality_constrained_sqp | 0.05856 |

### SORM Results of Each Component

| component | beta | pf | minR | Ravg | maxR | minabsR | Ks | lsf_class | sor_method | sor_approximation | sor_fit_method | lsf_count |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---:|
| mode1 | 2.1958 | 0.01405 | -734.3 | -31.85 | 2.079e15 | -4.601 | -0.1884 | Hyperboloid | SOSPA_H | Paraboloid | AnalyticAll | 0 |
| mode2 | 3.6415 | 1.356e-4 | -1.827e15 | 243.9 | 2.834e30 | 97.39 | 0.02460 | Convex ellipsoid | SOSPA_H | Paraboloid | AnalyticAll | 0 |
| mode3 | 2.2468 | 0.01233 | -2977 | 322.7 | 1.411e19 | 88.58 | 0.01859 | Hyperboloid | SOSPA_H | Paraboloid | AnalyticAll | 0 |

The very large radii come from curvatures that are 0 to rounding, in the directions of the variables a component doesn't use (see [SORM Results](../results-tables.md#sorm-results)).

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2.0757 | 0.01896 | 0.04377 | 0.05 | 27000 | 0 | 3 | True | False |

### Stochastic Variable Inputs and FORM Failure Point Outputs

The worksheet gives this table for each component. The `alpha` columns of the three components are side by side here.

| var_name | var_type | mean | std | alpha (mode1) | alpha (mode2) | alpha (mode3) |
|---|---|---:|---:|---:|---:|---:|
| T1 | LogNormal | 60 | 6 | -0.07113 | -0.06411 | 0 |
| T2 | LogNormal | 60 | 6 | 0 | -0.1254 | -0.07661 |
| T3 | LogNormal | 60 | 6 | -0.1400 | 0 | -0.1507 |
| T4 | LogNormal | 60 | 6 | -0.1400 | -0.06411 | -0.07661 |
| T5 | LogNormal | 60 | 6 | -0.07113 | -0.06411 | 0 |
| T6 | GumbelMax | 20 | 6 | 0.5046 | 0.9859 | 0 |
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
13. Monte Carlo: Completed 3 cycles with `9.00e+03` samples per cycle.
14. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- The system reliability index from SORM, `beta = 2.048` (`pf = 0.0203`), agrees with Monte Carlo, `beta = 2.076` (`pf = 0.0190` with `cv = 0.044`, a standard error of about 0.0008). The two probabilities differ by 1.6 standard errors, within the sampling error of the default Monte Carlo precision.
- The weakest component alone, `mode1` with `pf = 0.0141` from SORM, would underestimate the probability of failure of the system by about 30%. The sum of the three components' probabilities, 0.0265, would overestimate it by about 30%. The system lies between the two because `mode1` and `mode3` are strongly correlated (`0.852`): both depend mostly on the vertical load `T7`, so a large load at midspan tends to form both mechanisms. `mode2`, the sway mechanism, depends mostly on the horizontal load `T6` and adds little, because its probability of failure is about 100 times smaller.
- A variable that a component doesn't use has `alpha = 0` in that component, for example `T2` in `mode1`. SORM then perturbs the zero components of `alpha` slightly, which notes 8, 10, and 12 report. The correlations between components come from these `alpha` vectors, so components that share no variable are uncorrelated.
- For `mode1`, SORM gives a larger probability of failure than FORM (`0.0141` against `0.0101`), because its limit state surface curves toward the origin in one direction (radius `-4.6`). For `mode2` and `mode3`, SORM and FORM agree closely.
- `lsf_calls = 429` is the cost of the run. Most of it, 399 calls, went to checking the analytic gradients and Hessians that each component returns (notes 4 to 6, see [Derivative Checking](../../profiles/profile-reference.md#derivative-checking)). FORM needed 7 to 10 calls per component, and SORM none, because it used the returned Hessians.

## Generated Figures

The PDF result file of this run is `Rigid_Plastic_Frame-52628.pdf`. It also has the SORM saddlepoint plot of each component as Figures 1 to 3 and the Monte Carlo histogram of each variable as Figures 7 to 13, not shown here.

### Figure 4: Importance Factors of `mode1`

![RigidPlasticFrame importance factors of mode1](../images/au3-52628-01-importance-mode1.png)

### Figure 5: Importance Factors of `mode2`

![RigidPlasticFrame importance factors of mode2](../images/au3-52628-02-importance-mode2.png)

### Figure 6: Importance Factors of `mode3`

![RigidPlasticFrame importance factors of mode3](../images/au3-52628-03-importance-mode3.png)

Each component has its own importance factors, from its own most probable point. The loads dominate: `T7` and `T6` in `mode1`, `T6` in `mode2`, and `T7` in `mode3`.

### Figure 14: Histogram of the System Limit State Function Values

![RigidPlasticFrame system limit state function histogram](../images/au3-52628-04-lsf-histogram.png)

For a series system, the value at each Monte Carlo sample is the smallest of the three components' values. The blue bars (`g < 0`) are the failed samples, whatever mode failed.
