---
title: "Systems Design Example: Cantilever Beam"
description: "Design optimization of a cantilever beam with two failure modes, for a target reliability of the whole beam instead of each mode, checked by Monte Carlo."
---

# Systems Design Example: Cantilever Beam

This page documents a `design` run of a series system: a cantilever beam that fails in bending stress or in deflection. The design finds the cross section with the smallest volume for which the whole beam, both modes together, reaches the target probability of failure. A Monte Carlo run then checks the optimal design. For the keys of a system problem, see [Systems: Overview and Keys](index.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - Advanced solver diagnostics (for example `br_mult`, `lsf_mult`, and `bnds_mult` Lagrange multipliers) are included in the Excel/JSON result files and are not shown in the tables below.

## The Modeling Problem

A cantilever beam of length `L` carries a horizontal load `Px` and a vertical load `Py` at its free end. It fails if the bending stress at the fixed end exceeds the yield strength `Sy`, or if the deflection at the free end exceeds the allowed deflection `Do`. The design variables are the mean width `mb` and the mean height `mh` of the cross section, and the objective is the volume `mb mh L`. The beam is `L` = 100 in long, and the allowed deflection is `Do` = 2.25 in. The variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `b` | Width of the cross section | in | Normal | `mb` | 0.01 | |
| `h` | Height of the cross section | in | Normal | `mh` | 0.01 | |
| `Px` | Horizontal load at the free end | lb | Normal | 500 | 50 | 0.10 |
| `Py` | Vertical load at the free end | lb | Normal | 1000 | 100 | 0.10 |
| `E` | Modulus of elasticity | psi | Normal | 2.9 × 10⁷ | 1 × 10⁵ | 0.0034 |
| `Sy` | Yield strength | psi | Normal | 39,000 | 500 | 0.013 |

Hu and Du (2019) use this beam as an example of reliability-based design optimization, with a reliability index of 3 for each failure mode. A failure in either mode is a failure of the beam, so the beam is a series system, and this page asks instead for a reliability index of 3 for the beam as a whole: a probability of failure of 1.35e-3. The two targets give different designs, as the [Comparison With a Target for Each Mode](#comparison-with-a-target-for-each-mode) shows.

## Run Context

Problem module:

- `problems/CantileverBeam.py`

Recorded result sets, each in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`:

- Design: `Cantilever_Beam-dde84` (.xlsx, .json, .py) and `profile-dde84.yaml`
- Monte Carlo at the optimal design: `Cantilever_Beam-293be` (.xlsx, .json, .py, .pickle, .pdf) and `profile-293be.yaml`

Profile and run modes from the saved profiles:

- Profile used: `default`
- Design: `run_type: design`, with `use_sorm: false` (saved in the profile as `include_sorm: false`)
- Monte Carlo: `run_type: analyze`, `include_sorm: false`, `include_mc: true`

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

**Source:** Hu, Z. and Du, X., "Efficient reliability-based design with second order approximations," *Engineering Optimization*, 2019, vol. 51, no. 1, p. 101–119. [→](https://doi.org/10.1080/0305215X.2018.1440292)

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
| 892.8 | 3.000 | 3.000 | 0.00135 | 0.001350 | False | 124 | 375 | 101 | 1 | tr_interior_point |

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
| b | -0.003104 | -0.006057 |
| h | -0.002006 | -0.002340 |
| Px | 593.4 | 657.0 |
| Py | 1225 | 1142 |
| E | 2.900e+07 | 2.898e+07 |
| Sy | 38680 | 39000 |

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 3.000 | 0.001350 | False | series | 34254 |

| component_cor | stress | deflection |
|---|---:|---:|
| stress | 1 | 0.8778 |
| deflection | 0.8778 | 1 |

### FORM Results of Each Component (At Optimum)

| component | beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| stress | 3.015 | 0.001286 | 6 | 6 | 41 | 0 | 0 | tr_interior_point |
| deflection | 3.514 | 2.204e-4 | 9 | 9 | 62 | 0 | 0 | tr_interior_point |

### Notes Reported by Brinkpy

1. Validation (components 'stress', 'deflection'): Limit state function 'cantilever_beam_func' output shape validation required 2 function calls.
2. Validation: Design problem validation required 2 calls to the design objective function.
3. Validation: Validation of the design objective function analytic gradient and Hessian required 37 function calls.
4. Design: System problems use the reliability index approach (RIA): the system reliability index must equal the target. The performance measure approach (PMA) has no system form.

## Comparison With a Target for Each Mode

Hu and Du (2019) require a reliability index of 3 for each mode. With FORM, they report a volume of 890.77 at `mb = 2.2507` and `mh = 3.9577`. Analyzing their design with this problem file shows what that target means for the whole beam: both modes are at a reliability index of 3 (2.9997 for stress, 2.9994 for deflection), and the beam fails when either one does, so its probability of failure is 2.22e-3 (`beta = 2.845`), 1.6 times the 1.35e-3 that each mode reaches.

The system design gives the whole beam the target instead. It moves the deflection mode away from failure (`beta = 3.514`) and keeps the stress mode a little above the target (`beta = 3.015`), for a volume of 892.8, 0.23% more than the design for each mode.

## Monte Carlo Results

To check the probability of failure of the optimal design, set `mb` and `mh` in `DeterministicVariables` to the optimal values, rounded to 4 decimals, and run `analyze` with Monte Carlo:

```python
"DeterministicVariables": {
    "name": ["mb", "mh", "L", "Do"],
    "value": [2.3184, 3.8510, 100.0, 2.25],
},
```

The tables below are transcribed from the `Results` worksheet in `Cantilever_Beam-293be.xlsx` (Request ID `ca6131c9ab7841b6a1be9376f85293be`). The run took `00 min 01.57 sec`.

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 3.000 | 0.001351 | False | series | 92 |

### Monte Carlo Results

| beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---:|---:|---:|---:|---:|---:|---:|---|---|
| 3.009 | 0.001313 | 0.04361 | 0.05 | 400000 | 0 | 4 | True | False |

### Notes Reported by Brinkpy

1. Validation (components 'stress', 'deflection'): Limit state function 'cantilever_beam_func' output shape validation required 2 function calls.
2. Monte Carlo: Completed 4 cycles with `1.00e+05` samples per cycle.
3. Monte Carlo: Load and resistance histograms are not available for system problems.

## Interpretation Snapshot

- The design reaches the system target: `beta = 3.000` (`pf = 0.00135`) for the beam as a whole, with a volume of 892.8.
- Monte Carlo gives `pf = 0.001313` with `cv = 0.0436`, a standard error of about 0.00006. The target, 0.00135, is within 0.7 standard errors of it, so the simulation confirms that the whole beam reaches the target.
- The two modes are strongly correlated (`0.878`): both fail when the loads are high. At their design points, the stress mode fails with both loads about 2 standard deviations above their means and `Sy` below its mean, and the deflection mode with `Px` about 3 standard deviations above its mean, while `Sy` plays no part in it.
- Each design iteration analyzes both components, so the design needed 34,254 calls to the limit state function in 101 iterations (`lsf_calls`). The `lsf_count` of each component counts only its last analysis, at the optimum.
- A target for each mode, as in Hu and Du (2019), leaves the beam 1.6 times as likely to fail as each mode. A target for the system, as here, holds the beam itself to the target, for 0.23% more volume.
