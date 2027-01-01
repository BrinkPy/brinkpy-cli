---
title: "Random Design Parameters Example: Ji1.py"
description: "How to model a design parameter that is also a random variable, such as a dimension whose mean is chosen by the designer while its scatter stays random."
---

# Random Design Parameters Example: `Ji1.py`

This page shows how to model a design problem where the design parameter is also a random variable. The usual case is a variable whose mean is chosen by the designer while its scatter stays random, for example a dimension or a material property with a fixed coefficient of variation.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `br_mult`, `lsf_mult`, and `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

This example is a mathematical benchmark, not a physical model. Ji et al. (2023) use it to test design methods in which a design variable is the mean of a random variable:

```python
g = np.exp(-t * (x1 + 2 * x2 + 3 * x3)) - x4 + 1.5
```

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `x1` to `x4` | Random variables | none | Standard normal | 0 | 1 | |
| `t` | Random design parameter | none | Lognormal | `Lambda` | 0.8 `Lambda` | 0.80 |

The variables are uncorrelated. `t` scales the effect of `x1` to `x3`, so a larger `t` makes the limit state function more nonlinear and the failure more likely. The design finds the mean `Lambda` of `t` for a reliability index of 2. In a physical problem, `t` could be a dimension whose mean a designer chooses but whose value varies, for example from manufacturing.

## The Technique

In Brinkpy, design variables are deterministic. They are taken from `DeterministicVariables` and are not part of the stochastic variables vector (see the RBDO modeling assumption in [Design Keys Reference](design-keys.md#additional-keys-for-objective-optimization)). A random variable whose mean is a design variable therefore can't be defined directly.

Split the random design parameter `t` into a deterministic design variable and a normalized random variable:

1. Add a design variable, `Lambda`, to `DeterministicVariables` and list it in `DesignVariables`. `Lambda` plays the role of the mean of `t`.
2. Define a normalized variable `t0` in `StochasticVariables`, with a mean of 1 and a standard deviation equal to the coefficient of variation of `t`.
3. In the limit state function, compute `t = Lambda * t0` and use `t` as before. If the function returns its gradient and Hessian, they are with respect to `t0`, so each derivative with respect to `t0` includes the factor `Lambda`.

The physical random variable is `t = Lambda × t0`, with mean `Lambda` and standard deviation `Lambda` times the coefficient of variation.

### Scale or Shift

The steps above use the scale form. Which form to use depends on what stays fixed as the mean `Lambda` changes, the coefficient of variation of `t` or its standard deviation:

| Fixed as `Lambda` changes | Form | `t0` in `StochasticVariables` | Distributions | Example |
|---|---|---|---|---|
| Coefficient of variation V | `t = Lambda × t0` | Mean 1, `std` V | All the distributions Brinkpy supports | `Ji1.py`, V = 0.8 |
| Standard deviation σ | `t = Lambda + t0` | Mean 0, `std` σ | Normal, Gumbel (max and min), uniform, triangular, beta | `Ji2.py`, σ = 5 |

The `std` key describes `t0`, not `t`. In the scale form, `t0` has a mean of 1, so its standard deviation equals the coefficient of variation of `t`. The standard deviation of `t` itself is `Lambda` × V, which changes with `Lambda`. A problem gives `std` or `cv` for all its stochastic variables, and variables with a mean of 0, such as Ji1's `x1` to `x4`, have no coefficient of variation, so `std` is the key to use.

The shift form doesn't work for distributions with a fixed lower bound, such as lognormal, exponential, gamma, Weibull, Fréchet, Pareto, Rayleigh, and generalized Pareto, because shifting moves that bound.

In both forms, the bounds `lb` and `ub`, a [threshold](../index.md#threshold), and the mode of a triangular distribution are given for `t0`, so they move with `Lambda`. A range that must stay fixed whatever the design can't be modeled this way.

### Why It Is Exact

The substitution is not an approximation. If `t0` is lognormal with mean 1 and coefficient of variation V, then multiplying it by a positive `Lambda` shifts `ln t` by `ln Lambda` and leaves the shape parameter unchanged. So `Lambda × t0` is lognormal with mean `Lambda` and the same coefficient of variation V, exactly the distribution of the original `t`. In the shift form, adding `Lambda` to a normal or Gumbel variable moves its location and leaves its scale unchanged, so the shift is exact too.

The transformation to standard normal space gives the same result as well. A point in standard normal space maps to the same physical value of `t` whether `t` is defined directly, as lognormal with mean `Lambda`, or as `Lambda × t0`. The limit state surface in standard normal space, the reliability index, the design point and the sensitivities are therefore the same as if `t` could be defined directly, for every value of `Lambda`.

### Limitations and Exceptions

- **`Lambda` must stay positive in the scale form.** A negative `Lambda` flips the distribution of `t`, which has no physical meaning. Set a positive lower bound in `lb`. In this example, the reliability index is the same for `Lambda` and `-Lambda`, so without a positive bound the optimizer could converge to the mirror solution.
- **Results report `t0`, not `t`.** The stochastic variable tables and the design point show the normalized variable. To obtain physical values of `t`, multiply them by the optimized `Lambda` in the scale form, or add `Lambda` in the shift form. The same applies to plots of `t` from `analyze` or `simulate` runs.
- **Correlations carry over.** If `t` is correlated with other variables, give `t0` the same correlations. Neither multiplying by a positive constant nor adding a constant changes correlation coefficients.

## Run Context

Problem module:

- [`problems/Ji1.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/Ji1.py)

Recorded result set: `Ji_1-f5f4b` (.xlsx, .json, .py) and `profile-f5f4b.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy design
```

## Profile Customization

This example uses the `default` profile, where `design_xtol` and `design_gtol` are 0.001. Smaller values bring the reliability index closer to the target at the cost of more iterations. See [Design Optimization Settings](../../profiles/profile-reference.md#design-optimization-settings).

## Problem File Used

**Source:** Ji, J., Wang, Z., Zhang, Z., and Liao, W. (2023). Robust reliability-based design approach by inverse FORM with adaptive conjugate search algorithm. *International Journal for Numerical and Analytical Methods in Geomechanics*, 47(8), 1481–1495. Example 1. [→](https://doi.org/10.1002/nag.3524)

The random variables `x1` to `x4` are uncorrelated standard normal. `t` is lognormal with a coefficient of variation of 0.8, and its mean is the design parameter. The target reliability index is 2.0 and the starting value of the mean is 0.15. The limit state function is:

```python
g = np.exp(-t * (x1 + 2 * x2 + 3 * x3)) - x4 + 1.5
```

### Keys That Implement the Technique

`Lambda` is the design variable, and the normalized variable `t0` has a mean of 1 and a standard deviation of 0.8, the coefficient of variation of `t`:

```python
"DeterministicVariables": {
    "name": ["Lambda"],
    "value": [0.15],
},
"StochasticVariables": {
    "name": ["x1", "x2", "x3", "x4", "t0"],  # t0 is the normalized t: t = Lambda * t0 (see LSF)
    "type": ["normal", "normal", "normal", "normal", "lognormal"],
    "mean": [0, 0, 0, 0, 1],
    # t0 has a mean of 1, so its std of 0.8 is the paper's coefficient of variation of 0.8, which t keeps
    "std": [1, 1, 1, 1, 0.8],
},
```

The design problem starts at the paper's value of 0.15 and keeps `Lambda` positive:

```python
"DesignVariables": ["Lambda"],
"InitialGuess": [0.15],
"lb": [0.01],
"ub": [10.0],
"TargetBeta": 2.0,
```

The limit state function computes `t` from `t0` and `Lambda`, then uses it as in the paper:

```python
x1, x2, x3, x4, t0 = X
Lambda = D
t = Lambda * t0  # The random design parameter: lognormal with mean Lambda and a coefficient of variation of 0.8

g = np.exp(-t * (x1 + 2 * x2 + 3 * x3)) - x4 + 1.5
```

The gradient and Hessian in `Ji1.py` are with respect to `t0`, so the derivatives with respect to `t0` include the factor `Lambda`.

The objective function is `DOF(d, D) = Lambda`. `DesignProblem.cases` is not defined, so Brinkpy creates a `default` case from `StochasticVariables`.

## Extracted Results Worksheet Tables

The tables below are transcribed from the `Results` worksheet in `Ji_1-f5f4b.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#design).

### Header Information

| Field | Value |
|---|---|
| Problem | `Ji 1` |
| Request ID | `7e3fdd85d5354d4289a77681694f5f4b` |
| Run time | `00 min 00.17 sec` |

### Design Data (Default Case)

| obj_value | target_beta | actual_beta | target_pf | actual_pf | use_sorm | dof_count | beta_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 0.3998 | 2 | 2.000 | 0.02275 | 0.02273 | False | 3 | 8 | 7 | 2 | tr_interior_point |

### Design Variables Result

| var_name | opt_value | lb | ub |
|---|---:|---:|---:|
| Lambda | 0.3998 | 0.01 | 10 |

### Design Point Stochastic Variables Result

| var_name | x |
|---|---:|
| x1 | 0.2129 |
| x2 | 0.4257 |
| x3 | 0.6386 |
| x4 | 1.780 |
| t0 | 1.069 |

The physical design point value of `t` is 0.3998 × 1.069 ≈ 0.4272.

Partial factors are not calculated because `Ji1.py` does not define `fractiles`.

### FORM Results (At Optimum)

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2.000 | 0.02273 | 5 | 5 | 59 | 60 | 60 | equality_constrained_sqp |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Design problem validation required 2 calls to the design objective function.
3. Validation: Validation of limit state function 'LSF' analytic gradient and Hessian required 37 function calls.
4. Validation: Validation of the design objective function analytic gradient and Hessian required 31 function calls.

!!! note "Comparison with the paper"
    The paper reports a mean of 0.400389 for `t`, which gives a reliability index just below 2.0. Brinkpy's 0.3998 gives a reliability index just above 2.0. Both are within the paper's convergence tolerance of 10⁻³. The design points agree too. In standard normal space, Brinkpy's is (0.2129, 0.4257, 0.6386, 1.780, 0.4462) for `x1` to `x4` and `t0`, and the paper's FSL method gives (0.2131, 0.4261, 0.6392, 1.7792, 0.4460). The first four values equal the real values in the table above, because `x1` to `x4` are standard normal. The last one is the standard normal value of `t0`, and also of `t`, because `t = Lambda × t0` only rescales `t0`. In real space, `t` is 0.4272. The paper's conjugate FORM method differs from both only in the last value, 0.4253.

## Interpretation Snapshot

- Starting from 0.15, the optimizer converged in `7` iterations and found `Lambda = 0.3998`, which is the mean of `t`.
- The reliability index is 2.0004, within the 0.001 tolerance of the target of 2.0.
- FORM is conservative here. An `analyze -m` run of the same file with `Lambda` set to 0.399750 (`Ji_1-76af6.xlsx`) gives FORM's `pf = 0.02273`, but Monte Carlo gives `pf = 0.01423` (β = 2.191) with `cv = 0.042` from 40,000 samples. FORM overestimates the probability of failure by 60%, so the design is safer than its target.
