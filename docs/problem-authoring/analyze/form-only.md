---
title: "Analyze Example: BeamPlasticMomentCorrelated (FORM Only)"
description: "A worked first-order reliability method (FORM) example: the problem file, the brinkpy analyze run, and the reliability index and failure probability it reports."
---

# Analyze Example: BeamPlasticMomentCorrelated (FORM Only)

This page documents a basic `analyze` run without SORM or Monte Carlo.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

A steel beam fails in bending when the applied bending moment exceeds its plastic moment capacity, the moment at which the whole cross section has yielded. The capacity is the yield strength of the steel times the plastic section modulus of the cross section, so the limit state function is:

```text
g = Y Z - M
```

The beam fails when `g < 0`. The variables are:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `Y` | Yield strength of the steel | ksi | Lognormal | 40 | 5 | 0.125 |
| `Z` | Plastic section modulus | in³ | Lognormal | 50 | 2.5 | 0.05 |
| `M` | Applied bending moment | kip-in | Gumbel (largest values) | 1,000 | 200 | 0.20 |

The yield strength and the section modulus are correlated, with a correlation coefficient of 0.4. The moment is independent of both. The Gumbel distribution of largest values is the usual model for the largest value of a load over a period of time, and its long upper tail makes large moments more likely than a normal distribution with the same mean and standard deviation would.

The example combines the three features that FORM is built to handle: distributions that are not normal, a correlation between two of them, and a limit state function that is not linear. FORM transforms the variables into independent standard normal variables, which turns the correlation of 0.4 between `Y` and `Z` into 0.4013 between their normal equivalents. It then searches for the point of the limit state surface nearest to the origin in standard normal space, the design point, also called the most probable point (MPP). `BeamPlasticMoment.py`, used on the plot pages, is the same beam without the correlation (Ang and Tang, Example 6.8).

## Run Context

Problem module:

- `problems/BeamPlasticMomentCorrelated.py`

Recorded result set: `Beam_Plastic_Moment_Correlated-58ff5` (.xlsx, .json, .py, .pickle, .pdf) and `profile-58ff5.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `default`
- `run_type: analyze`
- `include_sorm: false`
- `include_mc: false`
- `mc_with_is: false`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy analyze
```

## Profile Customization

This example uses the `default` profile. FORM behavior can be adjusted in a custom profile through `reliability_options.form_xtol`, `form_gtol`, `form_maxiter`, and `form_random_start`. See [FORM and Inverse FORM Settings](../../profiles/profile-reference.md#form-and-inverse-form-settings).

## Problem File Used

**Source:** Ang, A. H.-S., and Tang, W. H. (1984). *Probability Concepts in Engineering Planning and Design, Vol. II: Decision, Risk, and Reliability*. John Wiley and Sons. Example 6.10, p. 368.

`BeamPlasticMomentCorrelated.py` defines the three variables of the table above by their mean and standard deviation, with the types `lognormal`, `lognormal` and `gumbelmax`, and the correlation in `cor_list` as `["Y", "Z", 0.4]`. Its limit state function returns the resistance `R = Y * Z`, the load `L = M`, and `g = R - L`, together with the analytic gradient and Hessian of `g`.

!!! note "Comparison with the book"
    Brinkpy's results agree with the book's. The book stops after four iterations with β = 2.658, slightly below the converged value of 2.664. The alpha values of `Y` and `Z` look different because the book gives them for uncorrelated variables obtained from the eigenvectors of the correlation matrix, while Brinkpy uses the Cholesky decomposition. Expressed in the book's variables, Brinkpy's alpha values match the book's to three decimals: 0.491 and 0.137 against 0.492 and 0.138.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Beam_Plastic_Moment_Correlated-58ff5.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#form).

### Header Information

| Field | Value |
|---|---|
| Problem | `Beam Plastic Moment Correlated` |
| Request ID | `59bf3ac3d4b7459c94862f4256758ff5` |
| Run time | `00 min 00.05 sec` |

### FORM Results

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method | lsf_mult |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 2.664 | 0.003857 | 6 | 6 | 6 | 6 | 6 | 6 | 1 | equality_constrained_sqp | 0.01110 |

### Stochastic Variable Inputs and FORM Design Point Outputs

| var_name | var_type | mean | std | x | u | alpha | importance |
|---|---|---:|---:|---:|---:|---:|---:|
| Y | LogNormal | 40 | 5 | 33.78 | -1.294 | -0.4858 | -0.4307 |
| Z | LogNormal | 50 | 2.5 | 47.75 | -0.4098 | -0.1538 | -0.1728 |
| M | GumbelMax | 1,000 | 200 | 1,613 | 2.293 | 0.8605 | 0.8858 |

### Correlations

| var 1 | var 2 | cor_x | cor_z |
|---|---|---:|---:|
| Y | Z | 0.4 | 0.4013 |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of limit state function 'LSF' analytic gradient and Hessian required 31 function calls.

Brinkpy reports no note about active bounds because the problem does not define bounds for any variable. See [Bounds and Truncation](../index.md#bounds-and-truncation).

## Interpretation Snapshot

- This run isolates FORM behavior (no SORM, no Monte Carlo), which is useful for quick reliability screening.
- The reliability index is `beta = 2.664` with `pf = 3.857e-3`.
- The applied moment `M` dominates the importance factors (0.8858), because of its large coefficient of variation and the long upper tail of its Gumbel distribution. The yield strength `Y` follows (-0.4307), and the section modulus `Z`, with the smallest coefficient of variation, contributes least (-0.1728). The signs show that a larger moment, and a smaller yield strength or section modulus, move the beam toward failure.

## Generated Figures

The PDF result file of this run is `Beam_Plastic_Moment_Correlated-58ff5.pdf`.

### Figure 1: Importance Factors

![BeamPlasticMomentCorrelated FORM importance factors](../images/at610-58ff5-01.png)
