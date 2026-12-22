---
title: "Systems Calibration Example: Cantilever Beam (Partial Factors)"
description: "Partial factor calibration of a series system: a common reliability index for its components, partial factors for each mode, and an exact solution check."
---

# Systems Calibration Example: Cantilever Beam (Partial Factors)

This page documents a `design` run that calibrates the partial factors of a series system: a cantilever beam that fails in bending stress or in deflection. The calibration finds, for each failure mode, the design point and the partial factors for which the beam as a whole reaches the target probability of failure. A short section at the end checks the method on a linear series system with an exact solution. For the keys of a system problem, see [Systems: Overview and Keys](index.md), and for a calibration with one limit state function, see the [Inverse FORM Example](../design/inverse-form.md).

!!! note "About the tables on this page"
    - Table values are rounded to 4 significant figures for readability. Very small/large values use scientific notation. Refer to the Excel/JSON result files for full precision.
    - The exception is the comparison with the exact solution in [Check With an Exact Solution](#check-with-an-exact-solution-linear-series), which keeps 7 significant figures to show the agreement.
    - Advanced solver diagnostics (for example `bsr_mult` and `bnds_mult` Lagrange multipliers) are included in the Excel/JSON result files and are not shown in the tables below.

## The Modeling Problem

The beam is the one of the [Systems Design Example](design.md), with its cross section fixed instead of designed: a width `b` with a mean of 2.3 in and a height `h` with a mean of 3.9 in, close to the optimal design found there. The beam fails if the bending stress at the fixed end exceeds the yield strength `Sy`, or if the deflection at the free end exceeds the allowed deflection `Do`. The beam is `L` = 100 in long, and `Do` is 2.25 in. The variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `b` | Width of the cross section | in | Normal | 2.3 | 0.01 | 0.0043 |
| `h` | Height of the cross section | in | Normal | 3.9 | 0.01 | 0.0026 |
| `Px` | Horizontal load at the free end | lb | Normal | 500 | 50 | 0.10 |
| `Py` | Vertical load at the free end | lb | Normal | 1,000 | 100 | 0.10 |
| `E` | Modulus of elasticity | psi | Normal | 2.9 × 10⁷ | 1 × 10⁵ | 0.0034 |
| `Sy` | Yield strength | psi | Normal | 39,000 | 500 | 0.013 |

A calibration asks a different question than a design. It doesn't change the beam. It finds the partial factors that a designer would apply to the characteristic values, the loads at their 95% fractiles and the strengths at their 5% fractiles, so that a design check with those factors gives the target reliability. Here the target is a probability of failure of 1.35e-3 (a reliability index of 3) for the beam as a whole.

This is a made-up example: no published calibration of this beam as a system is known. Its variables come from Hu and Du (2019), as in the design example.

## How Brinkpy Calibrates a Series System

For one limit state function, Inverse FORM finds the design point at the target reliability index, and the partial factors follow from it. A series system fails when any component fails, so each component must be more reliable than the target. Brinkpy gives every component the same reliability index, the component reliability index, and chooses it so that the system reaches the target:

1. Start with the component reliability index equal to the target reliability index, which no component can be below.
2. Run Inverse FORM for each component at this index. Each component's design point gives its sensitivity vector α, and the correlation between two components is ρ = α₁ · α₂.
3. Find the component reliability index for which the series system, with those correlations, has the target probability of failure. This step needs no calls to the limit state function.
4. Repeat steps 2 and 3 until the index stops changing, then run Inverse FORM once more at the final index. If the repetition doesn't converge, Brinkpy searches for it with a root finder instead.

The component reliability index lies between the target reliability index, for components that always fail together, and the index each of `m` independent components would need, about −Φ⁻¹(`target_pf`/`m`). Each component's design point at this index then gives its partial factors and, if the limit state function returns them, its load and resistance factors.

With `--use-sorm`, Brinkpy runs Inverse SORM for each component instead, so that every component's SORM reliability index equals the component reliability index. Calibration is available only for series systems. A parallel or cut set system stops with a message that says so.

## Run Context

Problem module:

- `problems/CantileverBeamCalibration.py`

Recorded result set: `Cantilever_Beam_Calibration-f3d6b` (.xlsx, .json, .py) and `profile-f3d6b.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile and run mode from saved profile:

- Profile used: `default`
- `run_type: design`
- `include_sorm: false`

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy design
```

`design` runs make no plots (see [Plot Behavior For `design` Runs](../design/inverse-form.md#plot-behavior-for-design-runs)).

## Profile Customization

This example uses the `default` profile. The Inverse FORM search of each component follows the [FORM and Inverse FORM Settings](../../profiles/profile-reference.md#form-and-inverse-form-settings), and with `--use-sorm`, the [SORM Settings](../../profiles/profile-reference.md#sorm-settings) also apply.

## Problem File Used

**Source:** made-up, with the variables of Hu, Z. and Du, X., "Efficient reliability-based design with second order approximations," *Engineering Optimization*, 2019, vol. 51, no. 1, p. 101–119. [→](https://doi.org/10.1080/0305215X.2018.1440292)

The stochastic variables are the width `b` and height `h` (in), the loads `Px` and `Py` (lb), the modulus of elasticity `E` (psi), and the yield strength `Sy` (psi). All are normal and uncorrelated. The length `L` is 100 in and the allowed deflection `Do` is 2.25 in.

One limit state function returns both components, and the load and resistance of each:

```python
"SystemProblem": {
    "logic": "series",
    "components": ["stress", "deflection"],
    "LimitStateFunction": cantilever_beam_func,
    "LSFisVectorized": True,
    "LSFisSmooth": True,
    "LSFisParallelizable": True,
    "LSFreturnsGradient": False,
    "LSFreturnsHessian": False,
    "LSFreturnsLandR": True,
},
```

```python
def cantilever_beam_func(X, D):
    b, h, Px, Py, E, Sy = X
    L, Do = D

    # Load of each component: the bending stress at the fixed end and the deflection at the free end
    stress = (6 * L) / (b * h) * (Px / b + Py / h)
    deflection = (4 * L**3 / E) * ((Px / (b**3 * h)) ** 2 + (Py / (b * h**3)) ** 2) ** 0.5

    # Resistance of each component: the yield strength and the allowed deflection
    yield_strength = np.full_like(stress, Sy)
    allowed_deflection = np.full_like(deflection, Do)

    # Limit state of each component, in the order of "components"
    g = [yield_strength - stress, allowed_deflection - deflection]

    # Load and resistance of each component
    L = [stress, deflection]
    R = [yield_strength, allowed_deflection]

    return g, [], [], L, R
```

### Design Keys

A `DesignProblem` with no `DesignObjectiveFunction` is a calibration (see [Design Problem Definition](../design/index.md)). For a system, the target applies to the system. `fractiles` sets the characteristic values: the means of `b` and `h`, the 95% fractiles of the loads, and the 5% fractiles of `E` and `Sy`:

```python
"DesignProblem": {
    "TargetPf": 1.35e-3,
    "fractiles": [0.5, 0.5, 0.95, 0.95, 0.05, 0.05],
},
```

## Design Results

The tables below are transcribed from the `Results` worksheet in `Cantilever_Beam_Calibration-f3d6b.xlsx`. For the meaning of each column, see [Results Tables Reference](../results-tables.md#design) and its [Calibration of a Series System](../results-tables.md#calibration-of-a-series-system) section.

### Header Information

| Field | Value |
|---|---|
| Problem | `Cantilever Beam Calibration` |
| Request ID | `634c2ceb5088441a8019e1723dcf3d6b` |
| Run time | `00 min 00.56 sec` |

### Design Data (Default Case)

| target_beta | actual_beta | target_pf | actual_pf | use_sorm | nit | root_method |
|---:|---:|---:|---:|---|---:|---|
| 3.000 | 3.000 | 0.00135 | 0.001350 | False | 2 | fixed_point |

`actual_beta` is the reliability index of the system with both components at the component reliability index. `nit` is the number of repetitions of steps 2 and 3, and `root_method` says that the repetition converged.

### Design Point Stochastic Variables Result

| var_name | fractile | char_value | x (stress) | partial_factor (stress) | x (deflection) | partial_factor (deflection) |
|---|---:|---:|---:|---:|---:|---:|
| b | 0.5 | 2.3 | 2.297 | 0.9986 | 2.295 | 0.9977 |
| h | 0.5 | 3.9 | 3.898 | 0.9995 | 3.898 | 0.9995 |
| Px | 0.95 | 582.2 | 598.6 | 1.028 | 642.5 | 1.103 |
| Py | 0.95 | 1,164 | 1,232 | 1.058 | 1,119 | 0.9612 |
| E | 0.05 | 2.884e+07 | 2.900e+07 | | 2.898e+07 | 1.005 |
| Sy | 0.05 | 38,180 | 38,660 | 1.013 | 39,000 | |

The empty partial factors are those of variables a component doesn't use: the stress doesn't depend on `E`, and the deflection doesn't depend on `Sy`. Such a variable stays at its mean in the component's design point.

### Load and Resistance Partial Factors

| component | Load | Resistance |
|---|---:|---:|
| stress | 1.047 | 1.013 |
| deflection | 1.061 | 1 |

### System Results

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 3.000 | 0.001350 | False | series | 118 |

| component_cor | stress | deflection |
|---|---:|---:|
| stress | 1 | 0.8697 |
| deflection | 0.8697 | 1 |

### Inverse FORM Results of Each Component

| component | beta | pf | lsf_value | lsf_count | beta_count | hbeta_count | nit | min_tries | min_method |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| stress | 3.146 | 8.271e-4 | 3.955 | 18 | 5 | 8 | 6 | 2 | tr_interior_point |
| deflection | 3.146 | 8.271e-4 | 0.05078 | 18 | 5 | 12 | 10 | 2 | tr_interior_point |

`glsf_count` and `hlsf_count` are 0, because the function returns no derivatives. The worksheet also gives each component's design point in standard normal space, with its `alpha`.

### Notes Reported by Brinkpy

1. Validation (components 'stress', 'deflection'): Limit state function 'cantilever_beam_func' output shape validation required 2 function calls.

## Interpretation Snapshot

- Both components are at a reliability index of 3.146 (`pf = 8.27e-4` each), and the beam as a whole at 3.000, the target. The component reliability index lies between the target, 3.000, and the 3.205 that two independent components would need. The two modes are strongly correlated (`0.870`), because both fail when the loads are high, so the component reliability index is close to the target: the system probability of failure, 0.00135, is well below the 0.00165 sum of the two components'.
- The partial factors differ between the modes. The stress check needs `Px` 2.8% and `Py` 5.8% above their characteristic values. The deflection check needs `Px` 10.3% above, and `Py` 3.9% below its characteristic value, because at the deflection design point `Py` is only 1.2 standard deviations above its mean, below its 95% fractile. A design code uses one factor for each load in every check. Choosing such factors is an optimization across the failure modes, which Brinkpy doesn't do: it gives each mode its own factors.
- The load and resistance factors give one design check for each mode: the load at the characteristic values times the load factor must not exceed the resistance at the characteristic values times the resistance factor. For the stress, the stress at the characteristic values times 1.047 must not exceed 1.013 × 38,180 psi. The resistance factor of the deflection is 1, because the allowed deflection `Do` is not random.
- Each factor is the design point value divided by the characteristic value, so the check with the factors is the check at the design point: the beam passes when its limit state function is not negative there. `lsf_value` is 3.955 psi for the stress (of a yield strength of 38,660 psi) and 0.05078 in for the deflection (of 2.25 in), so this beam passes both checks with a small margin.
- The calibration needed 118 calls to the limit state function (`lsf_calls`) in 2 repetitions and the final pass. The counts of each component, such as `lsf_count`, describe only its last Inverse FORM search, at the final component reliability index.

## Check With an Exact Solution: Linear Series

`LinearSeriesCalibration.py` is a series system whose calibration can be solved exactly: two resistances share one load, `g1 = R1 - S` and `g2 = R2 - S`, with `R1` normal (10, 1), `R2` normal (12, 1.5), and `S` normal (5, 1), all uncorrelated. Each component has its own function, which returns its gradient and Hessian, and its load `S` and resistance:

```python
def g1(X, D):
    R1, R2, S = X
    g = R1 - S
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([1.0, 0.0, -1.0])
        gh = np.zeros((3, 3))
    return g, gg, gh, S, R1
```

```python
"DesignProblem": {
    "TargetPf": 1e-3,
    "fractiles": [0.05, 0.05, 0.95],
},
```

Both limit state functions are linear in normal variables, so Inverse FORM is exact. The correlation of the components is σ_S² / √((σ_R1² + σ_S²)(σ_R2² + σ_S²)) = 0.3922, and the exact component reliability index β solves 1 − Φ₂(β, β; 0.3922) = 0.001, where Φ₂ is the bivariate standard normal distribution. The run (`Linear_Series_Calibration-89239.xlsx`) matches the exact solution to the 7 significant figures shown:

| Value | Brinkpy | Exact |
|---|---:|---:|
| Component `beta` | 3.287651 | 3.287651 |
| System `beta` | 3.090232 | 3.090232 |
| `component_cor` | 0.3922323 | 0.3922323 |
| Partial factor of `R1` (g1) | 0.9186290 | 0.9186290 |
| Partial factor of `S` (g1) | 1.102315 | 1.102315 |
| Partial factor of `R2` (g2) | 0.8283852 | 0.8283852 |
| Partial factor of `S` (g2) | 1.026909 | 1.026909 |

The load and resistance factors equal the partial factors of `S` and of the component's resistance. The calibration needed 14 calls to the limit state functions. Each component's last search reports `lsf_count = 0` and `nit = 1`: it started from the point of the previous repetition, already at the solution, and found every value it needed among the evaluations already made. The notes report 133 more calls for each component to check its gradient and Hessian, which `lsf_calls` doesn't include.
