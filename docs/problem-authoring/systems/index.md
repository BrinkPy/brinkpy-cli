---
title: "Systems: Overview and Keys"
description: "Define a system with several failure modes in Brinkpy: the SystemProblem keys, series, parallel, and cut set logic, and how system reliability is computed."
---

# Systems: Overview and Keys

Many engineered systems can fail in more than one way. Each way of failing, called a failure mode, has its own limit state function, and the system fails when a given combination of these components fails: any one of them, all of them, or all the components of one group. Examples come from many fields: a pipeline can burst or leak, a slope can slide along different surfaces, a machine part can fail by fatigue or by wear, and a supply network fails when enough of its lines are cut. In structures, a beam can fail in bending or by deflecting too much, and a frame can collapse through several plastic mechanisms, as in the examples on these pages. This page describes how to define such a problem with the `SystemProblem` key and how Brinkpy computes its reliability.

A system problem uses the same variables, profiles, and commands as a problem with one limit state function. Only the definition of the limit state functions changes. Everything else on the [Problem Definition](../index.md) page applies.

## Why Not Combine the Components in One Function

The components can be combined into one limit state function, for example `g = numpy.minimum(g1, g2)` for a system that fails when either component fails. Monte Carlo simulation counts every failed sample, so it gives the right probability of failure with that function, and so does importance sampling with the `kde`, `mixture`, or `mcmc` proposals. FORM and SORM do not. They find one design point, so they describe only the mode around it and leave out the others. Importance sampling with `mpp_normal` centers on that one design point, so it misses the other modes too. Inverse FORM and design optimization reach the target for that one mode, not for the system.

If you use a combined function for simulation, write it with the element-wise `numpy.minimum()` and `numpy.maximum()`, not Python's `min()` and `max()`, which don't work on arrays. Set `LSFisSmooth` to `False`, because the function has kinks where the modes meet.

With `SystemProblem`, Brinkpy keeps the components apart. FORM and SORM analyze each component at its own design point, and Brinkpy combines the results into the probability of failure of the system, as described in [How Brinkpy Computes the System Reliability](#how-brinkpy-computes-the-system-reliability).

## Two Ways to Define the Components

### One Function for All Components

When the components share most of their calculations, one limit state function can return the value of every component. List the component names under `components`, in the order the function returns them, and put the function and its flags inside `SystemProblem`. [`AuBeck2.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/AuBeck2.py) ([Au and Beck, 1999](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 2) has two components:

```python
"SystemProblem": {
    "logic": "series",
    "components": ["g1", "g2"],
    "LimitStateFunction": LSF,
    "LSFisVectorized": True,
    "LSFisSmooth": True,
    "LSFisParallelizable": True,
    "LSFreturnsGradient": False,
    "LSFreturnsHessian": False,
    "LSFreturnsLandR": False,
},
```

```python
def LSF(X, D):
    T1, T2 = X
    c = D

    # Limit state of each component, in the order of "components"
    g1 = c - 1 - T2 + np.exp(-(T1**2) / 10) + (T1 / 5) ** 4
    g2 = (c**2) / 2 - T1 * T2
    g = [g1, g2]

    return g, [], [], [], []
```

The function returns one row per component in each of its outputs:

| Value | One point (`X` of shape `(n_var,)`) | Several points (`X` of shape `(n_var, n_samples)`) |
|---|---|---|
| `g` | `n_comp` values | `(n_comp, n_samples)` |
| `gg` (if `LSFreturnsGradient`) | `(n_comp, n_var)`, one gradient per component | `[]` |
| `gh` (if `LSFreturnsHessian`) | `(n_comp, n_var, n_var)`, one Hessian per component | `[]` |
| `L`, `R` (if `LSFreturnsLandR`) | `n_comp` values each | `(n_comp, n_samples)` each |

`n_comp` is the number of components. A list of the component values, as in `g = [g1, g2]`, has these shapes. The flags apply to every component of the function.

### A Separate Function for Each Component

When the components are computed separately, give each one its own function and flags. `components` is then a dictionary from each component name to its function and flags. [`RigidPlasticFrame.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/RigidPlasticFrame.py) ([Au and Beck, 1999](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 3) has three failure modes of a frame, and each function returns its gradient and Hessian:

```python
"SystemProblem": {
    "logic": "series",
    "components": {
        "mode1": {
            "LimitStateFunction": mode1,
            "LSFisVectorized": True,
            "LSFisSmooth": True,
            "LSFisParallelizable": True,
            "LSFreturnsGradient": True,
            "LSFreturnsHessian": True,
            "LSFreturnsLandR": False,
        },
        "mode2": {...},
        "mode3": {...},
    },
},
```

Each function follows the [Limit State Function Contract](../index.md#limit-state-function-contract) of a problem with one limit state function, and its flags can differ from those of the other components.

## `SystemProblem` Keys

| Key | Required | Type | Purpose |
|---|---|---|---|
| `logic` | Yes | `str` | How the components combine: `"series"`, `"parallel"`, or `"cut_sets"` (see [System Logic](#system-logic)) |
| `components` | Yes | `list` or `dict` | The component names in the order one function returns them (`list`), or each component name with its function and flags (`dict`) |
| `cut_sets` | When `logic` is `"cut_sets"` | `list` of `list` of `str` | The cut sets, each a list of component names |
| `LimitStateFunction` | With a `list` of components | callable | The function that returns the value of every component |
| `LSFisVectorized` | With a `list` of components | `bool` | Whether the function can process batched samples |
| `LSFisSmooth` | With a `list` of components | `bool` | Whether the function is smooth |
| `LSFisParallelizable` | No (default `False`) | `bool` | Whether simulations may evaluate the function at several samples at the same time |
| `LSFreturnsGradient` | With a `list` of components | `bool` | Whether the function returns the gradients `gg` |
| `LSFreturnsHessian` | With a `list` of components | `bool` | Whether the function returns the Hessians `gh` |
| `LSFreturnsLandR` | With a `list` of components | `bool` | Whether the function returns the loads `L` and resistances `R` |

The flags mean the same as for a problem with one limit state function (see [Top-Level Problem Keys](../index.md#top-level-problem-keys)). With a `dict` of components, each component's dictionary holds its `LimitStateFunction` and the same flags. Define each limit state function with `def` in the problem file (see [Module Self-Containment](../index.md#module-self-containment)).

A system problem must follow these rules:

- It has at least two components, and their names are unique.
- `LimitStateFunction` and its flags go inside `SystemProblem`, not at the top level of the problem. A problem has either a top-level limit state function or a `SystemProblem`.
- All components share `StochasticVariables` and `DeterministicVariables`, which keeps every component in one probability space. A component receives every variable and uses the ones it needs.
- `cut_sets` is given only with `"cut_sets"` logic. Each cut set lists names from `components`, and none is empty.

The plot keys (`LSFplot`, `RFADplot`, `ISplot`) and `DesignProblem` stay at the top level, as for a problem with one limit state function.

## System Logic

| `logic` | The system fails when | Example |
|---|---|---|
| `"series"` | Any component fails | A system that stops when any part fails, such as a beam that fails in bending or in deflection |
| `"parallel"` | Every component fails | Redundant parts, such as backup pumps or a structure with redundant load paths |
| `"cut_sets"` | Every component of at least one cut set fails | `"cut_sets": [["mode1", "mode3"], ["mode2"]]` |

Series and parallel systems are special cases of cut sets: a series system has one cut set per component, and a parallel system has one cut set with all components. A component that is in no cut set does not affect the system.

A system can have up to 8 components and 8 failure events, the components of a series system or the cut sets (see [Problem Size Limits](../index.md#problem-size-limits)).

## How Brinkpy Computes the System Reliability

- **FORM and SORM:** Brinkpy runs FORM, and SORM if requested, for each component. The correlation between two components comes from their sensitivity vectors at their design points, ρ = α₁ · α₂. Brinkpy then combines the components' probabilities of failure with the multivariate normal distribution, by inclusion and exclusion over the failure events: the components of a series system, or the cut sets.
- **Components that must fail together:** for a parallel system, and for each cut set with more than one component, Brinkpy finds the joint design point, the most probable point where all those components fail. It linearizes them there instead of at their own design points. If no point exists where they all fail, their joint probability of failure is 0, and a note says so. This joint probability is first order, also when SORM is requested.
- **Simulation:** Monte Carlo simulation and importance sampling evaluate every component at each sample and combine the values by the system logic: the minimum for a series system, the maximum for a parallel system, and the minimum over the cut sets of the maximum within each cut set.

Each component's notes are tagged with its name, for example `SORM (component 'g1'): ...`, so the Notes section shows which component a note is about.

### Importance Sampling at the Design Points

For a problem with one limit state function, the `mpp_normal` importance sampling proposal is a standard normal distribution centered at the design point that FORM finds. For a system, it is a mixture of standard normal distributions, one centered at each design point that leads to failure:

| `logic` | Centers of the mixture |
|---|---|
| `"series"` | The design point of each component |
| `"parallel"` | The joint design point of all the components |
| `"cut_sets"` | The design point of each cut set: its component's own for a cut set of one component, the joint design point of its components otherwise |

Each center is weighted by its probability of failure from FORM, or from SORM if the run includes SORM. A center whose probability of failure is 0, such as a group of components that can't fail together, is left out. If no center remains, the run stops with a message to use the `mcmc` method instead.

Building this proposal needs no calls to the limit state function beyond those of FORM, while the `kde`, `mixture`, and `mcmc` methods first search for failed samples to fit the proposal to. For a series system with both methods, see the [Simulate Example](simulate.md).

## What Runs on a System

| Command | For a system |
|---|---|
| `analyze` | FORM and SORM for each component, and the system probability of failure. With `-m`, Monte Carlo simulation of the system. |
| `simulate` | Monte Carlo simulation and importance sampling of the system. The `mpp_normal` proposal is a mixture of normal distributions centered on the design points of the components or of the cut sets (see [Importance Sampling at the Design Points](#importance-sampling-at-the-design-points) and the [Simulate Example](simulate.md)). |
| `design` with a design objective function | The system reliability index is the reliability constraint. It always uses the reliability index approach (RIA), because the performance measure approach (PMA) has no system form. |
| `design` without a design objective function (calibration) | Series systems only. Every component gets the same reliability index, chosen so that the system reaches the target, and the partial factors are given for each component (see the [Calibration Example](calibration.md)). |
| Plots | The limit state function plot and the failure assessment diagram show the system. The probability density function plots leave out the design point, since a system has none (see the [Plot Examples](plots.md)). |
