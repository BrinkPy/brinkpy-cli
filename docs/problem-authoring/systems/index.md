---
title: "Systems: Overview and Keys"
description: "How to define a Brinkpy system problem with several failure modes: the SystemProblem keys, series, parallel, and cut set logic, one function or separate functions, and how Brinkpy computes the system reliability."
---

# Systems: Overview and Keys

A structure often has more than one way to fail. A beam can fail in bending or by deflecting too much, and a frame can collapse through several plastic mechanisms. Each failure mode has its own limit state function, called a component, and the system fails when a given combination of components fails. This page describes how to define such a problem with the `SystemProblem` key and how Brinkpy computes its reliability.

A system problem uses the same variables, profiles, and commands as a problem with one limit state function. Only the definition of the limit state functions changes. Everything else on the [Problem Definition](../index.md) page applies.

## Why Not Combine the Components in One Function

The components can be combined into one limit state function, for example `g = numpy.minimum(g1, g2)` for a beam that fails when either mode fails. Monte Carlo simulation counts every failed sample, so it gives the right probability of failure with that function. FORM and SORM do not. They find one most probable point (MPP), so they describe only the mode around it and leave out the others. Inverse FORM and design optimization then reach the target for that one mode, not for the system.

With `SystemProblem`, Brinkpy keeps the components apart. FORM and SORM analyze each component at its own MPP, and Brinkpy combines the results into the probability of failure of the system, as described in [How Brinkpy Computes the System Reliability](#how-brinkpy-computes-the-system-reliability).

## Two Ways to Define the Components

### One Function for All Components

When the components share most of their calculations, one limit state function can return the value of every component. List the component names under `components`, in the order the function returns them, and put the function and its flags inside `SystemProblem`. `AU2Problem.py` ([Au and Beck, 1999](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 2) has two components:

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

When the components are computed separately, give each one its own function and flags. `components` is then a dictionary from each component name to its function and flags. `AU3Problem.py` ([Au and Beck, 1999](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 3) has three failure modes of a frame, and each function returns its gradient and Hessian:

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
| `LSFisVectorized`, `LSFisSmooth`, `LSFisParallelizable`, `LSFreturnsGradient`, `LSFreturnsHessian`, `LSFreturnsLandR` | With a `list` of components | `bool` | The flags of the function, as described in [Top-Level Problem Keys](../index.md#top-level-problem-keys). `LSFisParallelizable` is optional. |

With a `dict` of components, each component's dictionary holds its `LimitStateFunction` and the same flags.

A system problem must follow these rules:

- It has at least two components, and their names are unique.
- `LimitStateFunction` and its flags go inside `SystemProblem`, not at the top level of the problem. A problem has either a top-level limit state function or a `SystemProblem`.
- All components share `StochasticVariables` and `DeterministicVariables`, which keeps every component in one probability space. A component receives every variable and uses the ones it needs.
- `cut_sets` is given only with `"cut_sets"` logic. Each cut set lists names from `components`, and none is empty.

The plot keys (`LSFplot`, `RFADplot`, `ISplot`) and `DesignProblem` stay at the top level, as for a problem with one limit state function.

## System Logic

| `logic` | The system fails when | Example |
|---|---|---|
| `"series"` | Any component fails | A beam that fails in bending or in deflection |
| `"parallel"` | Every component fails | A structure with redundant load paths |
| `"cut_sets"` | Every component of at least one cut set fails | `"cut_sets": [["mode1", "mode3"], ["mode2"]]` |

Series and parallel systems are special cases of cut sets: a series system has one cut set per component, and a parallel system has one cut set with all components. A component that is in no cut set does not affect the system.

## How Brinkpy Computes the System Reliability

- **FORM and SORM:** Brinkpy runs FORM, and SORM if requested, for each component. The correlation between two components comes from their sensitivity vectors at their MPPs, ρ = α₁ · α₂. Brinkpy then combines the components' probabilities of failure with the multivariate normal distribution, by inclusion and exclusion over the failure events: the components of a series system, or the cut sets.
- **Components that must fail together:** for a parallel system, and for each cut set with more than one component, Brinkpy finds the joint design point, the most probable point where all those components fail. It linearizes them there instead of at their own MPPs. If no point exists where they all fail, their joint probability of failure is 0, and a note says so. This joint probability is first order, also when SORM is requested.
- **Simulation:** Monte Carlo simulation and importance sampling evaluate every component at each sample and combine the values by the system logic: the minimum for a series system, the maximum for a parallel system, and the minimum over the cut sets of the maximum within each cut set.

Each component's notes are tagged with its name, for example `SORM (component 'g1'): ...`, so the Notes section shows which component a note is about.

## What Runs on a System

| Command | For a system |
|---|---|
| `analyze` | FORM and SORM for each component, and the system probability of failure. With `-m`, Monte Carlo simulation of the system. |
| `simulate` | Monte Carlo simulation and importance sampling of the system. The `mpp_normal` proposal is a mixture of normal distributions centered on the design points of the components or of the cut sets. |
| `design` with a design objective function | The system reliability index is the reliability constraint. It always uses the reliability index approach (RIA), because the performance measure approach (PMA) has no system form. |
| `design` without a design objective function (calibration) | Series systems only. Every component gets the same reliability index, chosen so that the system reaches the target, and the partial factors are given for each component. |
| Plots | The limit state function plot and the failure assessment diagram show the system. The probability density function plots leave out the MPP, since a system has none. |

## Problem Size Limits

To keep runs responsive for everyone, the Brinkpy service accepts problems up to a given size. These limits are a choice about the computing time of each run on the server, not limits of the methods, which work with larger problems. The values may be raised over time.

| Limit | Value |
|---|---|
| Problem file size | 100 KB |
| Stochastic variables | 20 |
| Design variables | 10 |
| Components of a system | 10 |
| Failure events of a system (components of a series system, or cut sets) | 8 |

The number of failure events has its own limit because the system probability of failure sums one term for each combination of failure events: 255 terms for 8 events, 1,023 for 10. A parallel system is one failure event. A problem above a limit is rejected before the run starts, with a message that names the limit.
