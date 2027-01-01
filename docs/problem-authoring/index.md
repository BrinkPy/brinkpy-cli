---
title: "Problem Definition"
description: "How to write a Brinkpy problem module in Python: the limit state function, stochastic and deterministic variables, distributions, constraints, and plot settings."
---

# Problem Definition

This section explains how to define a Brinkpy problem module (`*.py`) that can be selected from the `problems/` directory and solved by `analyze`, `design`, or `simulate` commands.

For result-folder location and output filename conventions, see [CLI Result Files](../cli/results-files.md).

## How This Section Is Organized

This page describes the problem file format: the top-level keys, the variables, the limit state function, and the plot keys. It uses short snippets from the packaged example problems to illustrate them.

The rest of the section teaches by example. The pages under **Analyze Examples**, **Design Examples**, **Simulate Examples**, **Plot Examples**, and **System Examples** each walk through one or two packaged example problems: the problem file, the command that runs it, the result tables and figures, and how to read them. Use them as templates for your own problems. To run the examples yourself, copy them into your project folder with `brinkpy examples copy` (see [Packaged Example Problems](../examples.md)).

The [Results Tables Reference](results-tables.md) explains every column of the tables in the `Results` worksheet of the Excel result file, and the example pages link to it. The **Design Examples** group also has its own overview and a reference of the `DesignProblem` keys, and the **System Examples** group an overview of the `SystemProblem` keys for problems with several failure modes.

Besides the tables, each result set has notes: short messages about the run, such as the checks Brinkpy made, the settings it chose, and the limits a result reached. They appear in the Notes section at the end of the same worksheet and in the `Info` list of the JSON file. The example pages list them under **Notes Reported by Brinkpy**.

## Minimal File Pattern

A problem module should expose `Problem()` (or `problem()`) and return a dictionary.

```python
import numpy as np


def Problem():
    return {
        "Name": "MyProblem",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFisParallelizable": True,
        "LSFreturnsGradient": False,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": False,
        "DeterministicVariables": {"name": [], "value": []},
        "StochasticVariables": {
            "name": ["X1", "X2"],
            "type": ["normal", "normal"],
            "mean": [10.0, 4.0],
            "std": [1.0, 0.5],
        },
    }


def LSF(X, D):
    X1, X2 = X
    g = X1 - X2
    gg = []
    gh = []
    L = []
    R = []
    return g, gg, gh, L, R
```

## Top-Level Problem Keys

The sections below describe each key in detail. The keys of type `bool` are called flags on these pages. A flag must be `True` or `False`. Any other value, such as the string `"False"`, stops the run with an error.

| Key | Required | Type | Purpose |
|---|---|---|---|
| `Name` | Yes | `str` | Human-readable problem name used in outputs. |
| `LimitStateFunction` | Yes | callable | Function implementing `g(X, D)` that returns `g, gg, gh, L, R` (see [Required Return Values](#required-return-values)). Define it with `def` in the problem file (see [Module Self-Containment](#module-self-containment)). |
| `LSFisVectorized` | Yes | `bool` | Whether `LSF` can process batched samples, with `X` of shape `(n_var, n_samples)` (see [Vectorized and Parallel Evaluation](#vectorized-and-parallel-evaluation)). |
| `LSFisSmooth` | Yes | `bool` | Whether the limit state function is smooth. Selects the optimizer for FORM and Inverse FORM (see [Smooth and Non-Smooth Functions](#smooth-and-non-smooth-functions)). |
| `LSFisParallelizable` | No (default `False`) | `bool` | Whether simulations may evaluate a function that is not vectorized at several samples at the same time (see [Vectorized and Parallel Evaluation](#vectorized-and-parallel-evaluation)). |
| `LSFreturnsGradient` | Yes | `bool` | Whether `LSF` returns the gradient `gg` for a single point. If `False`, Brinkpy ignores `gg` (see [LSF Derivative Return Modes](#lsf-derivative-return-modes)). |
| `LSFreturnsHessian` | Yes | `bool` | Whether `LSF` returns the Hessian `gh` for a single point. If `False`, Brinkpy ignores `gh` (see [LSF Derivative Return Modes](#lsf-derivative-return-modes)). |
| `LSFreturnsLandR` | Yes | `bool` | Whether `LSF` returns the load `L` and resistance `R`, used for the load and resistance histogram and partial factors. If `False`, Brinkpy ignores `L` and `R` (see [Required Return Values](#required-return-values)). |
| `DeterministicVariables` | Yes | `dict` | Deterministic variables and fixed values (see [`DeterministicVariables` Keys](#deterministicvariables-keys)). |
| `StochasticVariables` | Yes | `dict` | Random variable definition: names, distributions, moments, and correlations (see [`StochasticVariables` Keys](#stochasticvariables-keys)). |
| `LSFplot` | Optional | `dict` | Axis mapping and limits for limit state function (LSF) plots (see [`LSFplot`](#lsfplot)). |
| `RFADplot` | Optional | `dict` | Axis mapping and limits for reliability-based failure assessment diagram (RFAD) plots (see [`RFADplot`](#rfadplot)). |
| `ISplot` | Optional | `dict` | Axis mapping for importance sampling (IS) diagnostic plots (see [`ISplot`](#isplot)). |
| `DesignProblem` | Required for `design` runs | `dict` | Design-specific definitions: objective, constraints, and variables (see [`DesignProblem` Keys](design/design-keys.md)). |
| `SystemProblem` | For a system with several failure modes, in place of `LimitStateFunction` and its flags | `dict` | The components, each with its limit state function, and how they combine (see [Systems: Overview and Keys](systems/index.md)). |

## Names in Your Functions

Brinkpy calls the functions your problem file defines: the limit state function and, depending on the problem, the design objective function, constraint functions, and plot axis functions. It passes their arguments by position and reads the values they return by position, so the names are yours to choose. These pages write `X` and `D` for the arguments of a limit state function and `g`, `gg`, `gh`, `L`, and `R` for its returned values only as a convention: a function `def LSF(x, det)` that returns `margin, grad, hess, load, resistance` works the same. What matters is the order, which each function's contract gives. The names you unpack the variables into, as in `Y, Z, M = X`, don't have to match the names in `StochasticVariables` either, though matching them makes the function easier to read. In [`FootingBearingCapacity.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FootingBearingCapacity.py), for example, `g` is the unit weight of the soil, one of the stochastic variables, so the limit state function returns its value as `margin`.

## Limit State Function Contract

Your `LSF` must accept:

- `X`: stochastic variables
- `D`: deterministic variables

Expected argument order:

- `X` follows the order of `StochasticVariables.name`.
- `D` follows the order of `DeterministicVariables.name`.

This means `X` is the stochastic-variable vector (or batch of vectors), while `D` is the deterministic state used by the problem definition.

Expected shape behavior:

- **`LSFisVectorized=True`:** the function must work on many points in one call, in both `X` and `D`. Brinkpy evaluates many points at once whenever it can.
    - `X` has shape `(n_var, n_points)`, one row per variable in `StochasticVariables.name` order, for example all the Monte Carlo samples at once.
    - `D` holds the deterministic values in the order of `DeterministicVariables.name`. In most calls they are the same for all the points: an array with one value per deterministic variable, a number when there is one, and an empty array when there are none. The limit state function plot (`--plot-lsf`) gives each point its own deterministic values instead, because it evaluates its whole grid in one call. `D` then has shape `(n_det, n_points)`, one column per point, or `(n_points,)` when there is one deterministic variable. This happens in every such plot, whichever variables are on its axes.
    - Some steps still evaluate a single point, with `X` of shape `(n_var,)` and `D` as in most calls. This is why the worked example below checks `X.ndim == 1`.
- **`LSFisVectorized=False`:** Brinkpy evaluates one point at a time. `X` has shape `(n_var,)`, and `D` holds one value per deterministic variable, a number when there is one, and an empty array when there are none.

Read each variable from its row of `X`, either by unpacking, as in `Y, Z, M = X` in the worked example below, or by indexing, as in `X[0]` for the first variable. Both work for a single point and for a batch of points. Read the deterministic variables by unpacking too, as in `C, Lambda = D`, or `c = D` when there is one. Unpacking works for every shape of `D`, while indexing such as `D[0]` fails when `D` is a number. To learn how indexing works, see NumPy's [Indexing on ndarrays](https://numpy.org/doc/stable/user/basics.indexing.html#basic-indexing), or start with the beginner's guide, [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html#indexing-and-slicing). For a packaged example that reads a group of variables with a slice, as in `K = X[:10]`, and uses the same code for a single point and a batch of points, see [`HeterogeneousSoilHead.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/HeterogeneousSoilHead.py) and its walkthrough, [Strongly Curved Limit State](analyze/strongly-curved-limit-state.md#problem-file-used).

### Required return values

The function always returns five values, in this order: `return g, gg, gh, L, R`. Three flags tell Brinkpy which of them hold results. When a flag is `False`, return `[]` in place of the matching values:

| Value | Meaning | Return it when | Otherwise return |
|---|---|---|---|
| `g` | The limit state function value, with failure when `g <= 0`. It has one value per point. | Always | |
| `gg` | The gradient of `g` with respect to the stochastic variables (see [Gradient](#gradient-gg-definition)). | `LSFreturnsGradient` is `True` and `X` is a single point | `[]` |
| `gh` | The Hessian of `g` with respect to the stochastic variables (see [Hessian](#hessian-gh-definition)). | `LSFreturnsHessian` is `True` and `X` is a single point | `[]` |
| `L` | The load, or demand, with the same shape as `g`. | `LSFreturnsLandR` is `True` | `[]` |
| `R` | The resistance, or capacity, with the same shape as `g`. Brinkpy assumes `g = R - L`. | `LSFreturnsLandR` is `True` | `[]` |

For example, a function with a gradient, but without a Hessian or load and resistance values, returns `g, gg, [], [], []` for a single point and `g, [], [], [], []` for many points.

Brinkpy never uses `gg` or `gh` from a vectorized call, where `X` holds many points, because derivatives for many points can use a lot of memory. `L` and `R` are different: when `LSFreturnsLandR` is `True`, return them for a single point and for many points, because Monte Carlo uses them for its load and resistance histogram.

Before the run, Brinkpy checks the function at a single point. If the function returns a value whose flag is `False`, a note reports it. The run continues without that value, but the note usually means the flag should be `True`.

### Gradient (`gg`) definition

For a single point (`X.ndim == 1`):

- `gg` is the derivative vector `dg/dx_i` in the same variable order as `name`.
- Shape should be `(n_var,)`.

For a vectorized call, return `[]`, as explained in [Required Return Values](#required-return-values).

### Hessian (`gh`) definition

For a single point (`X.ndim == 1`):

- `gh` is the matrix of second derivatives `d2g/(dx_i dx_j)`.
- Shape should be `(n_var, n_var)`.
- Keep symmetry when mathematically expected.

As with the gradient, return `[]` for a vectorized call.

## LSF Derivative Return Modes

Set `LSFreturnsGradient` and `LSFreturnsHessian` to match what your function returns:

| `LSFreturnsGradient` | `LSFreturnsHessian` | `LSF` expectation |
|---|---|---|
| `False` | `False` | Return `[]` for `gg` and `gh` |
| `True` | `False` | Return `gg` for a single point and `[]` for `gh` |
| `True` | `True` | Return `gg` and `gh` for a single point |

There is no mode that returns the Hessian without the gradient. A user-provided Hessian is defined in real space, and Brinkpy needs the gradient to transform it into the standard normal space used by FORM and SORM. In practice, if you can derive the Hessian analytically, the gradient is usually straightforward.

Brinkpy checks a provided gradient or Hessian against finite differences before using it (see [Derivative Checking](../profiles/profile-reference.md#derivative-checking)).

## Vectorized and Parallel Evaluation

Monte Carlo simulation and importance sampling evaluate the limit state function at many samples. `LSFisVectorized` and `LSFisParallelizable` decide how:

| `LSFisVectorized` | `LSFisParallelizable` | How Brinkpy evaluates the samples |
|---|---|---|
| `True` | Ignored | In one call, with `X` holding all the samples |
| `False` | `True` | One sample per call. The samples are split into blocks, and several processes run at the same time, each calling the function once for every sample of its blocks |
| `False` | `False` | One sample per call, one call after another |

FORM, Inverse FORM, SORM, and design runs don't use `LSFisParallelizable`. Parallel here means running calls at the same time. It is unrelated to [parallel systems](#series-and-parallel-systems).

Choose in this order:

1. Vectorize the function if you can. One call with NumPy array operations is usually by far the fastest option.
2. If you can't, set `LSFisParallelizable` to `True` when each call is slow. A function often can't be vectorized when each point needs its own numerical solution computed inside the module (see [Module Self-Containment](#module-self-containment)), for example:
    - Solving an equation for each point with `scipy.optimize`, such as `brentq` or `fsolve`.
    - Integrating numerically for each point with `scipy.integrate`, such as `quad` or `solve_ivp`.
    - Assembling and solving a small finite element or finite difference model written in the module.
    - Iterating until a result converges, with a number of iterations that differs from point to point.
3. Leave `LSFisParallelizable` as `False` when each call is fast. Starting the processes and sending the samples to them then takes longer than the parallel calls save.

Set `LSFisParallelizable` to `True` only when every call is independent of the others. The function must not change global variables or other values that later calls read, such as a cache of earlier results or a starting guess carried from one call to the next. Each process has its own copy of those values, so a change in one process is not seen by the others, and the results can depend on how the samples were split between the processes.

When `LSFisVectorized` is `False` and `LSFisParallelizable` is missing, a simulation reports a note suggesting `LSFisParallelizable`. Set it to `True` or `False` to show you have made the choice.

## Smooth and Non-Smooth Functions

`LSFisSmooth` tells Brinkpy whether the limit state function is smooth, meaning that it has no kinks, steps, or jumps, so its gradient changes continuously. Brinkpy uses it to choose the optimizer for FORM and Inverse FORM:

| `LSFisSmooth` | Optimizer | Kind |
|---|---|---|
| `True` | SciPy's [`trust-constr`](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-trustconstr.html) | Uses gradients and Hessians. Those the function does not return are approximated: gradients with finite differences and Hessians with BFGS updates. |
| `False` | SciPy's [`COBYQA`](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-cobyqa.html) | Derivative-free. |

`DOFisSmooth` makes the same choice for the design objective function in objective optimization (see [Design Keys](design/design-keys.md#additional-keys-for-objective-optimization)). In a design run, each flag applies to its own optimization: `DOFisSmooth` to the search for the optimal design, and `LSFisSmooth` to the FORM analysis inside it.

Set the flag to `False` when the function has kinks or steps, for example from `numpy.minimum()` or `numpy.maximum()`, `abs()`, `if` branches, or table lookups. Otherwise leave it `True`, because the optimizer that uses derivatives is usually faster and more accurate.

The flag changes the following:

| | Smooth (`True`) | Non-smooth (`False`) |
|---|---|---|
| Analytic derivatives (`gg`, `gh`, or `g`, `h` for the design objective function) | Used when the matching `returns` flag is `True` | Not used |
| Bounds and constraints | Respected | Respected |
| `keep_feasible` on bounds and constraints | Used | No effect |
| Lagrange multipliers (`bnds_mult`, `constr_mult`) | Reported | Empty |
| Restarts to refine a result (counted in `min_tries`) | Can happen when there are bounds or constraints | None |
| `min_method` in the results | The `trust-constr` algorithm used: `equality_constrained_sqp` or `tr_interior_point` (see [`min_method`](results-tables.md#form-results)) | `COBYQA` |
| SORM with `sor_fit_method: "SR1"` | Allowed | Not allowed: the run stops with an error |

!!! warning "SORM assumes a smooth limit state function"
    SORM approximates the limit state surface at the design point with its curvatures, which assumes the function is smooth there. With `LSFisSmooth = False`, SORM still runs and adds a note to the results, but if the design point lies on a kink, the curvatures do not describe the surface and the SORM result can be wrong. Check it with Monte Carlo or importance sampling.

    The `SR1` fit method can't be used then. It builds the Hessian from the gradients that `trust-constr` computes during FORM, so it needs no extra function calls. COBYQA computes no gradients.

## Series and Parallel Systems

A problem with several failure modes, such as a pipeline that can burst or leak, or a beam that fails in bending or in deflection, is a system. Define it with the `SystemProblem` key, which gives each failure mode its own limit state function and says how they combine: in series, in parallel, or by cut sets. FORM and SORM then analyze each mode and Brinkpy combines them into the probability of failure of the system. See [Systems: Overview and Keys](systems/index.md).

Use `SystemProblem` rather than combining the modes in one function, such as the minimum of their values. FORM, SORM, Inverse FORM, and design optimization find one design point, so with a combined function they describe only one mode and miss the others.

## Worked LSF Example (`BeamPlasticMomentCorrelated.py`)

In [`BeamPlasticMomentCorrelated.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/BeamPlasticMomentCorrelated.py), the stochastic variables are `Y`, `Z`, and `M`, and there are no deterministic variables:

- `StochasticVariables.name = ["Y", "Z", "M"]`
- `DeterministicVariables.name = []`

The limit state function is:

```python
def LSF(X, D):
    Y, Z, M = X

    L = M  # Load
    R = Y * Z  # Resistance

    g = R - L

    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([Z, Y, -1.0])
        gh = np.array([
            [0.0, 1.0, 0.0],
            [1.0, 0.0, 0.0],
            [0.0, 0.0, 0.0],
        ])

    return g, gg, gh, L, R
```

For that example:

- `R = Y × Z`
- `L = M`
- `g = R - L = Y × Z - M`

Analytical gradient:

- `dg/dY = Z`
- `dg/dZ = Y`
- `dg/dM = -1`

So:

```python
gg = np.array([Z, Y, -1.0])
```

Analytical Hessian:

- `d2g/dYdZ = 1`
- `d2g/dZdY = 1`
- all other second derivatives are zero

```python
gh = np.array([
    [0.0, 1.0, 0.0],
    [1.0, 0.0, 0.0],
    [0.0, 0.0, 0.0],
])
```

`BeamPlasticMomentCorrelated` sets both derivative flags to `True`, so Brinkpy uses the analytic gradient and Hessian during FORM convergence and SORM curvature fitting.

## `DeterministicVariables` Keys

| Key | Required | Type | Meaning |
|---|---|---|---|
| `name` | Yes | `list[str]` | Deterministic variable names (order matters) |
| `value` | Yes | `list[float]` | Deterministic values in same order as `name` |

Rules:

- `len(name)` must match `len(value)`.
- Keep deterministic variable order consistent with how `D` is unpacked inside `LSF(X, D)`.

## `StochasticVariables` Keys

Core keys used in all example problems:

| Key | Required | Type | Meaning |
|---|---|---|---|
| `name` | Yes | `list[str]` | Random variable names (defines variable order in `X`) |
| `type` | Yes | `list[str]` | Distribution per variable, e.g. `normal`, `lognormal`, `gumbelmax` |
| `mean` | Yes | `list[float]` | Mean values |
| `std` | Yes, unless `cv` is given | `list[float]` | Standard deviations |
| `cv` | Instead of `std` | `list[float]` | Coefficients of variation (standard deviation divided by mean) |
| `cor_list` | No | `list[list]` | Pairwise correlation entries `[var_i, var_j, rho]` |
| `cor` | No | `list[list]` | Full correlation matrix in variable order |

Advanced/optional fields can also be used depending on model needs:

| Key | Required | Type | Meaning |
|---|---|---|---|
| `lb` | Conditional | `list[float]` | Lower bounds per stochastic variable; required for some distributions and optional otherwise |
| `ub` | Conditional | `list[float]` | Upper bounds per stochastic variable; required for some distributions and optional otherwise |
| `keep_feasible` | No | `bool` or `list[bool]` | Whether FORM and Inverse FORM must keep every point they try inside `[lb, ub]`, either one value for all variables or one per variable (see [Keeping the Search Inside the Bounds](#keeping-the-search-inside-the-bounds)) |
| `truncated` | No | `list[bool]` | Whether each variable distribution is truncated to `[lb, ub]` |
| `skewness` | Conditional | `list[float]` | Skewness of each generalized extreme value variable defined by its moments, or `None` for the other variables (see [Generalized Extreme Value Distribution](#generalized-extreme-value-distribution)) |
| `param3` | Conditional | `list[float]` | Shape `ξ` of each generalized extreme value variable defined by its natural parameters, or `None` for the other variables (see [Generalized Extreme Value Distribution](#generalized-extreme-value-distribution)) |
| `threshold` | No | `list[float]` | The lowest value of a lognormal, exponential, gamma, Weibull, Fréchet, Pareto, Rayleigh, or generalized Pareto variable, or `None` for a variable without one (see [Threshold](#threshold)) |
| `constraints` | No | `list[dict]` | Linear or nonlinear constraints on functions of the stochastic variables (see [Constraints on Stochastic Variables](#constraints-on-stochastic-variables)) |

Rules:

- All lists must have the same length `n` (`name`, `type`, `mean`, and `std` or `cv`).
- Variable order in `name` must match `X` unpacking in `LSF`.
- If neither `cor_list` nor `cor` is provided, Brinkpy assumes zero correlation between all variables.
- `cor_list` references variable names from `name`.
- `cor`, when used, should be an `n x n` correlation matrix in the same variable order as `name`.
- Use either `cor_list` or `cor` to define correlation inputs.
- If defined, `lb`, `ub`, and `truncated` must each have length `n`. `keep_feasible` is either a single `bool` or a list of `bool` values of length `n`. Any other value, such as the string `"False"`, stops the run with an error before it starts.
- You can set individual bounds to `-np.inf` and `np.inf` to indicate no lower/upper bound for that variable.
- `lb[i]` must be less than `ub[i]`. If they are equal, the run stops with a message asking you to correct the bounds or to define the variable in `DeterministicVariables` instead (see [`DeterministicVariables` Keys](#deterministicvariables-keys)).
- If `lb`, `ub`, `keep_feasible`, and/or `truncated` are omitted, defaults are used: no bounds, `keep_feasible=False`, and `truncated=False` for all variables.
- Bounds and truncation have different effects. See [Bounds and Truncation](#bounds-and-truncation).
- `constraints`, when provided, is a list of constraint dictionaries. See [Constraints on Stochastic Variables](#constraints-on-stochastic-variables).

### Bounds and Truncation

Setting `lb` and `ub` does not by itself change a variable's distribution. Whether it does depends on `truncated`:

| | `truncated[i] = False` (default) | `truncated[i] = True` |
|---|---|---|
| Distribution | Unchanged. Values outside `[lb[i], ub[i]]` keep their probability. | Replaced by the truncated distribution: values outside `[lb[i], ub[i]]` have zero probability, and the density inside is scaled up so the total probability is still 1. |
| FORM, Inverse FORM, and `design` | The search for the design point is restricted to `[lb[i], ub[i]]`. The bounds are passed as constraints to SciPy's `minimize`. | The bounds are still passed as constraints, and the search uses the truncated distribution. |
| Monte Carlo | Samples are drawn from the full distribution. Samples outside the bounds are reported in `%_oob` and removed when the profile option `mc_remove_oob` is `true`. The probability of failure is then the probability given the variables are within the bounds. With importance sampling, whose samples lie near the failure region, Brinkpy divides by the probability of being within the bounds, estimated from samples of the full distribution without calling the limit state function, and a note reports it. | Samples are drawn from the truncated distribution, so none fall outside the bounds. |

SORM uses the design point found by FORM, so the bounds affect SORM results in the same way.

With `truncated[i] = True`, the values that define the distribution (`mean` and `std`, or `param1` to `param4`) describe it before truncation. Brinkpy then truncates it to `[lb[i], ub[i]]`, so the variable has a different mean and standard deviation. The results keep the values entered, so they can be related to the problem file:

- The stochastic variables tables list the entered `mean`, `std`, and parameters, with `truncated` set to `True` (see [Stochastic Variables Definition](results-tables.md#stochastic-variables-definition)).
- The plots of the probability density functions show the truncated density, and their subtitle gives the entered parameters followed by `[Un-Truncated Parameters]`.
- The Monte Carlo statistics describe the samples, so for a truncated variable they show the mean and standard deviation after truncation.

Correlations (`cor` or `cor_list`) refer to the variables after truncation.

Bounds without truncation are useful to keep the design point inside values that make physical sense without changing the probability model. On the way to the design point, the search may still try points outside the bounds unless `keep_feasible` is `True` (see [Keeping the Search Inside the Bounds](#keeping-the-search-inside-the-bounds)).

!!! warning "When the design point lies on a bound"
    With `truncated[i] = False`, the bounds restrict only where FORM and Inverse FORM search. If the design point ends up on a bound, the result describes the constrained search, not the full distribution, so the reliability index (from FORM or SORM) or the design point (from Inverse FORM) may not reflect the actual probability of failure. Brinkpy reports this in a note that lists each active bound, whether it is the lower or upper bound, and about how much it affects the result. The same values appear in the `bnds_mult` column of the results (see [Lagrange Multipliers for Bounds and Constraints](results-tables.md#lagrange-multipliers-for-bounds-and-constraints)). When a bound is active, decide whether values of the variable outside the bounds are physically possible:

    - If they are not, set `truncated[i] = True` so the distribution itself excludes them.
    - If they are, widen or remove the bounds.

For distributions that require `lb` and `ub` (beta, triangular, and uniform when defined by its bounds), the bounds are the limits of the distribution itself, so truncation does not change it.

#### Keeping the Search Inside the Bounds

By default, the optimizer may try points outside `[lb[i], ub[i]]` while it searches for the design point. Only the design point it returns is guaranteed to be inside the bounds. Most limit state functions can be evaluated at those points, so this does no harm. When the limit state function cannot be evaluated outside the bounds, for example when a negative value would go inside a square root or logarithm, set `keep_feasible[i] = True` so that every point the optimizer tries stays inside the bounds.

`keep_feasible` and `truncated` answer different questions, and one does not imply the other:

| | `truncated[i] = True` | `keep_feasible[i] = True` |
|---|---|---|
| What it changes | The probability model | Only the points the optimizer tries on the way to the design point |
| Distribution of the variable | Values outside the bounds have zero probability | Unchanged |
| Monte Carlo and importance sampling | Sample from the truncated distribution | Not affected |
| Results of FORM, SORM, and Inverse FORM | Can change, because the distribution changes | Unchanged |
| When to set it | Values outside the bounds are physically impossible | Values outside the bounds are possible, but the limit state function cannot be evaluated there |

When `truncated[i]` is `True`, `keep_feasible[i]` has no effect, because the truncated distribution already keeps every point the optimizer tries inside the bounds. Brinkpy starts the search at a point inside the bounds, so the starting point needs no change. Keeping every point inside the bounds can slow the search. `keep_feasible` is used only by the optimizer for smooth functions, so it has no effect when `LSFisSmooth` is `False` (see [Smooth and Non-Smooth Functions](#smooth-and-non-smooth-functions)).

### Threshold

Some variables can't fall below a threshold, for example a fatigue life or a strength with a guaranteed minimum. The lognormal, exponential, gamma, Weibull, Fréchet, Pareto, Rayleigh, and generalized Pareto distributions start at 0, and the `threshold` key moves that start to a value of your choice. This gives the three-parameter Weibull distribution and the shifted lognormal, gamma, exponential, and Rayleigh distributions:

```python
"StochasticVariables": {
    "name": ["N", "S"],
    "type": ["weibull", "lognormal"],
    "mean": [120000, 350],
    "std": [40000, 30],
    "threshold": [20000, 250],
},
```

- `mean` and `std` (or `cv`) are the moments of the variable itself, threshold included. Brinkpy subtracts the threshold from the mean to find the parameters of the distribution, and uses the standard deviation as it is, because a shift doesn't change it.
- With natural parameters, `param1` and `param2` describe the distribution before the shift, as on the reference pages linked under [Supported Statistical Distributions](#supported-statistical-distributions), and `threshold` moves it.
- The mean must be above the threshold, and `lb` can't be below it. Without `lb`, the range starts at the threshold.
- A Pareto distribution starts at `xm` rather than at 0, so with a threshold its range starts at the threshold plus `xm`.
- Use `None` for a variable without a threshold. The normal and Gumbel distributions are placed by their mean or `param1`, and the beta, triangular, and uniform distributions by `lb` and `ub`, so they don't take one.
- The results report it in a `threshold` column of the stochastic variables table, which appears only when the problem uses the `threshold` key.

Statistics texts often call this value the location parameter, the name SciPy uses (`loc`). Brinkpy calls it the threshold because the distributions table above already uses "location" for `param1` of the normal and Gumbel distributions.

### Constraints on Stochastic Variables

Bounds limit each variable on its own. Constraints limit functions of several variables, for example a ratio between two dimensions. In [`CorrodedPipeRemainingLife.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CorrodedPipeRemainingLife.py), the ratio of the defect depth to the wall thickness, `d / t`, must stay below 0.8, the range where the failure pressure model of the limit state function applies. The function `depth_ratio` returns the ratio (see [Stochastic Variable Constraints Example](design/stochastic-constraints.md)):

```python
"StochasticVariables": {
    # ...
    "constraints": [
        {"fun": depth_ratio, "lb": [0.0], "ub": [0.8], "jac": depth_ratio_jacobian, "hess": depth_ratio_hessian},
    ],
},
```

Each constraint is a dictionary. Brinkpy builds SciPy's [`NonlinearConstraint`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.NonlinearConstraint.html) from a dictionary with `fun`, or [`LinearConstraint`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.LinearConstraint.html) from one with `A`, and its keys follow the arguments of those classes. The one difference is that the functions also receive the deterministic variables `D`. This is not the dictionary form that SciPy's `minimize` accepts for its COBYLA and SLSQP methods, with `type` and `fun` keys, which Brinkpy doesn't use.

A nonlinear constraint uses these keys:

| Key | Required | Meaning |
|---|---|---|
| `fun` | Yes | Constraint function `fun(X, D)`, with `X` the stochastic variables in the order of `name` and `D` the deterministic variables, as in the limit state function. It returns one value per output. Define it with `def` in the problem file (see [Module Self-Containment](#module-self-containment)). |
| `lb`, `ub` | At least one | Lists with the lower and upper limit of each output. A missing `lb` means no lower limits (`-np.inf`) and a missing `ub` means no upper limits (`np.inf`). Inside a list, use `-np.inf` or `np.inf` for an output with no limit on that side, and the same value in `lb` and `ub` for an equality. |
| `jac` | No | Function `jac(X, D)` that returns the gradient of each output with respect to `X`, one row per output. Without it, SciPy approximates the gradient with finite differences. |
| `hess` | No | Function `hess(X, v, D)` that returns the Hessian with respect to `X` of `np.dot(fun(X, D), v)`, the sum of the outputs weighted by `v`, as an `n x n` matrix, with `n` the number of stochastic variables. `v` is an array with one weight per output, chosen by SciPy during the search, also when there is a single output. With a single output, return `v[0]` times the Hessian of that output, or `v` times it, as in the [short column example](design/design-constraints.md). Without `hess`, SciPy approximates the Hessian with a quasi-Newton (BFGS) update. This follows SciPy's [`NonlinearConstraint`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.NonlinearConstraint.html). |
| `keep_feasible` | No | Whether the optimizer must keep every iterate inside the limits, either one `bool` for all outputs or a list with one `bool` per output. Values for outputs that are equalities are ignored. The default is `False`. See the warning below. |

A linear constraint limits weighted sums of the stochastic variables, such as `x1 - 2 × x2 >= 0`. It uses these keys:

| Key | Required | Meaning |
|---|---|---|
| `A` | Yes | Matrix with one row per output and one column per stochastic variable. The outputs are `A @ X`. |
| `lb`, `ub` | At least one | Same as for a nonlinear constraint. |
| `keep_feasible` | No | Same as for a nonlinear constraint, with one value per row of `A` when it is a list. |

Both kinds of constraint are written in terms of the stochastic variables in real space. FORM and Inverse FORM search in standard normal space, so Brinkpy transforms each point of the search to real space before it evaluates the constraints. That transformation is nonlinear for non-normal variables, so a linear constraint is in general not linear in standard normal space. Brinkpy therefore passes it to SciPy as a nonlinear constraint, with `fun` returning `A @ X` and `jac` returning `A`. To limit a single variable, use the variable's `lb` and `ub` instead (see [Bounds and Truncation](#bounds-and-truncation)).

A constraint can have several outputs, with one entry per output in `lb` and `ub`: a nonlinear constraint function returns one value per output, and a linear constraint has one row of `A` per output. The results number the outputs from 1, in the order of `lb` and `ub`. A linear constraint is named `linear_k` in the results, where k is its position in the `constraints` list, starting at 1.

When `jac` or `hess` is provided, Brinkpy checks it against finite differences before the analysis and reports the number of function calls in a note (see [Derivative Checking](../profiles/profile-reference.md#derivative-checking)).

Constraints affect each method as follows:

| Method | Effect |
|---|---|
| FORM, Inverse FORM, and `design` | The search for the design point is restricted to the points that satisfy the constraints. The distributions are unchanged. |
| SORM | Uses the design point found by FORM, so the constraints affect SORM results in the same way. |
| Monte Carlo | Samples are drawn from the full distributions. When the profile option `mc_remove_oob` is `true`, samples that violate a constraint are removed from the statistics and counted in `%_removed`, and a note reports the share removed by each constraint. The probability of failure is then the probability given the constraints are satisfied, with importance sampling too (see [Bounds and Truncation](#bounds-and-truncation)). |

The results include a table of the constraint values at the design point (see [Stochastic Variables Constraints](results-tables.md#stochastic-variables-constraints)).

!!! warning "When the design point lies on a constraint limit"
    As with bounds, if the design point ends up on a constraint limit, the result describes the constrained search, not the full distribution. Brinkpy reports this in a note that lists each active limit, whether it is the lower or upper limit, and about how much it affects the result, in the units of the constraint's output (see [Lagrange Multipliers for Bounds and Constraints](results-tables.md#lagrange-multipliers-for-bounds-and-constraints)). Equalities are not listed. Decide whether values beyond the limit are physically possible, and if they are, widen the limit.

!!! warning "Setting `keep_feasible` to `True`"
    With `keep_feasible` set to `True`, the starting point of the search must already satisfy the constraint, or SciPy stops with an error and the run fails. Every step of the search must then stay inside the limits, which can slow the search or stop it short of a solution that lies on a limit. Set it to `True` only when the problem's functions cannot be evaluated outside the limits, for example when a value inside a square root or logarithm would become negative. `keep_feasible` has no effect on equalities, and no effect when the function is not smooth (see [Smooth and Non-Smooth Functions](#smooth-and-non-smooth-functions)).

## Supported Statistical Distributions

The table below lists all supported `StochasticVariables.type` values with their `scipy.stats` equivalents and natural parameters. Reference links to Wikipedia, or to the NIST handbook for the two Gumbel distributions, and to the SciPy documentation are provided for each distribution.

For each stochastic variable, you can define the distribution either with:

- `mean` and `std` (or `mean` and `cv`), or
- `param1` and `param2` (natural distribution parameters shown below, when applicable).

Per-variable input rule:

- The four lists (`mean`, `std`, `param1`, `param2`) can all be present in the same problem.
- For each variable index `i`, use exactly one pair:
    - either `mean[i]` and `std[i]`, with `param1[i] = None` and `param2[i] = None`
    - or `param1[i]` and `param2[i]`, with `mean[i] = None` and `std[i] = None`
- This allows mixed entry modes across variables in one model (for example, one variable by moments and another by natural parameters).
- A generalized extreme value variable takes a third value in each mode: `skewness[i]` with `mean[i]` and `std[i]`, or `param3[i]` with `param1[i]` and `param2[i]` (see [Generalized Extreme Value Distribution](#generalized-extreme-value-distribution)).

Example pattern (`None` marks the unused pair for that variable):

```python
"StochasticVariables": {
        "name":   ["X1",    "X2",    "X3"],
        "type":   ["normal", "gumbelmax", "weibull"],
        "mean":   [10.0,     None,     None],
        "std":    [2.0,      None,     None],
        "param1": [None,     100.0,    20.0],
        "param2": [None,     15.0,     2.0],
}
```

For a packaged example that enters some variables by their natural parameters and others by their moments, see `HeterogeneousSoilHead.py` and its walkthrough, [Strongly Curved Limit State](analyze/strongly-curved-limit-state.md#problem-file-used).

| Brinkpy `type` | `scipy.stats` equivalent | `mean` | `std` | `param1` | `param2` | `lb`/`ub` |
|---|---|---|---|---|---|---|
| `normal` | `norm` | Yes | Yes | `μ` (mean) | `σ` (standard deviation) | Optional |
| `lognormal` | `lognorm` | Yes | Yes | `μ_ln` (mean of ln X) | `σ_ln` (standard deviation of ln X) | Optional |
| `gumbelmax` | `gumbel_r` | Yes | Yes | `μ` (location) | `β` (scale) | Optional |
| `gumbelmin` | `gumbel_l` | Yes | Yes | `μ` (location) | `β` (scale) | Optional |
| `exponential` | `expon` | Yes | `None` | `λ` (rate, 1/mean) | `None` | Optional |
| `gamma` | `gamma` | Yes | Yes | `θ` (scale) | `α` (shape) | Optional |
| `weibull` | `weibull_min` | Yes | Yes | `λ` (scale) | `κ` (shape) | Optional |
| `beta` | `beta` | Yes | Yes | `α` (shape) | `β` (shape) | Required |
| `triangular` | `triang` | Yes | `None` | `Mo` (mode, in the units of the variable) | `None` | Required |
| `uniform` | `uniform` | Yes | Yes | `None` | `None` | `*` |
| `frechet` | `invweibull` | Yes | Yes | `s` (scale) | `α` (shape) | Optional |
| `pareto` | `pareto` | Yes | Yes | `xm` (scale, the minimum value) | `α` (shape) | Optional |
| `rayleigh` | `rayleigh` | Yes | `None` | `σ` (scale) | `None` | Optional |
| `genpareto` | `genpareto` | Yes | Yes | `σ` (scale) | `ξ` (shape, of any sign) | Optional |
| `genextreme` | `genextreme` | Yes, with `skewness` | Yes | `μ` (location) | `σ` (scale), with `ξ` (shape) as `param3` | Optional |

The `mean` and `std` columns apply to a variable defined by its moments, where Yes means the value is required (`cv` can replace `std`). The `param1` and `param2` columns apply to one defined by its natural parameters, and name each parameter. In all four columns, `None` marks a value the distribution does not take: set it to `None`, or Brinkpy stops with an error. The exponential and Rayleigh distributions are defined by a single value, their `mean` or `param1`, and the triangular distribution by a single value together with its bounds `lb` and `ub`. So for these three, `std` (or `cv`) and `param2` are always `None`.

The lognormal, exponential, gamma, Weibull, Fréchet, Pareto, Rayleigh, and generalized Pareto distributions also take a `threshold`, which moves the start of their range (see [Threshold](#threshold)).

`*` A uniform distribution does not take `param1` and `param2`, so set both to `None`. Define it in one of two ways:

- By `mean` and `std`. Set `lb` and `ub` to `None`.
- By `lb` and `ub`, which are the lower and upper limits of the distribution. Set `mean` and `std` to `None`.

The generalized Pareto distribution is the only one whose shape `ξ` (`param2`) can be negative or zero. With `ξ < 0`, its range ends at `threshold + σ / (-ξ)`, and a `ub` above that is lowered to it. Defined by `mean` and `std`, it needs `std / (mean - threshold)` to be at least 0.577 (`1/√3`), or Brinkpy stops with an error. Below that, `ξ` would be less than −1, and the density would grow without bound at the upper end. Without a threshold, this means a coefficient of variation of at least 0.577. For a smaller one, give the threshold the distribution starts at.

The shape `α` of the Fréchet and Pareto distributions must be larger than 2, and the shape `ξ` of the generalized Pareto distribution lower than 0.5, or Brinkpy stops with an error. At those limits the variance becomes infinite, so the distribution has no standard deviation. This only concerns values entered as `param2`: a distribution defined by its `mean` and `std` always has a finite variance.

`param1` and `param2` are the parameters as the linked reference pages define them, which is the usual textbook definition. Brinkpy converts them to the arguments of the SciPy distribution, which do not always have the same meaning. For example, SciPy's `lognorm` takes `s = σ_ln` and `scale = exp(μ_ln)`, `expon` takes `scale = 1/λ`, and `triang` takes the mode as a fraction of the interval from `lb` to `ub`. Enter the parameters as in the table, not as SciPy's arguments. The beta distribution is the standard one stretched from [0, 1] to [`lb`, `ub`].

For correlated non-normal variables, Brinkpy uses an isoprobabilistic transformation (Nataf) to map variables into standard normal space during reliability computations.

Reference links:

- `normal`: [Wikipedia](https://en.wikipedia.org/wiki/Normal_distribution), [SciPy `norm`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.norm.html)
- `lognormal`: [Wikipedia](https://en.wikipedia.org/wiki/Log-normal_distribution), [SciPy `lognorm`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.lognorm.html)
- `gumbelmax`: [NIST handbook (maximum case)](https://www.itl.nist.gov/div898/handbook/eda/section3/eda366g.htm), [SciPy `gumbel_r`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gumbel_r.html)
- `gumbelmin`: [NIST handbook (minimum case)](https://www.itl.nist.gov/div898/handbook/eda/section3/eda366g.htm), [SciPy `gumbel_l`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gumbel_l.html)
- `exponential`: [Wikipedia](https://en.wikipedia.org/wiki/Exponential_distribution), [SciPy `expon`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.expon.html)
- `gamma`: [Wikipedia](https://en.wikipedia.org/wiki/Gamma_distribution), [SciPy `gamma`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gamma.html)
- `weibull`: [Wikipedia](https://en.wikipedia.org/wiki/Weibull_distribution), [SciPy `weibull_min`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.weibull_min.html)
- `beta`: [Wikipedia](https://en.wikipedia.org/wiki/Beta_distribution), [SciPy `beta`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.beta.html)
- `triangular`: [Wikipedia](https://en.wikipedia.org/wiki/Triangular_distribution), [SciPy `triang`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.triang.html)
- `uniform`: [Wikipedia](https://en.wikipedia.org/wiki/Continuous_uniform_distribution), [SciPy `uniform`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.uniform.html)
- `frechet`: [Wikipedia](https://en.wikipedia.org/wiki/Fr%C3%A9chet_distribution), [SciPy `invweibull`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.invweibull.html)
- `pareto`: [Wikipedia](https://en.wikipedia.org/wiki/Pareto_distribution), [SciPy `pareto`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pareto.html)
- `rayleigh`: [Wikipedia](https://en.wikipedia.org/wiki/Rayleigh_distribution), [SciPy `rayleigh`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.rayleigh.html)
- `genpareto`: [Wikipedia](https://en.wikipedia.org/wiki/Generalized_Pareto_distribution), [SciPy `genpareto`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.genpareto.html)
- `genextreme`: [Wikipedia](https://en.wikipedia.org/wiki/Generalized_extreme_value_distribution), [SciPy `genextreme`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.genextreme.html)

Type strings are case-insensitive: both lowercase (for example `"lognormal"`) and camelCase (for example `"gumbelMax"`) are accepted.

### Generalized Extreme Value Distribution

The generalized extreme value distribution describes the largest of many values, for example the annual maximum of a flood discharge, a wind speed, or a load. It needs a third value besides the two of the other distributions: the `skewness` with `mean` and `std` (or `cv`), or the shape `ξ` as `param3` with the location `param1` and the scale `param2`. Add a `skewness` or `param3` list to `StochasticVariables`, with `None` for the variables that don't use it. Giving both for the same variable, or neither, stops the run with an error.

```python
"StochasticVariables": {
        "name":     ["Q",          "W"],
        "type":     ["genextreme", "genextreme"],
        "mean":     [500.0,        None],
        "std":      [150.0,        None],
        "skewness": [2.0,          None],
        "param1":   [None,         30.0],
        "param2":   [None,         4.0],
        "param3":   [None,         -0.1],
}
```

The shape sets the tail:

- `ξ = 0` is the Gumbel distribution of maxima (`gumbelmax`), with a skewness of 1.1395.
- `ξ > 0`, a skewness above 1.1395, gives a heavier upper tail, and the range starts at `μ - σ/ξ`.
- `ξ < 0`, a skewness below 1.1395, gives a range that ends at `μ - σ/ξ`, which is above `μ`.

Many reliability texts present these three cases as separate distributions, the Type I, II, and III extreme value distributions. With `ξ > 0`, the generalized extreme value distribution is the same as a Fréchet (Type II) distribution with shape `α = 1/ξ`, scale `σ/ξ`, and a [threshold](#threshold) of `μ - σ/ξ`, so `frechet` with that threshold gives the same results. With `ξ < 0`, it is the reversed Weibull distribution, the Type III distribution of maxima, which has an upper limit. It is not the same as `weibull`, the Weibull distribution of minima, which has a lower limit and models weakest-link strength. Use `genextreme` for a maximum with an upper limit.

A reversed Weibull distribution given by its shape `κ`, scale `λ`, and upper limit `b`, as SciPy's `weibull_max` takes them (`c = κ`, `scale = λ`, `loc = b`), is the generalized extreme value distribution with `param1 = b - λ`, `param2 = λ/κ`, and `param3 = -1/κ`. This works for any shape, including `κ < 1`, where the density grows without bound at the upper limit. Defined by `mean`, `std`, and `skewness` instead, the distribution covers `κ ≥ 1`, because a skewness of at least −2 means `ξ ≥ −1`.

An `lb` or `ub` beyond the end of the range is moved to it. `ξ` must be lower than 0.5, where the variance becomes infinite, and the skewness at least −2, which corresponds to `ξ = −1`. A skewness of any size above that is accepted, because it gives a `ξ` below 1/3, where the skewness becomes infinite. `ξ` follows the sign convention of the linked Wikipedia page, where a positive `ξ` gives the heavier tail. SciPy's `genextreme` takes `c = -ξ`. The result files show the `skewness` and `param3` columns when the problem has a generalized extreme value variable (see [Results Tables Reference](results-tables.md#stochastic-variable-inputs-and-form-design-point-outputs)).

Many sources, including SciPy and much of the hydrology literature, write the shape with the opposite sign, so check the convention of a published fit before entering it. A heavy upper tail, the usual case for annual maxima, has `ξ > 0` in Brinkpy. For example, [Strupczewski et al. (2013)](https://doi.org/10.5194/hess-17-3111-2013) fit the 1951–2006 annual maximum flows of the Vistula River at Szczucin, Poland, with a location of 1260.02 m³/s, a scale of 671.39 m³/s, and a shape of −0.33 in the opposite convention. In Brinkpy this is `param1 = 1260.02`, `param2 = 671.39`, and `param3 = 0.33`, and the probability that the annual maximum exceeds 10,500 m³/s, the flow that overtops the levees, is 5.563 × 10⁻³, which the paper gives as 5 × 10⁻³. With `param3 = -0.33`, the range would end at 3,295 m³/s, and that probability would be 0.

## Plot Definition Keys (`LSFplot`, `RFADplot`, `ISplot`)

These blocks are optional for computation but needed for plot commands and richer diagnostics.

### `LSFplot`

`LSFplot` defines a 3D plot of the limit state function (LSF) over two stochastic variables on the x and y axes. It is used when running `brinkpy analyze -l` or `brinkpy simulate -l`. If the problem has no `LSFplot`, Brinkpy skips the plot and adds a note to the run's notes. The plot style (surface or contour) and whether the mean point and design point are shown are set in the profile (see [LSF Plot Options](../profiles/profile-reference.md#lsf-plot-options)). For a worked example, see [Limit State Function](plots/limit-state-function.md).

**Required and optional keys:**

| Key | Type | Required | Meaning |
|---|---|---|---|
| `x_var` | `str` | Yes | Stochastic variable name for x axis. |
| `x_lim` | `list[float]` | Yes | Plot window `[min, max]` for x axis. |
| `y_var` | `str` | Yes | Stochastic variable name for y axis. |
| `y_lim` | `list[float]` | Yes | Plot window `[min, max]` for y axis. |
| `x_func` | `callable` or omitted | No | Transformation function `lambda S, D: ...` for x axis. If omitted, x axis displays `x_var` directly. |
| `y_func` | `callable` or omitted | No | Transformation function `lambda S, D: ...` for y axis. If omitted, y axis displays `y_var` directly. |
| `x_label` | `str` or omitted | No | Custom label for the x axis, which can include math symbols (see [Axis Labels](#axis-labels)). If omitted, defaults to the variable name. |
| `y_label` | `str` or omitted | No | Custom label for the y axis, which can include math symbols (see [Axis Labels](#axis-labels)). If omitted, defaults to the variable name. |
| `z_var` | `str` | No | Stochastic variable for the z axis. If omitted, the z axis shows the limit state function value (see below). |

**The z axis:**

- If `z_var` is omitted, the z axis shows the value of the limit state function, `g`.
- If `z_var` is defined, the z axis shows that variable. For each `(x, y)` point, Brinkpy finds the value of `z_var` that makes `g = 0`, so the plot shows the limit state surface. No `z_lim` is needed.

**Transformation function signature:**

- `x_func(S, D)` and `y_func(S, D)` receive:
  - `S`: array of stochastic variable values in the order defined in `StochasticVariables.name`.
  - `D`: array of deterministic variable values in the order defined in `DeterministicVariables.name`.
- Return a scalar value or array to be plotted.
- Typical use: combine multiple variables (e.g., `lambda S, D: S[0] * S[1]` for resistance as product) or apply scaling/Log transforms.

**Example from [`BeamPlasticMoment.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/BeamPlasticMoment.py):**

```python
"LSFplot": {
    "x_var": "Y",
    "x_lim": [30.0, 50.0],
    "x_func": lambda S, D: S[0] * S[1],      # Resistance: product of Y and Z
    "x_label": "Resistance: Y*Z",
    "y_var": "M",
    "y_lim": [800, 1800],
    "y_func": lambda S, D: S[2],              # Load: just M
    "y_label": "Load: M",
}
```

Here, stochastic variables are indexed as `S[0]` for Y, `S[1]` for Z, and `S[2]` for M (in `StochasticVariables.name` order). Because `z_var` is omitted, the z axis shows the limit state function value, and failure occurs where `g ≤ 0`, that is, where resistance ≤ load.

### `RFADplot`

`RFADplot` defines the axes of a Reliability-based Failure Assessment Diagram (RFAD). Brinkpy sweeps the `x_param` of `x_var` across `x_lim` and the `y_param` of `y_var` across `y_lim`, computing the reliability index, probability of failure, and alpha vectors for each combination to produce an iso-reliability contour map. Run with `brinkpy analyze -r`. If the problem has no `RFADplot`, Brinkpy skips the plot and adds a note to the run's notes.

**Required and optional keys:**

| Key | Type | Required | Meaning |
|---|---|---|---|
| `x_var` | `str` | Yes | Stochastic variable whose parameter is swept along the x axis. |
| `x_param` | `str` | Yes | Parameter to sweep: `"mean"`, `"std"`, `"param1"`, or `"param2"`. |
| `x_lim` | `list[float]` | Yes | Sweep range `[min, max]` for the x parameter. |
| `y_var` | `str` | Yes | Stochastic variable whose parameter is swept along the y axis. |
| `y_param` | `str` | Yes | Parameter to sweep: `"mean"`, `"std"`, `"param1"`, or `"param2"`. |
| `y_lim` | `list[float]` | Yes | Sweep range `[min, max]` for the y parameter. |
| `x_func` | `callable` or omitted | No | Transformation `lambda S, D: ...` mapping the swept stochastic values to the plotted x quantity. If omitted, the swept parameter value is plotted directly. |
| `y_func` | `callable` or omitted | No | Transformation `lambda S, D: ...` mapping the swept stochastic values to the plotted y quantity. If omitted, the swept parameter value is plotted directly. |
| `x_label` | `str` or omitted | No | Custom label for the x axis, which can include math symbols (see [Axis Labels](#axis-labels)). If omitted, defaults to the variable name. |
| `y_label` | `str` or omitted | No | Custom label for the y axis, which can include math symbols (see [Axis Labels](#axis-labels)). If omitted, defaults to the variable name. |

`x_func` and `y_func` follow the same signature as in `LSFplot`: they receive `S` (stochastic variable values array in `StochasticVariables.name` order) and `D` (deterministic variable values array) and return the quantity to plot.

**Example from `BeamPlasticMoment.py`:**

```python
"RFADplot": {
    "x_var": "Y",
    "x_param": "mean",
    "x_lim": [10.0, 70.0],
    "x_func": lambda S, D: S[0] * S[1],           # Resistance: μ(Y) * μ(Z)
    "x_label": "Resistance: \\mu(Y)*\\mu(Z)",
    "y_var": "M",
    "y_param": "mean",
    "y_lim": [500.0, 1500.0],
    "y_func": lambda S, D: S[2],                   # Load: μ(M)
    "y_label": "Load: \\mu(M)",
}
```

Here `S[0]` is Y, `S[1]` is Z, and `S[2]` is M. As Brinkpy sweeps `mean(Y)` and `mean(M)`, `x_func` converts the current Y mean into ` μ(Y)·μ(Z)` (resistance) and `y_func` passes `mean(M)` through as the load axis. The RFAD plots are included in the PDF result file. For a worked example, see [Failure Assessment Diagram](plots/rfad.md).

### Axis Labels

The `x_label` and `y_label` of `LSFplot` and `RFADplot` can include math symbols. Brinkpy shows a label in matplotlib's math mode, in bold, so a backslash command such as `\\mu` appears as μ. The RFAD example above shows `Resistance: \\mu(Y)*\\mu(Z)` as **Resistance: μ(Y)\*μ(Z)**. In a normal Python string, write two backslashes, as in `"\\mu"`. In a raw string, one is enough, as in `r"\mu"`.

Math mode drops ordinary spaces. To keep one, write a backslash followed by a space, for example `"Load:\\ \\mu(M)"`.

To format a label yourself, include `$` in it. Brinkpy then shows the label exactly as written, and only the parts between `$` signs are math, for example `"Load (kN): $\\mu(M)$"`. For the symbols and commands available, see matplotlib's [Writing mathematical expressions](https://matplotlib.org/stable/users/explain/text/mathtext.html).

### `ISplot`

`ISplot` defines the axis variables and plot extents used for importance sampling (IS) proposal diagnostics when running `brinkpy simulate -i` or `brinkpy analyze -i` (in `analyze`, `-i` automatically enables Monte Carlo). With `is_method: mcmc`, it also sets the axes of the **MCMC: Samples by Chain** figures, which show the samples of each chain in a different color. If the problem has no `ISplot`, importance sampling still runs, and Brinkpy skips these figures and adds a note to the run's notes.

| Key | Required if `ISplot` exists | Meaning |
|---|---|---|
| `x_var` | Yes | Stochastic variable name used on the x axis for IS proposal diagnostics |
| `x_lim` | No | Plot range `[min, max]` for the x axis |
| `y_var` | Yes | Stochastic variable name used on the y axis for IS proposal diagnostics |
| `y_lim` | No | Plot range `[min, max]` for the y axis |

If `x_lim` and `y_lim` are omitted, the axis limits are set automatically to show all sampled points. If they are defined, they set the initial plot range, and Brinkpy expands it automatically when sampled points fall outside it.

## Module Self-Containment

Problem modules may define additional variables, arrays, dictionaries, helper functions, and preprocessing logic beyond the required contracts such as `LimitStateFunction` and (for design runs) `DesignObjectiveFunction`.

The limit state function, the design objective function, and the `fun` of each nonlinear constraint must be functions defined with `def` at the top level of the problem module. A lambda, a function imported from another module, or a function defined inside another function stops the run with an error. The plot functions `x_func`, `y_func`, and `z_func` can be lambdas.

All data structures and helper logic used by the problem must be defined inside the same problem module (`*.py`). External data files are not supported for problem execution. A problem module also can't run external programs, read or write files, or connect to the network.

A problem module can import only these modules and their submodules:

| Group | Modules |
|---|---|
| NumPy and automatic differentiation | `numpy`, `autograd` |
| SciPy | `scipy.stats`, `scipy.optimize`, `scipy.special`, `scipy.linalg`, `scipy.integrate`, `scipy.interpolate`, `scipy.sparse`, `scipy.fft` |
| Python standard library | `math`, `cmath`, `statistics`, `fractions`, `decimal`, `numbers`, `itertools`, `functools`, `operator`, `collections`, `bisect`, `heapq`, `copy`, `enum`, `typing`, `dataclasses` |

Import SciPy through its submodules, for example `from scipy.stats import norm`, `import scipy.stats as st`, or `from scipy import stats`. `import scipy` on its own is not allowed.

Functions that read or write files, such as `numpy.loadtxt` and `numpy.save`, are blocked, even in allowed modules.

## Submission Safety Validation

For platform safety, Brinkpy checks each problem module before running it and rejects it if it contains unsafe patterns. When a module is rejected, the error names what was rejected. Keep problem modules to plain numerical code: use f-strings, such as `f"{x:.3f}"`, rather than `str.format`, and don't use `eval`, `exec`, or `getattr`.

## Problem Size Limits

To keep runs responsive for everyone, the Brinkpy service accepts problems up to a given size. These limits are a choice about the computing time of each run on the server, not limits of the methods, which work with larger problems. The values may be raised over time.

| Limit | Value |
|---|---|
| Problem file size | 100 KB |
| Stochastic variables | 20 |
| Design variables | 10 |
| Components of a system | 8 |
| Failure events of a system (components of a series system, or cut sets) | 8 |

A problem above a limit is rejected before the run starts, with a message that names the limit. The two system limits apply to problems with several failure modes (see [Systems: Overview and Keys](systems/index.md)). Each component of a series system is a failure event, a parallel system is one failure event, and so is each cut set. The number of failure events is limited because the system probability of failure sums one term for each combination of failure events: 255 terms for 8 events, 1,023 for 10.

## Common Authoring Pitfalls

- Variable order mismatch between `StochasticVariables.name` and `X` unpacking in `LSF`.
- Returning scalar `g` for vectorized inputs when an array is expected.
- Setting derivative flags to `True` but returning `[]` for the derivatives.
- Returning derivatives, `L`, or `R` while the matching flag is `False`. Brinkpy ignores them and reports it in a note, so set the flag to `True` to use them, or return `[]`.
- Computing `gg` or `gh` in a vectorized call, which Brinkpy never uses.
- Setting `LSFisParallelizable` to `True` for a function that changes global values that later calls read.
- Setting a flag to a string such as `"False"`. Flags must be `True` or `False`, and any other value stops the run with an error.
- Returning only `g, gg, gh` instead of the full `g, gg, gh, L, R` contract.
- Defining `cor_list` pairs with variable names not present in `name`.
- Defining a `cor` matrix with the wrong size or variable order.
- Forgetting `DesignProblem` when running `brinkpy design ...`.
