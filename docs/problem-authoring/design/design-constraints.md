---
title: "Design Constraints Example: ShortColumn.py"
description: "Design optimization of a short column for the smallest cross section, as Kuschel and Rackwitz (1997) define it, then with a constraint on its aspect ratio."
---

# Design Constraints Example: `ShortColumn.py`

This page shows a design optimization and then adds a constraint on the design variables. The example finds the rectangular cross section of a short column with the smallest area for a target reliability index, first as Kuschel and Rackwitz (1997) define the problem and then with a limit on the aspect ratio of the section.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `br_mult` and `lsf_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below. The `bnds_mult` and `constr_mult` multipliers are shown, because they tell which limit is active.

## The Modeling Problem

A short column with a rectangular cross section of width `b` and height `h` carries an axial load `P` and a bending moment `M`. The material is elastic perfectly plastic with yield stress `Y`. The column fails when the combined axial load and bending reach the plastic capacity of the section:

g = 1 − 4M / (b h² Y) − P² / (b² h² Y²)

The variables are:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `Y` | Yield stress | MPa | Lognormal | 5 | 0.5 | 0.10 |
| `M` | Bending moment | MN·m | Normal | 2,000 | 400 | 0.20 |
| `P` | Axial load | MN | Normal | 500 | 100 | 0.20 |

The bending moment and the axial load are correlated, with a correlation coefficient of 0.5. The design variables are `b` and `h`, in m, and the objective is the area of the section, `b × h`. The design must reach a reliability index of 2.5, a probability of failure of 6.2 × 10⁻³.

This problem is a common benchmark for reliability-based design optimization. Kuschel and Rackwitz (1997) define it with bounds on `b` and `h` only, 5 ≤ `b` ≤ 15 and 15 ≤ `h` ≤ 25, and at their optimum `h` is at its upper bound. Royset et al. (2001) solve a version of the column with two bending moments that also limits the aspect ratio of the section, 1/2 ≤ b/h ≤ 2. The second part of this page adds that limit to the problem of Kuschel and Rackwitz.

## Run Context

Problem module:

- [`problems/ShortColumn.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/ShortColumn.py)

Recorded result sets, each in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`:

- Design as defined by Kuschel and Rackwitz (1997): `Short_Column-6c436` (.xlsx, .json, .py) and `profile-6c436.yaml`
- Design with the aspect ratio constraint: `Short_Column-e4855` (.xlsx, .json, .py) and `profile-e4855.yaml`

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy design
```

## Profile Customization

This example uses the `default` profile, where `design_xtol` and `design_gtol` are 0.001. See [Design Optimization Settings](../../profiles/profile-reference.md#design-optimization-settings).

## Problem File Used

**Source:** Kuschel, N., and Rackwitz, R. (1997). Two basic problems in reliability-based structural optimization. *Mathematical Methods of Operations Research*, 46(3), 309–333. [→](https://doi.org/10.1007/BF01194859)

The stochastic variables are the yield stress `Y` (lognormal, mean 5, standard deviation 0.5), the bending moment `M` (normal, mean 2000, standard deviation 400), and the axial load `P` (normal, mean 500, standard deviation 100). `M` and `P` have a correlation of 0.5. The limit state function computes `g` from them and from the design variables `b` and `h`, which are deterministic variables:

```python
def short_column_func(X, D):
    Y, M, P = X
    b, h = D

    # Fails when the combined bending and axial stress reaches the yield stress (elastic-perfectly plastic material)
    g = 1.0 - 4.0 * M / (b * h**2 * Y) - P**2 / (b**2 * h**2 * Y**2)
    ...
```

### Design Keys

`b` and `h` are the deterministic variables and the design variables. The bounds `lb` and `ub` and the target reliability index are those of Kuschel and Rackwitz (1997):

```python
"DesignProblem": {
    "DesignObjectiveFunction": DOF,
    "DOFisVectorized": True,
    "DOFisSmooth": True,
    "DOFreturnsGradient": True,
    "DOFreturnsHessian": True,
    "DesignVariables": ["b", "h"],
    "InitialGuess": [10.0, 20.0],
    "lb": [5.0, 15.0],
    "ub": [15.0, 25.0],
    "TargetBeta": 2.5,
},
```

The area is smooth, and `DOF` returns its gradient and Hessian, so `DOFisSmooth` is `True` and the design search uses the trust-region interior point method (`tr_interior_point`).

## Design Results

The tables below are transcribed from the `Results` worksheet in `Short_Column-6c436.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#design).

### Header Information

| Field | Value |
|---|---|
| Problem | `Short Column` |
| Request ID | `2f844b6740e340c8a6a2d80c2816c436` |
| Run time | `00 min 00.31 sec` |

### Design Data (Default Case)

| obj_value | target_beta | actual_beta | target_pf | actual_pf | use_sorm | dof_count | beta_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 216.7 | 2.5 | 2.500 | 6.210e−3 | 6.209e−3 | False | 6 | 21 | 9 | 2 | tr_interior_point |

### Design Variables Result

| var_name | opt_value | lb | ub | bnds_mult |
|---|---:|---:|---:|---:|
| b | 8.669 | 5 | 15 | −6.635e−8 |
| h | 25.00 | 15 | 25 | 2.504 |

### Design Point Stochastic Variables Result

| var_name | x |
|---|---:|
| Y | 4.278 |
| M | 2,583 |
| P | 690.3 |

### FORM Results (At Optimum)

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2.500 | 6.209e−3 | 7 | 7 | 454 | 0 | 0 | equality_constrained_sqp |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'short_column_func' output shape validation required 2 function calls.
2. Validation: Design problem validation required 2 calls to the design objective function.
3. Validation: Validation of the design objective function analytic gradient and Hessian required 37 function calls.
4. Design case 'default': The upper bound of design variable 'h' is active. Relaxing it would reduce the design objective function by about 2.50 per unit change in the bound. If values beyond this bound are physically possible, widen it.

!!! note "Comparison with the paper"
    Kuschel and Rackwitz (1997) report the optimum `b = 8.668`, `h = 25.0`, with an area of 216.7. Brinkpy finds `b = 8.669` and `h = 25.00`, with the same area.

## Adding a Design Constraint

The optimum above is a narrow, deep section, with `b/h = 0.35`. To keep the aspect ratio between 1/2 and 2, as Royset et al. (2001) do, add a `DesignConstraints` key to `DesignProblem` with the function `b_over_h`, which returns `b / h`. This is the only change to the problem file:

```python
"TargetBeta": 2.5,
"DesignConstraints": [
    {"fun": b_over_h, "lb": [0.5], "ub": [2.0], "jac": b_over_h_jacobian, "hess": b_over_h_hessian}
],
```

**Source of the constraint:** Royset, J. O., Der Kiureghian, A., and Polak, E. (2001). Reliability-based optimal structural design by the decoupling approach. *Reliability Engineering & System Safety*, 73, 213–221. [→](https://doi.org/10.1016/S0951-8320(01)00048-5) Their problem is the column with two bending moments, as given in Section 5.2 of Dubourg, Sudret, and Bourinet (2011): Dubourg, V., Sudret, B., and Bourinet, J.-M. (2011). Reliability-based design optimization using kriging surrogates and subset simulation. *Structural and Multidisciplinary Optimization*, 44(5), 673–690. [→](https://doi.org/10.1007/s00158-011-0653-8)

The constraint functions, already in the problem file, take the design variables `d` and the remaining deterministic variables `D`, as the design objective function does. `b_over_h_jacobian` returns a 1 × 2 matrix, one row per output. `b_over_h_hessian` also receives `v`, which holds one Lagrange multiplier per output, and returns the 2 × 2 Hessian of `v[0] (b / h)`:

```python
def b_over_h(d, D):
    b, h = d
    return b / h


def b_over_h_jacobian(d, D):
    b, h = d
    return np.array([[1.0 / h, -b / h**2]])


def b_over_h_hessian(d, v, D):
    b, h = d
    return v * np.array([[0.0, -1.0 / h**2], [-1.0 / h**2, 2.0 * b / h**3]])
```

See [Design Constraints](design-keys.md#design-constraints) for the keys.

### Results With the Constraint

The tables below are transcribed from the `Results` worksheet in `Short_Column-e4855.xlsx` (Request ID `6f40127c3e3d4e8c8a2f26b6586e4855`). The run took `00 min 01.93 sec`.

| obj_value | target_beta | actual_beta | target_pf | actual_pf | use_sorm | dof_count | beta_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 227.6 | 2.5 | 2.500 | 6.210e−3 | 6.215e−3 | False | 58 | 174 | 60 | 2 | tr_interior_point |

| var_name | opt_value | lb | ub | bnds_mult |
|---|---:|---:|---:|---:|
| b | 10.67 | 5 | 15 | 5.447e−10 |
| h | 21.33 | 15 | 25 | 1.151e−9 |

See [Design Constraints Result](../results-tables.md#objective-optimization-design-constraints-result) for the columns:

| constr_name | constr_row | lb | ub | value | constr_count | constr_mult |
|---|---:|---:|---:|---:|---:|---:|
| b_over_h | 1 | 0.5 | 2 | 0.5000 | 58 | −65.39 |

| var_name | x |
|---|---:|
| Y | 4.276 |
| M | 2,608 |
| P | 686.6 |

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2.500 | 6.215e−3 | 7 | 7 | 3,434 | 0 | 0 | equality_constrained_sqp |

The notes repeat notes 1 and 2 of the first run, and continue:

3. Validation: Validation of the design objective function analytic gradient and Hessian required 37 function calls.
4. Validation: Validation of design constraint function 'b_over_h' analytic gradient and Hessian required 104 function calls.
5. Design case 'default': The lower limit of design constraint 'b_over_h' is active. Relaxing it would reduce the design objective function by about 65.4 per unit change in the limit. If values beyond this limit are acceptable, widen it.

The derivative checks use a random point, so their number of calls can change from run to run.

## Interpretation Snapshot

- The first design reproduces the published optimum. Its active limit is the upper bound of `h`: a deeper section resists the bending moment with less area, so the search pushes `h` to its bound. Its `bnds_mult` of 2.50 means that raising the bound by 1 would reduce the area by about 2.50 (note 4 of the first design).
- With the aspect ratio constraint, the active limit moves from the bound to the constraint. The section is now as narrow as allowed, `b/h = 0.5`, and `h = 21.33` is below its bound, whose multiplier is now zero. The area rises by 5%, from 216.7 to 227.6. Its `constr_mult` of −65.4 means that lowering the limit of 0.5 by 0.01 would reduce the area by about 0.65 (note 5 of the design with the constraint).
- Both designs reach the target reliability index of 2.5 within the 0.001 tolerance. The design points are almost the same, because the failure mode is the same: the yield stress about 1.4 standard deviations below its mean, and the moment and the load about 1.5 and 1.9 standard deviations above theirs.
- The constrained search took 60 iterations and 3,434 limit state function calls in FORM, against 9 and 454 without the constraint, because the optimizer moves along the constraint to the optimum.
