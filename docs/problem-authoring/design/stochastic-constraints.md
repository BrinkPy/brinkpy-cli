---
title: "Stochastic Variable Constraints Example: CorrodedPipeRemainingLife.py"
description: "How to keep the design point inside the valid range of a limit state function with constraints on the stochastic variables, for a corroded pipeline."
---

# Stochastic Variable Constraints Example: `CorrodedPipeRemainingLife.py`

This page shows how to keep the search for the design point inside the range where a limit state function applies, with a constraint on the stochastic variables. The example finds the remaining life of a pipeline with an active corrosion defect for a target reliability index, and then checks the reliability with Monte Carlo simulation, where the same constraint has a different effect.

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - Advanced solver diagnostics (for example `br_mult`, `lsf_mult`, `bnds_mult`, and `constr_mult` Lagrange multipliers) are included in the Excel/JSON result files and are not shown in the tables below.

## The Modeling Problem

A pipeline carries a fluid at the pressure `pa`. A corrosion defect of depth `d` and length `L` in its wall lowers the pressure at which it fails, and the defect keeps growing. Ahammed (1998) estimates the failure pressure from the hoop stress at failure, with the flow strength `sy + 68.95` MPa and the Folias factor `M`, which accounts for the bulging of the wall at the defect. The pipe fails when the fluid pressure exceeds the failure pressure:

```text
g = 2 (sy + 68.95) (t / Dp) (1 - d / t) / (1 - d / (t M)) - pa
```

The defect was last measured at `T0` = 10 years and grows linearly with the corrosion rates `Rd` and `RL`, so at the exposure period `T` its depth is `d = d0 + Rd (T - T0)` and its length `L = L0 + RL (T - T0)`. The design finds the longest exposure period `T` for which the reliability index is at least 3, which gives the remaining life of the pipeline.

Ahammed adds that defects deeper than 0.8 times the wall thickness are not considered safe, because such deep defects might leak even when the failure pressure model predicts no rupture. A constraint on the stochastic variables, `d / t <= 0.8`, keeps the search for the design point inside the range where the failure pressure model applies. The results then show where the design point lies within that range, and a note reports any limit that stops the search. An active limit would mean that the most probable failure lies at the edge of the range. See [Constraints on Stochastic Variables](../index.md#constraints-on-stochastic-variables) for the keys and their effect on each method.

## Run Context

Problem module:

- `problems/CorrodedPipeRemainingLife.py`

Recorded result sets, each in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`:

- Design: `Corroded_Pipe_Remaining_Life-eb4b2` (.xlsx, .json, .py) and `profile-eb4b2.yaml`
- Monte Carlo at the design exposure period, removing the samples that violate the constraint: `Corroded_Pipe_Remaining_Life-44ec2` (.xlsx, .json, .py, .pickle, .pdf) and `profile-44ec2.yaml`
- Monte Carlo at the design exposure period, keeping those samples: `Corroded_Pipe_Remaining_Life-2ff3c` (.xlsx, .json, .py, .pickle, .pdf) and `profile-2ff3c.yaml`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Profiles and run modes from the saved profiles:

- Design: profile `default`, `run_type: design`, with `use_sorm: false` (saved in the profile as `include_sorm: false`)
- Monte Carlo: profiles `mc-remove-oob` and `mc-keep-oob`, two custom profiles shown under [Profile Customization](#profile-customization) below, `run_type: analyze`, `include_sorm: false`, `include_mc: true`

Equivalent commands:

```bash
brinkpy design
brinkpy analyze mc-remove-oob -m
brinkpy analyze mc-keep-oob -m
```

`-m` enables Monte Carlo simulation.

## Profile Customization

The design uses the `default` profile, where `design_xtol` and `design_gtol` are 0.001. See [Design Optimization Settings](../../profiles/profile-reference.md#design-optimization-settings).

The two Monte Carlo runs show the effect of the profile option `mc_remove_oob` on the constraint. Each profile was created with `brinkpy profile new` and changes three Monte Carlo options (see [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings)):

```yaml
# profiles/mc-remove-oob.yaml
reliability_options:
  mc_n: 2500000
  mc_seed: 1
  mc_remove_oob: true
```

```yaml
# profiles/mc-keep-oob.yaml
reliability_options:
  mc_n: 2500000
  mc_seed: 1
  mc_remove_oob: false
```

With `mc_remove_oob: true`, the default, Monte Carlo removes the samples that violate a constraint from the statistics. With `false`, it keeps them. The same seed and the same number of samples make both runs draw the same 2,500,000 samples, so the only difference between their results is the treatment of the samples beyond the limit.

## Problem File Used

**Source:** Ahammed, M., "Probabilistic estimation of remaining life of a pipeline in the presence of active corrosion defects," *International Journal of Pressure Vessels and Piping*, vol. 75, no. 4, 1998, pp. 321–329. [→](https://doi.org/10.1016/S0308-0161(98)00006-4)

The stochastic variables are uncorrelated, all normal except the lognormal yield strength:

| Variable | Description | Mean | Coefficient of variation |
|---|---|---:|---:|
| `d0` | Defect depth at `T0` | 3 mm | 0.10 |
| `Dp` | Pipe diameter | 600 mm | 0.03 |
| `L0` | Defect length at `T0` | 200 mm | 0.05 |
| `pa` | Fluid pressure | 5 MPa | 0.10 |
| `Rd` | Radial corrosion rate | 0.10 mm/yr | 0.20 |
| `RL` | Longitudinal corrosion rate | 0.10 mm/yr | 0.20 |
| `sy` | Yield strength | 423 MPa | 0.067 |
| `t` | Wall thickness | 10 mm | 0.05 |

The paper calls the pipe diameter `D`. The example names it `Dp`, because `D` is the argument that holds the deterministic variables in a Brinkpy function. The deterministic variables are the exposure period `T`, the design variable, and `T0` = 10 years. The limit state function returns the failure pressure as the resistance and the fluid pressure as the load:

```python
def LSF(X, D):
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D

    # Defect depth and length at the exposure period T
    d = d0 + Rd * (T - T0)
    L = L0 + RL * (T - T0)

    # Folias factor (Kiefner and Vieth)
    r = L**2 / (Dp * t)
    M = np.where(r <= 50, np.sqrt(np.abs(1 + 0.6275 * r - 0.003375 * r**2)), 0.032 * r + 3.3)

    # Failure pressure (resistance) and fluid pressure (load)
    Resistance = 2 * (sy + 68.95) * t / Dp * (1 - d / t) / (1 - d / (t * M))
    Load = pa

    g = Resistance - Load
    ...
```

### Keys That Implement the Constraint

The constraint function `depth_ratio` returns `d / t`, with an upper limit of 0.8:

```python
"StochasticVariables": {
    "name": ["d0", "Dp", "L0", "pa", "Rd", "RL", "sy", "t"],
    ...
    "constraints": [
        {"fun": depth_ratio, "lb": [0.0], "ub": [0.8], "jac": depth_ratio_jacobian, "hess": depth_ratio_hessian},
    ],
},
```

Each constraint function receives the stochastic variables `X` and the deterministic variables `D`, as the limit state function does, so `depth_ratio` uses the current exposure period `T` of the design. `depth_ratio_jacobian` returns the gradient of the output with respect to `X`, one row per output, so a 1 × 8 matrix. `depth_ratio_hessian` also receives `v`, which holds one Lagrange multiplier per output, and returns the 8 × 8 Hessian of `v[0] (d / t)`:

```python
def depth_ratio(X, D):
    # Ratio of the defect depth at the exposure period T to the wall thickness
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D

    return np.array([(d0 + Rd * (T - T0)) / t])  # (1,) or (1, m)


def depth_ratio_jacobian(X, D):
    # Jacobian of depth_ratio with respect to the stochastic variables
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D
    d = d0 + Rd * (T - T0)

    return np.array([[1.0 / t, 0.0, 0.0, 0.0, (T - T0) / t, 0.0, 0.0, -d / t**2]])  # (1, 8)


def depth_ratio_hessian(X, v, D):
    # Hessian of np.dot(depth_ratio, v) with respect to the stochastic variables
    d0, Dp, L0, pa, Rd, RL, sy, t = X
    T, T0 = D
    d = d0 + Rd * (T - T0)

    H = np.zeros((8, 8))
    H[0, 7] = H[7, 0] = -v[0] / t**2
    H[4, 7] = H[7, 4] = -v[0] * (T - T0) / t**2
    H[7, 7] = v[0] * 2 * d / t**3

    return H  # (8, 8)
```

Without `jac`, SciPy would approximate the Jacobian with finite differences, which takes extra constraint calls for each of the 8 variables. Without `hess`, it would approximate the Hessian with a quasi-Newton (BFGS) update.

### Design Keys

The design maximizes the exposure period `T`, so the design objective function returns `-T`, and the reliability index must be at least 3:

```python
"DesignProblem": {
    "DesignObjectiveFunction": DOF,
    ...
    "DesignVariables": ["T"],
    "InitialGuess": [20.0],
    "lb": [10.0],
    "ub": [60.0],
    "TargetBeta": 3.0,
},
```

```python
def DOF(d, D):
    # The design maximizes the exposure period T, so it minimizes -T
    T = d[0] if np.ndim(d) == 1 else d
    f = -T
    g = []
    h = []
    if np.ndim(d) == 1:
        g = np.array([-1.0])
        h = np.array([[0.0]])

    return f, g, h
```

The lower bound of `T` is the time of the last inspection, `T0`. The design defines no `fractiles`, so the results include no partial factors.

!!! note "Comparison with the paper"
    Brinkpy reproduces Ahammed's results. Setting `T` in `DeterministicVariables` to each exposure period of the paper and running `brinkpy analyze` gives:

    | `T` (years) | β, paper | β, Brinkpy | pf, paper | pf, Brinkpy |
    |---:|---:|---:|---:|---:|
    | 20 | 5.442 | 5.442 | 2.642e-8 | 2.636e-8 |
    | 30 | 3.777 | 3.777 | 7.95e-5 | 7.933e-5 |
    | 40 | 2.226 | 2.226 | 0.0130 | 0.01302 |
    | 50 | 0.973 | 0.973 | 0.1653 | 0.1653 |

    The paper's probabilities of failure come from its reliability indices rounded to three decimals, which explains the small differences at 20 and 30 years. The contributions of the variables in the paper's Table 2, the squares of the alpha values in percent, also match Brinkpy's, except that of `d0` at 20 years, which reads 14.8: Brinkpy gives 14.08, and with that value the paper's column adds up to 100%.

    With a minimum reliability index of 3, the paper reads a remaining life of about 25 years from its Figure 2, an exposure period of about 35 years. The design below finds it exactly: 34.81 years, a remaining life of 24.81 years.

## Design Results

The tables below are transcribed from the `Results` worksheet in `Corroded_Pipe_Remaining_Life-eb4b2.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#design).

### Header Information

| Field | Value |
|---|---|
| Problem | `Corroded Pipe Remaining Life` |
| Request ID | `12c5bcd0b69549499bd94ad58feeb4b2` |
| Run time | `00 min 01.55 sec` |

### Design Data

| obj_value | target_beta | actual_beta | target_pf | actual_pf | use_sorm | dof_count | beta_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| -34.81 | 3 | 3.000 | 0.001350 | 0.001351 | False | 6 | 14 | 9 | 2 | tr_interior_point |

### Design Variables Result

| var_name | opt_value | lb | ub |
|---|---:|---:|---:|
| T | 34.81 | 10 | 60 |

### Design Point Stochastic Variables Result

| var_name | x |
|---|---:|
| d0 | 3.313 |
| Dp | 604.4 |
| L0 | 201.7 |
| pa | 5.454 |
| Rd | 0.1345 |
| RL | 0.1002 |
| sy | 406.3 |
| t | 9.038 |

### FORM Results (At Optimum)

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | min_method |
|---:|---:|---:|---:|---:|---:|---:|---|
| 3.000 | 0.001351 | 11 | 11 | 727 | 0 | 0 | tr_interior_point |

### Stochastic Variables Constraints

See [Stochastic Variables Constraints](../results-tables.md#stochastic-variables-constraints) for the columns.

| constr_name | constr_row | lb | ub | value | constr_count |
|---|---:|---:|---:|---:|---:|
| depth_ratio | 1 | 0 | 0.8 | 0.7356 | 260 |

### Notes Reported by Brinkpy

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Design problem validation required 2 calls to the design objective function.
3. Validation: Validation of stochastic variables constraint function 'depth_ratio' analytic gradient and Hessian required 773 function calls.
4. Validation: Validation of the design objective function analytic gradient and Hessian required 37 function calls.

## Monte Carlo Results

To check the probability of failure at the design, set `T` in `DeterministicVariables` to the optimal value and run `analyze` with Monte Carlo, once with each profile:

```python
"DeterministicVariables": {
    "name": ["T", "T0"],
    "value": [34.8052, 10.0],
},
```

The tables below are transcribed from the `Results` worksheets in `Corroded_Pipe_Remaining_Life-44ec2.xlsx` (`mc-remove-oob`) and `Corroded_Pipe_Remaining_Life-2ff3c.xlsx` (`mc-keep-oob`).

### Header Information

| Field | `mc-remove-oob` | `mc-keep-oob` |
|---|---|---|
| Problem | `Corroded Pipe Remaining Life` | `Corroded Pipe Remaining Life` |
| Request ID | `fcc6ea5cc1194f6d84401155ff144ec2` | `dbc2d91280b949bd93ed39bacbd2ff3c` |
| Run time | `00 min 08.35 sec` | `00 min 08.75 sec` |

### FORM Results

Both runs give the same FORM results:

| beta | pf | beta_count | hbeta_count | lsf_count | glsf_count | hlsf_count | nit | min_tries | min_method |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 3.000 | 0.001351 | 11 | 11 | 98 | 0 | 0 | 16 | 2 | tr_interior_point |

### Stochastic Variables Constraints

Both runs give the same constraint value at the design point:

| constr_name | constr_row | lb | ub | value | constr_count |
|---|---:|---:|---:|---:|---:|
| depth_ratio | 1 | 0 | 0.8 | 0.7356 | 10 |

### Monte Carlo Results

| Profile | beta | pf | cv | max_cv | size | %_removed | cycles | auto_size | mc_with_is |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| `mc-remove-oob` | 3.022 | 0.001257 | 0.01783 | 0.05 | 2,500,000 | 0.01796 | 4 | False | False |
| `mc-keep-oob` | 2.985 | 0.001419 | 0.01678 | 0.05 | 2,500,000 | 0 | 4 | False | False |

`max_cv` doesn't apply, because `mc_n` sets the number of samples (`auto_size` is `False`).

### Notes Reported by Brinkpy

`mc-remove-oob`:

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of stochastic variables constraint function 'depth_ratio' analytic gradient and Hessian required 773 function calls.
3. Monte Carlo: Completed 4 cycles with 6.25e+05 samples per cycle.
4. Monte Carlo: 0.02% of samples violated the following constraints: 'depth_ratio' out of 2.50e+06 total samples and were excluded from the Monte Carlo statistics.
5. Monte Carlo: If a large fraction of samples were not finite, out of bounds or violated constraints, consider adjusting the statistical distributions of the variables, truncating them to finite lower (lb) and upper (ub) bounds, and reviewing any constraints on the variables to make sure they are valid.

`mc-keep-oob`:

1. Validation: Limit state function 'LSF' output shape validation required 2 function calls.
2. Validation: Validation of stochastic variables constraint function 'depth_ratio' analytic gradient and Hessian required 783 function calls.
3. Monte Carlo: Completed 4 cycles with 6.25e+05 samples per cycle.
4. Monte Carlo: 0.02% of samples violated the following constraints: 'depth_ratio' out of 2.50e+06 total samples but were included in the Monte Carlo statistics.
5. Monte Carlo: If a large fraction of samples were not finite, out of bounds or violated constraints, consider adjusting the statistical distributions of the variables, truncating them to finite lower (lb) and upper (ub) bounds, and reviewing any constraints on the variables to make sure they are valid.

The PDF result files of these runs are `Corroded_Pipe_Remaining_Life-44ec2.pdf` and `Corroded_Pipe_Remaining_Life-2ff3c.pdf`.

## Interpretation Snapshot

- The pipeline reaches the target reliability index of 3 up to an exposure period of 34.81 years, 24.81 years after the last inspection, within the 0.001 tolerance of the design.
- At the design point, `d / t` is 0.7356, below the limit of 0.8, so the reliability index comes from the range where the failure pressure model applies. No limit is active, so Brinkpy reports no note about the constraint. The constraint would become active only near an exposure period of 60 years.
- At the design point, the wall thickness `t`, the corrosion rate `Rd`, the defect depth `d0`, and the fluid pressure `pa` contribute most to the reliability index, with 41%, 33%, 12%, and 9% of the squared alpha values.
- Of the 2,500,000 samples, 449 (0.01796%) have `d / t > 0.8`. With `mc-keep-oob`, 3,548 samples fail. With `mc-remove-oob`, 3,142 of the remaining samples fail, so 406 of the 449 removed samples, 90%, are failures. Removing them lowers the probability of failure by 11%, from 0.001419 to 0.001257, which makes it smaller than FORM's.
- With every sample kept, FORM's 0.001351 is 5% below Monte Carlo's 0.001419, about 2.9 standard errors. This is the error of the first-order approximation of FORM.
- Removing samples that violate a constraint is right when the limit marks values the model can't describe, so that their outcome is unknown. Here the limit marks defects that Ahammed considers unsafe, so these samples are failures and should stay in the statistics, as with `mc_remove_oob: false`. A limit like this can also be modeled as a second failure mode, `0.8 - d / t`, of a series system with the burst (see [Systems: Overview and Keys](../systems/index.md)). The constraint still serves FORM and the design, because it is inactive at the design point.
- `depth_ratio` provides its Jacobian and Hessian. Checking both against finite differences before the run took 773 calls (note 3). The limit state function has no analytic gradient, so the design needed 727 calls to it for the gradients by finite differences.
