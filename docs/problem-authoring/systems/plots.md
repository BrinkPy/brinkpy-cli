---
title: "Systems Plot Examples: Limit State Function and Failure Assessment Diagram"
description: "How Brinkpy plots a system: the system limit state function with four failure regions, and a failure assessment diagram of the system reliability of a beam."
---

# Systems Plot Examples: Limit State Function and Failure Assessment Diagram

This page shows how the plots of a system problem differ from those of a problem with one limit state function. The limit state function plot shows the system limit state function of the `Dai 1` problem, and the reliability-based failure assessment diagram (RFAD) shows the reliability of a cantilever beam with two failure modes over its cross section. The plot keys and profile options are the same as for one limit state function. See [Limit State Function](../plots/limit-state-function.md) and [Failure Assessment Diagram](../plots/rfad.md) for how to set up and read each plot, and [Systems: Overview and Keys](index.md) for the keys of a system problem.

## What Changes for a System

A system has a design point for each component but no single design point for the system, so the plots leave out what depends on one:

| Plot | For a system |
|---|---|
| Limit state function (`--plot-lsf`) | Plots the system limit state function, g_system. No design point marker or line from the origin to it, and a note says so. |
| Failure assessment diagram (`--plot-rfad`) | Plots the probability of failure and the reliability index of the system. No alpha plots, and a note says so. |
| Probability density functions (`--plot-pdfs`) | Plots each variable's distribution with no design point marker and no shaded tail. |
| Importance factors | One plot for each component, from its own design point (see the [Analyze Example](analyze.md#generated-figures)). |

The system limit state function combines the values of the components by the system logic, as Monte Carlo simulation does (see [How Brinkpy Computes the System Reliability](index.md#how-brinkpy-computes-the-system-reliability)):

| `logic` | g_system |
|---|---|
| `"series"` | The smallest of the components' values: the system fails when any component fails |
| `"parallel"` | The largest of the components' values: the system fails when every component fails |
| `"cut_sets"` | The smallest, over the cut sets, of the largest value in each cut set |

## Limit State Function: Dai 1

### The Modeling Problem

`Dai1` is the mathematical benchmark of Dai et al. (2015), a series system of four components with two standard normal variables, described in the [MCMC Importance Sampling](../simulate/importance-sampling-mcmc.md#the-modeling-problem) example. Its failure region has four separate parts, two curved and two straight. A plot of the system limit state function, the smallest of the four components, shows all four parts and the boundary between the safe region and the failures in one picture.

### Run Context

Problem module:

- [`problems/Dai1.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/Dai1.py)

Recorded result set: `Dai_1-faa72` (.xlsx, .json, .py, .pickle, .pdf) and `profile-faa72.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Profile used: `default`.

Equivalent command:

```bash
brinkpy analyze -l
```

### Problem File Used

**Source:** Dai, H., Zhang, H., Rasmussen, K. J. R., and Wang, W. (2015). Wavelet density-based adaptive importance sampling method. *Structural Safety*, 52, 161–169. Example 1. [→](https://doi.org/10.1016/j.strusafe.2014.02.003)

`Dai1.py` is the series system of four components of the [Simulate Example](simulate.md#problem-file-used), with two standard normal variables, `X1` and `X2`. Its `LSFplot` block covers both variables from −8 to 8:

```python
"LSFplot": {
    "x_var": "X1",
    "x_lim": [-8, 8],
    "y_var": "X2",
    "y_lim": [-8, 8],
},
```

The problem has only these two variables, so the plot shows the whole system limit state function. With more variables, Brinkpy holds the others at their means, as for one limit state function.

### Figure 5: System Limit State Function in x-space

The PDF result file of this run is `Dai_1-faa72.pdf`. It starts with the importance factors of the four components as Figures 1 to 4, followed by the two limit state function plots shown here.

![Dai 1 system limit state function in x-space](../images/dai1-faa72-05-lsf-x-space.png)

- g_system is the smallest of the four components' values at each point. Near the origin all four are positive, and g_system reaches its largest value, 3, at the origin, where `g1` and `g2` are 3.
- Away from the origin, the surface falls along four arms, one for each component, toward the four parts of the failure region (`g_system < 0`): `g1` toward large `X1` and `X2`, `g2` toward small `X1` and `X2`, `g3` toward small `X1` and large `X2`, and `g4` toward large `X1` and small `X2`.
- The arms of `g1` and `g2` curve, because their limit state functions are quadratic, while those of `g3` and `g4` are flat.
- The creases where two arms meet are the points where the smallest component changes. g_system is continuous there but has a kink, and the grid of 30 × 29 points shows the kinks as uneven edges near the top of the surface.
- The note `LSFplot: The design point (MPP) is not plotted for system problems, because each component has its own.` explains why the figure has no design point marker. The four components' design points are in the worksheet, and the [Simulate Example](simulate.md#design-points-of-the-proposal) lists them.

### Figure 6: System Limit State Function in u-space

![Dai 1 system limit state function in u-space](../images/dai1-faa72-06-lsf-u-space.png)

`X1` and `X2` are standard normal, so u-space is x-space, and the two figures are the same.

## Failure Assessment Diagram: Cantilever Beam

### The Modeling Problem

A cantilever beam with a rectangular cross section fails if the bending stress at its fixed end exceeds the yield strength, or if the deflection at its free end exceeds the allowed deflection: a series system of two components. The [Systems Calibration Example](calibration.md#the-modeling-problem) describes the beam and its variables. A failure assessment diagram shows how the reliability of the beam changes with the mean width and the mean height of its cross section, so it shows which cross sections reach a target reliability for both failure modes together.

### Run Context

Problem module:

- [`problems/CantileverBeamCalibration.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CantileverBeamCalibration.py)

Recorded result set: `Cantilever_Beam_Calibration-4a0d1` (.xlsx, .json, .py, .pickle, .pdf) and `profile-4a0d1.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `default`.

Equivalent command:

```bash
brinkpy analyze -r
```

### Problem File Used

`CantileverBeamCalibration.py` is the cantilever beam of the [Calibration Example](calibration.md#problem-file-used), a series system of two components: bending stress and deflection. Its width `b` and height `h` are normal random variables with means of 2.3 in and 3.9 in and a standard deviation of 0.01 in. `analyze` ignores the `DesignProblem` key. The `RFADplot` block sweeps the mean width from 2.1 to 2.6 in and the mean height from 3.6 to 4.2 in:

```python
"RFADplot": {
    "x_var": "b",
    "x_param": "mean",
    "x_lim": [2.1, 2.6],
    "y_var": "h",
    "y_param": "mean",
    "y_lim": [3.6, 4.2],
},
```

At every grid point, Brinkpy runs FORM for both components and computes the reliability of the system. With the default profile, the grid has 30 × 29 = 870 points, and the run took 30 s.

!!! note "Grid points without a reliability index"
    If FORM finds no design point for any component at a grid point, or SORM gives no valid probability of failure for one, the system has no result there, and the point is left out of the plots, as for one limit state function (see [Failure Assessment Diagram](../plots/rfad.md#how-to-generate-the-plots)). Where the system can't fail (`pf = 0`) or always fails (`pf = 1`), its probability of failure is plotted, but its reliability index is infinite, so those points are left out of the reliability index plot only. Each case adds a note to the run's notes with the number of points. This grid has none of them.

### System Results at the Base Point

| beta | pf | use_sorm | logic | lsf_calls |
|---:|---:|---|---|---:|
| 3.116 | 9.159e-4 | False | series | 92 |

The notes include `RFADplot: Alpha plots are not available for system problems, which have no single design point.`

### Figure 3: Probability of Failure of the System

The PDF result file of this run is `Cantilever_Beam_Calibration-4a0d1.pdf`. It starts with the importance factors of the two components as Figures 1 and 2, followed by the two RFAD plots shown here.

![Cantilever beam RFAD probability of failure of the system](../images/cantilever-beam-calibration-4a0d1-03-rfad-pf.png)

The probability of failure of the system is close to 0 over most of the grid and rises toward 0.9 at the smallest cross section, 2.1 in by 3.6 in. As for one limit state function, the reliability index in Figure 4 is easier to read.

### Figure 4: Reliability Index of the System

![Cantilever beam RFAD reliability index of the system](../images/cantilever-beam-calibration-4a0d1-04-rfad-beta.png)

- The reliability index of the system runs from about −1.3 at the smallest cross section to about 8.7 at the largest, and it is 3.116 at the base point. The contour lines are drawn at whole numbers.
- The `β = 3` contour is the set of cross sections where the beam as a whole reaches the target of the [Systems Design Example](design.md). That example's `b` and `h` have the same standard deviation, so this contour is its reliability constraint, and its optimal design, `mb = 2.318` and `mh = 3.851`, lies on it: an analysis there gives `β = 2.9997`. With the height at 3.9 in, the width must be at least 2.290 in.
- The design of Hu and Du (2019), with a reliability index of 3 for each mode, has `mb = 2.251` and `mh = 3.958`, where the system has `β = 2.845`, below the contour (see [Comparison With a Target for Each Mode](design.md#comparison-with-a-target-for-each-mode)).
- The series system is never more reliable than its weakest component, and the weakest component changes over the grid. At the smallest cross section, deflection controls (`β = −1.33` for deflection, −0.66 for stress). At the largest, stress controls (`β = 8.66` for stress, 11.79 for deflection), and the system reliability index equals that of the stress.

## Profile Options

Both plots use the same profile options as for one limit state function: [LSF Plot Options](../../profiles/profile-reference.md#lsf-plot-options) and [RFAD Plot Options](../../profiles/profile-reference.md#rfad-plot-options). For a system, `plot_failure_point` of the limit state function plot and `plot_alphas` of the RFAD draw nothing, because the plots have no design point and no alpha values. With `simulate`, `plot_failure_point` still turns on FORM, which finds the design point of each component.
