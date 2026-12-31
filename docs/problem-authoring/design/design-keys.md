---
title: "DesignProblem Keys Reference"
description: "A reference of the DesignProblem keys of a Brinkpy design problem: the target reliability, design variables, design objective function, and design constraints."
---

# `DesignProblem` Keys Reference

This page documents the design-specific dictionary keys, which a design problem uses in addition to the common problem keys described in [Problem Definition](../index.md). The Required column of each table shows which keys must be defined.

## Core `DesignProblem` Keys

| Key | Required | Type | Meaning |
|---|---|---|---|
| `TargetBeta` | Exactly one of `TargetBeta` / `TargetPf` | `float` | Target reliability index (β), a positive number |
| `TargetPf` | Exactly one of `TargetBeta` / `TargetPf` | `float` | Target probability of failure, between 0 and 0.5 |
| `fractiles` | Optional (both design types) | `list[float]` | Fractile level for each stochastic variable, between 0 and 1, used to compute characteristic values and partial factors |
| `cases` | Optional (both design types) | `dict` | Named design scenarios overriding base stochastic definitions |

`TargetBeta` and `TargetPf` apply to both Inverse FORM and objective optimization. Giving both stops the run with an error.

When `fractiles` is provided, the results also include the characteristic values and partial factors. Without it, a calibration still finds the design point, and the Excel file notes that the partial factors were not calculated. In objective optimization, calibrating partial factors is not the main goal, so `fractiles` is usually left out.

A fractile p gives the characteristic value x_k of a variable, the value with P(X ≤ x_k) = p. For example, 0.05 gives the value a strength falls below with a probability of 5%, and 0.95 the value a load stays below with a probability of 95%. Fractile is the term of ISO 2394 and the Eurocodes (EN 1990). Other texts call the same value a quantile, or a percentile when it is written in percent (the 95th percentile for 0.95), and some codes speak of an exclusion limit, such as the 5% exclusion limit of a strength.

`cases` is not limited to Inverse FORM. It can be used in both Inverse FORM and objective optimization runs.
If `cases` is omitted, Brinkpy builds a `default` case from the top-level `StochasticVariables` definition.

## Additional Keys For Objective Optimization

When `DesignProblem` defines a `DesignObjectiveFunction`, Brinkpy runs objective optimization (as in [`MemberDesignDeadLive.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/MemberDesignDeadLive.py)), and `DesignProblem` also takes the keys below, in addition to the [core keys](#core-designproblem-keys). Without `DesignObjectiveFunction`, the design is a calibration, and any of the other keys below stops the run with an error. The Required column shows which keys must be defined. Keys that start with `DOF` refer to the design objective function (DOF).

| Key | Required | Type | Meaning |
|---|---|---|---|
| `DesignObjectiveFunction` | Yes | callable | Objective function that the design optimizer minimizes (see [Design Objective Function Contract](#design-objective-function-contract)). Define it with `def` in the problem file (see [Module Self-Containment](../index.md#module-self-containment)). |
| `DOFisVectorized` | Yes | `bool` | Whether objective can process vectorized design inputs (see [Design Objective Function Contract](#design-objective-function-contract)). |
| `DOFisSmooth` | Yes | `bool` | Whether the design objective function is smooth. Selects the optimizer for objective optimization (see [Smooth and Non-Smooth Functions](../index.md#smooth-and-non-smooth-functions)). |
| `DOFreturnsGradient` | Yes | `bool` | If `True`, objective must return gradient in single-point mode (see [DOF Derivative Return Modes](#dof-derivative-return-modes)). |
| `DOFreturnsHessian` | Yes | `bool` | If `True`, objective must return Hessian in single-point mode (see [DOF Derivative Return Modes](#dof-derivative-return-modes)). |
| `DesignVariables` | Yes | `list[str]` | Names of deterministic design variables to optimize. |
| `InitialGuess` | Yes | `list[float]` | Starting point for optimization. The profile option `design_random_start` sets whether Brinkpy starts exactly there (see [Design Optimization Settings](../../profiles/profile-reference.md#design-optimization-settings)). |
| `lb` | No | `list[float]` | Lower bounds for design variables. If it is missing, the design variables have no lower bounds (`-np.inf`). |
| `ub` | No | `list[float]` | Upper bounds for design variables. If it is missing, the design variables have no upper bounds (`np.inf`). |
| `keep_feasible` | No | `bool` or `list[bool]` | Whether the optimizer must keep every point it tries inside `[lb, ub]`, either one `bool` for all design variables or a list with one `bool` per design variable. Any other value stops the run with an error. The default is `False`. |
| `DesignConstraints` | No | `list[dict]` | Constraints on functions of the design variables (see [Design Constraints](#design-constraints)). |

`DesignVariables` must be selected from `DeterministicVariables.name`.

`lb[i]` must be less than `ub[i]`. If they are equal, the run stops with a message asking you to correct the bounds or to remove the variable from `DesignVariables`, so that it keeps its value in `DeterministicVariables`.

`InitialGuess` must lie within `lb` and `ub`. If it does not satisfy `DesignConstraints`, Brinkpy first moves it to a nearby point that does, and starts the optimization from there.

Set `keep_feasible` to `True` for a design variable when the design objective function or the limit state function cannot be evaluated outside its bounds, for example a thickness that must stay positive. It does not change the optimal design, only the points the optimizer tries on the way there, and it can slow the search. It has no effect when `DOFisSmooth` is `False`. The same option for stochastic variables is described in [Keeping the Search Inside the Bounds](../index.md#keeping-the-search-inside-the-bounds).

When the optimum lies on a bound of a design variable, a note lists each active bound and about how much relaxing it would reduce the design objective function. The same values appear in the `bnds_mult` column of the results (see [Lagrange Multipliers for Bounds and Constraints](../results-tables.md#lagrange-multipliers-for-bounds-and-constraints)).

!!! note "RBDO modeling assumption"
    In Brinkpy's objective-optimization workflow, the optimized variables are assumed to be deterministic design variables, not stochastic variables. This is the standard RBDO formulation: the optimizer chooses deterministic design values, and reliability is then evaluated with respect to the stochastic variables. To model a design parameter that is also random, write the random variable as the design variable times a normalized random variable (scale form), or plus one (shift form). See [Random Design Parameters Example](random-design-parameters.md#scale-or-shift) for when to use each and their limitations.

## Inverse FORM Pattern

Typical shape:

```python
"DesignProblem": {
    "TargetBeta": 2.0,
    "fractiles": [0.5, 0.5, 0.5],
    "cases": {
        "1": {
            "mean": [1.0, 0.01, 126.0],
            "cv": [0.10, 0.21, 0.26],
        }
    },
}
```

Rules:

- `fractiles` length must match the number of stochastic variables.
- A case replaces keys of the top-level `StochasticVariables`, such as `mean`, `std`, `cv` (coefficient of variation), or `type`. The keys a case leaves out keep their top-level values.
- A case can use only keys that the top-level `StochasticVariables` has. So a case gives `std` if the top level uses `std`, or `cv` if it uses `cv`.
- Cases do not need to list variable names. Each list in a case has one value per variable, in the order of `StochasticVariables.name`.
- If `cases` is not provided, a `default` case is created from `StochasticVariables`.

## Objective Optimization Pattern

Typical shape:

```python
"DesignProblem": {
    "DesignObjectiveFunction": DOF,
    "DOFisVectorized": True,
    "DOFisSmooth": True,
    "DOFreturnsGradient": True,
    "DOFreturnsHessian": True,
    "DesignVariables": ["z"],
    "InitialGuess": [1.0],
    "lb": [0.0],
    "ub": [np.inf],
    "TargetBeta": 3.8,
    "fractiles": [0.05, 0.5, 0.98],
}
```

Rules:

- `len(DesignVariables) == len(InitialGuess)`, and the same for `lb` and `ub` when given, and for `keep_feasible` when it is a list.
- Every entry in `DesignVariables` must appear in `DeterministicVariables.name`.
- Objective return contract must match `DOFreturnsGradient` and `DOFreturnsHessian` flags.
- Reliability target (`TargetBeta` or `TargetPf`) is still required because optimization is reliability-constrained.
- Keep naming and order consistent with how `D` is used in `LSF(X, D)`.
- `cases` can also be used here for multi-scenario optimization. If omitted, a `default` case is created from `StochasticVariables`.

## Design Objective Function Contract

!!! warning "Brinkpy always minimizes the objective function"
    Brinkpy searches for the design that makes `DesignObjectiveFunction` as **small** as possible, because it uses SciPy's [`minimize`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html) function. Write your objective so that a smaller value means a better design.

    To **maximize** a quantity, such as capacity or stiffness, return its negative. For example, return `-capacity` instead of `capacity`. If your function also returns derivatives, negate them too.

    The results report the value your function returns. If your function returned the negative of the capacity (`-capacity`), change the sign of the reported objective value to obtain the maximized capacity.

Your `DesignObjectiveFunction` must accept:

- `d`: the subset of deterministic-variable values being optimized
- `D`: the deterministic variables that are not design variables

Expected argument order:

- `d` follows the order of `DesignVariables`.
- `D` follows the order of `DeterministicVariables.name`, with the design variables removed.

This means `d` holds the values the optimizer changes, while `D` holds the remaining deterministic values, which stay fixed. This differs from `LSF(X, D)`, where `D` contains all deterministic variables, including the current values of the design variables.

Expected shape behavior:

- **`DOFisVectorized=True`:** the function must work on many points of `d` in one call. Brinkpy evaluates many points at once whenever it can.
    - `d` has shape `(n_design, n_points)`, one row per design variable in `DesignVariables` order.
    - `D` holds the remaining deterministic values in the order of `DeterministicVariables.name`, the same for all the points: an array with one value per remaining deterministic variable, a number when one remains, and an empty array when none remain. Unlike in the limit state function plot, `D` never has one column per point here.
    - Some steps still evaluate a single point, with `d` of shape `(n_design,)`. This is why the worked example below checks `d.ndim == 1`.
- **`DOFisVectorized=False`:** Brinkpy evaluates one point at a time. `d` has shape `(n_design,)`, and `D` is the same as above.

Read each design variable from its row of `d`, for example `d[0]` for the first one. This works for a single point and for a batch of points. Read the remaining deterministic variables by unpacking, as in `L, Do = D`, or `c = D` when one remains. See [Limit State Function Contract](../index.md#limit-state-function-contract) for the same rule for `X`, with links to NumPy's guides on indexing.

### Required return values

The function always returns three values, in this order: `return f, g, h`. Two flags tell Brinkpy which of them hold results. When a flag is `False`, return `[]` in place of the matching value:

| Value | Meaning | Return it when | Otherwise return |
|---|---|---|---|
| `f` | The design objective function value to be minimized. It has one value per point. | Always | |
| `g` | The gradient of `f` with respect to the design variables (see [Gradient](#gradient-g-definition)). | `DOFreturnsGradient` is `True` and `d` is a single point | `[]` |
| `h` | The Hessian of `f` with respect to the design variables (see [Hessian](#hessian-h-definition)). | `DOFreturnsHessian` is `True` and `d` is a single point | `[]` |

For example, a function without derivatives returns `f, [], []`.

Brinkpy never uses `g` or `h` from a vectorized call, where `d` holds many points, because derivatives for many points can use a lot of memory.

Before the run, Brinkpy checks the function at a single point and reports it in a note if it returns a derivative that its flag says it does not. The run continues and ignores that derivative.

### Gradient (`g`) definition

For a single point (`d.ndim == 1`):

- `g` is the derivative vector `df/dd_i` in the same order as `DesignVariables`.
- Shape should be `(n_design,)`.

For a vectorized call, return `[]`, as explained in [Required Return Values](#required-return-values).

### Hessian (`h`) definition

For a single point (`d.ndim == 1`):

- `h` is the matrix of second derivatives `d2f/(dd_i dd_j)`.
- Shape should be `(n_design, n_design)`.
- Keep symmetry when mathematically expected.

As with the gradient, return `[]` for a vectorized call.

## DOF Derivative Return Modes

Use the flags to match what your objective function returns:

| `DOFreturnsGradient` | `DOFreturnsHessian` | `DesignObjectiveFunction` expectation |
|---|---|---|
| `False` | `False` | Return `[]` for `g` and `h` |
| `True` | `False` | Return `g` for a single point and `[]` for `h` |
| `True` | `True` | Return `g` and `h` for a single point |

Brinkpy does not check for the combination of `DOFreturnsGradient=False` with `DOFreturnsHessian=True`. Whether it works depends on whether SciPy's `minimize` method accepts a Hessian without a gradient. In practice, if you can derive the Hessian analytically, the gradient is usually straightforward, so provide both.

Brinkpy checks a provided gradient or Hessian against finite differences before using it (see [Derivative Checking](../../profiles/profile-reference.md#derivative-checking)).

## Worked DOF Example (`MemberDesignDeadLive.py`)

In `MemberDesignDeadLive.py`, the only design variable is `z`, so:

- `DesignVariables = ["z"]`
- `d = [z]`
- `D` is empty, because `z` is the only deterministic variable and it is the design variable

The objective function is:

```python
def DOF(d, D):
    z = d
    f = z

    g = []
    h = []
    if d.ndim == 1:
        g = np.array([1.0])
        h = np.array([[0.0]])

    return f, g, h
```

For that example:

- `f = z`
- `df/dz = 1`
- `d2f/dz2 = 0`

So the valid single-point derivative returns are:

```python
g = np.array([1.0])
h = np.array([[0.0]])
```

The `if d.ndim == 1` check computes the derivatives only for a single point. Brinkpy never uses them from a vectorized call, so this keeps vectorized calls fast and light on memory.

See [Objective Optimization Example](optimization.md) for a worked example and checklist.

## Design Constraints

`DesignConstraints` limits functions of the design variables, for example a minimum ratio between two dimensions. It is a list of constraint dictionaries with the same keys as [Constraints on Stochastic Variables](../index.md#constraints-on-stochastic-variables), with two differences:

- The functions take the design variables: `fun(d, D)`, `jac(d, D)`, and `hess(d, v, D)`, with `d` and `D` as in the [Design Objective Function Contract](#design-objective-function-contract). The design variables are deterministic, so the constraints are evaluated directly, with no transformation.
- For a linear constraint, `A` has one column per design variable, and the outputs are `A @ d`. Design variables are in real space, so SciPy evaluates the constraint directly. The results and notes name it `linear_k`, where k is its position in the `DesignConstraints` list, starting at 1.

For example, a function that returns two outputs, `2 × z2 - z1 >= 0` and `z1 - 5 = 0`:

```python
"DesignConstraints": [
    {
        "fun": dsgn_constr,
        "lb": [0.0, 0.0],
        "ub": [np.inf, 0.0],
        "jac": dsgn_constr_jac,
    },
],
```

```python
def dsgn_constr(d, D):
    z1, z2 = d
    return np.array([2 * z2 - z1, z1 - 5.0])


def dsgn_constr_jac(d, D):
    return np.array([[-1.0, 2.0], [1.0, 0.0]])
```

When `jac` or `hess` is provided, Brinkpy checks it against finite differences before the optimization (see [Derivative Checking](../../profiles/profile-reference.md#derivative-checking)).

The results include a table of the constraint values at the optimum (see [Design Constraints Result](../results-tables.md#objective-optimization-design-constraints-result)). When the optimum lies on a limit, a note lists each active limit and about how much relaxing it would reduce the design objective function (see [Lagrange Multipliers for Bounds and Constraints](../results-tables.md#lagrange-multipliers-for-bounds-and-constraints)). Equalities are always active, so the note does not list them.

The warning about [setting `keep_feasible` to `True`](../index.md#constraints-on-stochastic-variables) also applies here, except that Brinkpy first moves an infeasible `InitialGuess` to a point that satisfies the constraints.

See [Design Constraints Example](design-constraints.md) for a worked example.

## Validation Checklist

1. `DesignProblem` exists when running `brinkpy design ...`.
2. Exactly one of `TargetBeta` or `TargetPf` is provided.
3. If `fractiles` is provided, it has one value between 0 and 1 for each stochastic variable. Without it, the results have no partial factors.
4. If `cases` are provided, each case uses only keys of the top-level `StochasticVariables`, with one value per variable in the order of `StochasticVariables.name`.
5. If `cases` are omitted, confirm the implicit `default` case from `StochasticVariables` is the intended scenario.
6. If analytic derivatives are advertised (`LSFreturnsGradient`/`LSFreturnsHessian`), `LSF` actually returns valid derivatives in single-point mode.
7. For objective optimization, `DesignObjectiveFunction` accepts `(d, D)`, with `d` in `DesignVariables` order and `D` holding the remaining deterministic variables in `DeterministicVariables.name` order.
8. For objective optimization, `DesignObjectiveFunction` and its derivative flags are consistent with the actual DOF return signature.
9. If analytic objective derivatives are advertised (`DOFreturnsGradient`/`DOFreturnsHessian`), the DOF returns them for a single point and `[]` otherwise. If a flag is `False`, the DOF returns `[]` for that derivative.
10. `InitialGuess` lies within `lb` and `ub`.
11. If `DesignConstraints` is provided, each function accepts `(d, D)` (`hess` accepts `(d, v, D)`), and `lb` and `ub` give one limit for each of its outputs.
