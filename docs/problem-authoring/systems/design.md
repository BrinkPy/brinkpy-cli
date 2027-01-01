---
title: "Systems Design Example: Cantilever Beam"
description: "Design optimization of a cantilever beam with two failure modes, for a target reliability of the whole beam instead of each mode, checked by Monte Carlo."
---

# Systems Design Example: Cantilever Beam

This page documents a `design` run of a series system: a cantilever beam that fails in bending stress or in deflection. The design finds the cross section with the smallest volume for which the whole beam, both modes together, reaches the target probability of failure. A Monte Carlo run then checks the optimal design. For the keys of a system problem, see [Systems: Overview and Keys](index.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The `br_mult`, `lsf_mult`, and `bnds_mult` Lagrange multipliers are in the Excel/JSON result files but are not shown in the tables below.

## The Modeling Problem

A cantilever beam of length `L` carries a horizontal load `Px` and a vertical load `Py` at its free end. It fails if the bending stress at the fixed end exceeds the yield strength `Sy`, or if the deflection at the free end exceeds the allowed deflection `Do`. The design variables are the mean width `mb` and the mean height `mh` of the cross section, and the objective is the volume `mb × mh × L`. The beam is `L` = 100 in long, and the allowed deflection is `Do` = 2.25 in. The variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `b` | Width of the cross section | in | Normal | `mb` | 0.01 | |
| `h` | Height of the cross section | in | Normal | `mh` | 0.01 | |
| `Px` | Horizontal load at the free end | lb | Normal | 500 | 50 | 0.10 |
| `Py` | Vertical load at the free end | lb | Normal | 1,000 | 100 | 0.10 |
| `E` | Modulus of elasticity | psi | Normal | 2.9e7 | 1e5 | 3.4e−3 |
| `Sy` | Yield strength | psi | Normal | 39,000 | 500 | 0.013 |

Hu and Du (2019) use this beam as an example of reliability-based design optimization, with a reliability index of 3 for each failure mode. A failure in either mode is a failure of the beam, so the beam is a series system, and this page asks instead for a reliability index of 3 for the beam as a whole: a probability of failure of 1.35 × 10⁻³. The two targets give different designs, as the [Comparison With a Target for Each Mode](#comparison-with-a-target-for-each-mode) shows.

## Run Context

Problem module:

- [`problems/CantileverBeam.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CantileverBeam.py)

Recorded result sets, each in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`:

- Design: `Cantilever_Beam-dde84` (.xlsx, .json, .py) and `profile-dde84.yaml`
- Monte Carlo at the optimal design: `Cantilever_Beam-efc15` (.xlsx, .json, .py, .pickle, .pdf) and `profile-efc15.yaml`
- Monte Carlo at Hu and Du's design: `Cantilever_Beam-93c6c` (.xlsx, .json, .py, .pickle, .pdf) and `profile-93c6c.yaml`

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent commands:

```bash
brinkpy design
brinkpy analyze -m
```

`-m` enables Monte Carlo simulation.

## Profile Customization

This example uses the `default` profile, where `design_xtol` and `design_gtol` are 0.001. See [Design Optimization Settings](../../profiles/profile-reference.md#design-optimization-settings). For a problem with one limit state function, Brinkpy uses the performance measure approach (PMA) for the reliability constraint. A system design uses the reliability index approach (RIA) instead, and note 4 says so (see [What Runs on a System](index.md#what-runs-on-a-system)).

## Problem File Used

**Source:** Hu, Z., and Du, X. (2019). Efficient reliability-based design with second order approximations. *Engineering Optimization*, 51(1), 101–119. [→](https://doi.org/10.1080/0305215X.2018.1440292)

The stochastic variables are the deviations `b` and `h` of the width and height from their means (in), the loads `Px` and `Py` (lb), the modulus of elasticity `E` (psi), and the yield strength `Sy` (psi). All are normal and uncorrelated. Hu and Du (2019) give `b` and `h` a standard deviation of 0.01 in around the design values, so the problem file models them as deviations with a mean of 0 and adds them to `mb` and `mh`. The length `L` is 100 in and the allowed deflection `Do` is 2.25 in.

One limit state function returns both components, each as a fraction of its capacity:

```python
"SystemProblem": {
    "logic": "series",
    "components": ["stress", "deflection"],
    "LimitStateFunction": cantilever_beam_func,
    "LSFisVectorized": True,
    "LSFisSmooth": True,
    "LSFreturnsGradient": False,
    "LSFreturnsHessian": False,
    "LSFreturnsLandR": False,
},
```

```python
def cantilever_beam_func(X, D):
    b, h, Px, Py, E, Sy = X
    mb, mh, L, Do = D

    b = mb + b  # b is the deviation from the design mean mb
    h = mh + h

    g1 = (Sy - (6 * L) / (b * h) * (Px / b + Py / h)) / Sy
    g2 = (Do - (4 * L**3 / E) * ((Px / (b**3 * h)) ** 2 + (Py / (b * h**3)) ** 2) ** 0.5) / Do
    g = [g1, g2]
    ...
```

### Design Keys

`mb` and `mh` are deterministic variables, listed first in `DeterministicVariables`, and the design variables. `TargetPf` and the bounds `lb` and `ub` are those of Hu and Du (2019). For a system, the target applies to the system:

```python
"DesignProblem": {
    "DesignObjectiveFunction": DOF,
    "DOFisVectorized": True,
    "DOFisSmooth": True,
    "DOFreturnsGradient": True,
    "DOFreturnsHessian": True,
    "DesignVariables": ["mb", "mh"],
    "InitialGuess": [1.5, 3.0],
    "lb": [1.0, 1.0],
    "ub": [4.0, 4.0],
    "TargetPf": 1.35e-3,
},
```

## Design Results

The tables below are transcribed from the `Results` worksheet in `Cantilever_Beam-dde84.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#design) and its [System](../results-tables.md#system) section.

### Header Information

| Field | Value |
|---|---|
| Problem | `Cantilever Beam` |
| Request ID | `94bcec67f3c44da5b1c0ce0bd45dde84` |
| Run time | `00 min 41.22 sec` |

### Design Data (Default Case)

| obj_value | target_beta | actual_beta | target_pf | actual_pf | use_sorm | dof_count | beta_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 892.8 | 3.000 | 3.000 | 1.35e−3 | 1.350e−3 | False | 124 | 375 | 101 | 1 | tr_interior_point |

For a system, `actual_beta` and `actual_pf` are those of the system.

### Design Variables Result

| var_name | opt_value | lb | ub |
|---|---:|---:|---:|
| mb | 2.318 | 1 | 4 |
| mh | 3.851 | 1 | 4 |

### Design Point Stochastic Variables Result

A system has no single design point. The table gives the design point of each component at the optimum, each at its own reliability index.

| var_name | x (stress) | x (deflection) |
|---|---:|---:|
| b | −3.104e−3 | −6.057e−3 |
| h | −2.006e−3 | −2.340e−3 |
| Px | 593.4 | 657.0 |
| Py | 1,225 | 1,142 |
| E | 2.900e7 | 2.898e7 |
| Sy | 38,680 | 39,000 |

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 3.000 | 1.350e−3 | False | series | 34,254 |

| component_cor | stress | deflection |
|---|---:|---:|
| stress | 1 | 0.8778 |
| deflection | 0.8778 | 1 |

### FORM Results of Each Component (At Optimum)

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| stress | 3.015 | 1.286e−3 | 6 | 6 | 41 | 0 | 0 | tr_interior_point |
| deflection | 3.514 | 2.204e−4 | 9 | 9 | 62 | 0 | 0 | tr_interior_point |

### Notes Reported by Brinkpy

1. Validation (components 'stress', 'deflection'): Limit state function 'cantilever_beam_func' output shape validation required 2 function calls.
2. Validation: Design problem validation required 2 calls to the design objective function.
3. Validation: Validation of the design objective function analytic gradient and Hessian required 37 function calls.
4. Design: System problems use the reliability index approach (RIA): the system reliability index must equal the target. The performance measure approach (PMA) has no system form.

## Comparison With a Target for Each Mode

Hu and Du (2019) require a reliability index of 3 for each mode. To see what that target means for the whole beam, set `mb` and `mh` in `DeterministicVariables` to their published design and run `analyze` with Monte Carlo:

```python
"DeterministicVariables": {
    "name": ["mb", "mh", "L", "Do"],
    "value": [2.2507, 3.9577, 100.0, 2.25],
},
```

The tables below are transcribed from the `Results` worksheet in `Cantilever_Beam-93c6c.xlsx` (Request ID `686d107b1a944075a2290b7e62e93c6c`). The run took `00 min 01.79 sec`.

### FORM Results of Each Component (Hu and Du's Design)

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| stress | 3.000 | 1.351e−3 | 6 | 6 | 41 | 0 | 0 | tr_interior_point |
| deflection | 2.999 | 1.352e−3 | 8 | 8 | 55 | 0 | 0 | tr_interior_point |

### System Results (Hu and Du's Design)

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 2.845 | 2.218e−3 | False | series | 85 |

| component_cor | stress | deflection |
|---|---:|---:|
| stress | 1 | 0.8544 |
| deflection | 0.8544 | 1 |

### Monte Carlo Results (Hu and Du's Design)

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 2.836 | 2.285e−3 | 0.04672 | 0.05 | 200,000 | 0 | 1 | True | False |

### Notes Reported by Brinkpy (Hu and Du's Design)

1. Validation (components 'stress', 'deflection'): Limit state function 'cantilever_beam_func' output shape validation required 2 function calls.
2. Monte Carlo: Completed 1 cycle with `2.00e+05` samples.
3. Monte Carlo: Load and resistance histograms are not available for system problems.

!!! note "Comparison with the paper"
    Hu and Du (2019) report, with FORM, a volume of 890.77 at `mb = 2.2507` and `mh = 3.9577` for a reliability index of 3 in each mode. Brinkpy's FORM analysis of that design above gives 2.9997 for stress and 2.9994 for deflection, both the target of 3 to 3 significant figures, so it confirms that the published design meets it.

Both modes are at the target, and the beam fails when either one does, so its probability of failure is 2.218 × 10⁻³ (`beta = 2.845`), 1.6 times the 1.35 × 10⁻³ that each mode reaches. Monte Carlo confirms it: 2.285 × 10⁻³ with `cv = 0.047`, a standard error of about 1.1 × 10⁻⁴, lies 0.6 standard errors from FORM.

The system design gives the whole beam the target instead. It moves the deflection mode away from failure (`beta = 3.514`) and keeps the stress mode a little above the target (`beta = 3.015`), for a volume of 892.8, 0.23% more than the design for each mode.

## Monte Carlo Results

To check the probability of failure of the optimal design, set `mb` and `mh` in `DeterministicVariables` to the optimal values, rounded to 4 decimals, and run `analyze` with Monte Carlo:

```python
"DeterministicVariables": {
    "name": ["mb", "mh", "L", "Do"],
    "value": [2.3184, 3.8510, 100.0, 2.25],
},
```

The tables below are transcribed from the `Results` worksheet in `Cantilever_Beam-efc15.xlsx` (Request ID `9ddd07f29c3f4456a1e4b0f5781efc15`). The run took `00 min 01.98 sec`.

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 3.000 | 1.351e−3 | False | series | 92 |

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 3.010 | 1.308e−3 | 0.04370 | 0.05 | 400,000 | 0 | 1 | True | False |

### Notes Reported by Brinkpy

1. Validation (components 'stress', 'deflection'): Limit state function 'cantilever_beam_func' output shape validation required 2 function calls.
2. Monte Carlo: Completed 1 cycle with `4.00e+05` samples.
3. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- The design reaches the system target: `beta = 3.000` (`pf` = 1.35 × 10⁻³) for the beam as a whole, with a volume of 892.8.
- Monte Carlo gives `pf` = 1.308 × 10⁻³ with `cv = 0.0437`, a standard error of about 6 × 10⁻⁵. The target, 1.35 × 10⁻³, is within 0.7 standard errors of it, so the simulation confirms that the whole beam reaches the target.
- The two modes are strongly correlated (`0.878`): both fail when the loads are high. At their design points, the stress mode fails with both loads about 2 standard deviations above their means and `Sy` below its mean, and the deflection mode with `Px` about 3 standard deviations above its mean, while `Sy` plays no part in it.
- Each design iteration analyzes both components, so the design needed 34,254 calls to the limit state function in 101 iterations (`lsf_calls`). The `lsf_count` of each component counts only its last analysis, at the optimum.
- A target for each mode, as in Hu and Du (2019), leaves the beam 1.6 times as likely to fail as each mode. A target for the system, as here, holds the beam itself to the target, for 0.23% more volume.
