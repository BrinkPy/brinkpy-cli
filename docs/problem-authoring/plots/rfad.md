---
title: "Plot Example: BeamPlasticMoment (Reliability-Based Failure Assessment Diagram)"
description: "How to plot a reliability-based failure assessment diagram (RFAD), which shows how the reliability changes with the parameters of two stochastic variables."
---

# Plot Example: BeamPlasticMoment (Reliability-Based Failure Assessment Diagram)

This page shows how to plot a reliability-based failure assessment diagram (RFAD) and how to read it. An RFAD shows how the reliability changes when the parameters of two stochastic variables change, for example the mean load and the mean resistance. Brinkpy has no separate plotting command, so the plots come from an `analyze` run with the `--plot-rfad` (`-r`) flag. This page covers only the plots. For the reliability results of an `analyze` run, see [FORM Only](../analyze/form-only.md). For a system problem with several components, see [Systems Plot Examples](../systems/plots.md).

## How to Generate the Plots

Add an `RFADplot` block to the problem file (see [`RFADplot`](../index.md#rfadplot)), then add `--plot-rfad` (`-r`) to an `analyze` command:

```bash
brinkpy analyze -r
```

The RFAD is available only with `analyze`. Brinkpy builds a grid over the two parameters and runs a FORM analysis at every grid point, and also a SORM analysis when the command includes `--include-sorm` (`-s`). It then plots the probability of failure, the reliability index, and the alpha value of each stochastic variable over the grid.

!!! note "Grid points without a result"
    At some grid points FORM may find no design point, for example where the limit state function can't reach zero within the bounds of the variables. With `--include-sorm`, the SORM method may also give no valid probability of failure there (see [When a SORM Method Fails](../../profiles/profile-reference.md#when-a-sorm-method-fails)). Brinkpy leaves those points out of the plots, so the surfaces have gaps, and adds one note to the run's notes with the number of points left out and the message of the first one. If no grid point has a result, the run stops with an error. Each point where FORM fails costs all of its attempts, so if many points are left out, narrow `x_lim` and `y_lim`.

## The Modeling Problem

A steel beam fails in bending when the applied bending moment exceeds its plastic moment capacity, the moment at which the whole cross section has yielded. The capacity is the yield strength of the steel times the plastic section modulus of the cross section, so the limit state function is:

```python
g = Y * Z - M
```

The beam fails when `g < 0`. The three variables are uncorrelated:

| Variable | Description | Units | Distribution | Mean | Standard deviation | Coefficient of variation |
|---|---|---|---|---:|---:|---:|
| `Y` | Yield strength of the steel | ksi | Lognormal | 40 | 5 | 0.125 |
| `Z` | Plastic section modulus | in³ | Lognormal | 50 | 2.5 | 0.05 |
| `M` | Applied bending moment | kip-in | Gumbel (largest values) | 1,000 | 200 | 0.20 |

A reliability-based failure assessment diagram answers a design question: how the reliability of the beam changes when its mean resistance or the mean load changes. Each point of the diagram is a FORM analysis of the beam with a different mean yield strength and mean moment, so the diagram shows which combinations of the two reach a target reliability. The [Probability Density Functions](probability-density-functions.md#the-modeling-problem) example explains the distributions.

## Run Context

Problem module:

- [`problems/BeamPlasticMoment.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/BeamPlasticMoment.py)

Recorded result set: `Beam_Plastic_Moment-3123e` (.xlsx, .json, .py, .pickle, .pdf) and `profile-3123e.yaml`, in a run folder `results/<YYYY-MM-DD>/<HH-MM-SS>/`.

Profile used: `default`.

For results-folder and filename conventions, see [CLI Result Files](../../cli/results-files.md).

Equivalent command:

```bash
brinkpy analyze -p -l -r
```

This run made the plots of all three plot pages at once: the probability density functions (`-p`), the limit state function (`-l`), and the failure assessment diagram (`-r`). Each flag alone makes only its own plots.

## Problem File Used

**Source:** Ang, A. H.-S., and Tang, W. H. (1984). *Probability Concepts in Engineering Planning and Design, Vol. II: Decision, Risk, and Reliability*. John Wiley and Sons. Example 6.8, p. 363.

`BeamPlasticMoment.py` defines the variables of the table above. Its limit state function returns the resistance `R = Y × Z`, the load `L = M`, and `g = R - L`.

The `RFADplot` block sweeps the mean of `Y` on the x axis and the mean of `M` on the y axis:

```python
"RFADplot": {
    "x_var": "Y",
    "x_param": "mean",
    "x_lim": [10.0, 70.0],
    "x_func": lambda S, D: S[0] * S[1],
    "x_label": "Resistance: \\mu(Y)*\\mu(Z)",
    "y_var": "M",
    "y_param": "mean",
    "y_lim": [500.0, 1500.0],
    "y_func": lambda S, D: S[2],
    "y_label": "Load: \\mu(M)",
},
```

Brinkpy varies the mean of `Y` from 10 to 70 and the mean of `M` from 500 to 1500. Every other parameter keeps its value from `StochasticVariables`. `x_func` and `y_func` receive the means and change only what the axes show: the x axis shows the mean resistance `μ(Y) * μ(Z)`, from 500 to 3500, instead of `μ(Y)`.

!!! note "The standard deviation stays fixed"
    When Brinkpy changes the mean of a variable, it keeps the standard deviation, not the coefficient of variation. In this example the standard deviation of `Y` stays 5 and that of `M` stays 200 over the whole grid. At `μ(Y) = 10`, the coefficient of variation of `Y` is 0.5, while at `μ(Y) = 70` it is about 0.07.

    Changing one parameter at a time shows its effect on the reliability by itself. To study another parameter, set `x_param` or `y_param` to `"std"` (the standard deviation), `"param1"`, or `"param2"` (the distribution parameters listed in [Supported Statistical Distributions](../index.md#supported-statistical-distributions)).

With the default profile, the grid has 30 × 29 = 870 points, so this run made 870 FORM analyses. The whole run, which also made the probability density function and limit state function plots, took 6.3 seconds.

## How to Read the Plots

- **Surface:** the plotted quantity over the grid, colored by its value. The lines on the surface are contour lines of constant value.
- **BP (base point):** the means defined in `StochasticVariables`, here `μ(Y) * μ(Z) = 2000` and `μ(M) = 1000`. Its value matches the FORM result of a normal `analyze` run.
- **Views:** with `view: auto`, Brinkpy chooses the viewing angle for each figure, so the axes may point in different directions from one figure to the next. Check the axis labels before comparing figures, or use a fixed view (see [Changing the View](#changing-the-view)).

## Generated Figures

The PDF result file of this run is `Beam_Plastic_Moment-3123e.pdf`. Because `analyze` always runs FORM, the file starts with the importance factors plot as Figure 1 (see [FORM Only](../analyze/form-only.md#figure-1-importance-factors)). The probability density function plots follow as Figures 2 to 4 and the limit state function plots as Figures 5 and 6 (see [Probability Density Functions](probability-density-functions.md) and [Limit State Function](limit-state-function.md)), then the RFAD plots as Figures 7 to 11.

### Figure 7: Probability of Failure

![BeamPlasticMoment RFAD probability of failure](../images/beam-plastic-moment-3123e-07-rfad-pf.png)

The FORM probability of failure over the grid. It is close to zero for most of the grid and rises steeply toward 1 where the mean resistance is small and the mean load is large. At the base point, `pf` = 3.1 × 10⁻³. Because most of the surface is nearly flat at zero, the reliability index in Figure 8 is easier to read.

### Figure 8: Reliability Index

![BeamPlasticMoment RFAD reliability index](../images/beam-plastic-moment-3123e-08-rfad-beta.png)

The FORM reliability index over the grid, from −2.4 to 5.6. Brinkpy titles this figure "Safety Index". At the base point, `β = 2.742`. A negative `β` means that the mean point is already in the failure region, so the probability of failure is larger than 0.5.

The contour lines are lines of constant `β`, drawn at whole numbers. They answer design questions directly. For example, along `μ(M) = 1000` the `β = 3` contour crosses at a mean resistance of about 2130, that is, `μ(Y) ≈ 42.7`. To reach `β = 3` with a mean moment of 1000 kip-in, the mean yield strength must be about 42.7 ksi instead of 40, a steel about 7% stronger.

### Figures 9 to 11: Alpha Values

![BeamPlasticMoment RFAD alpha of Y](../images/beam-plastic-moment-3123e-09-rfad-alpha-Y.png)

![BeamPlasticMoment RFAD alpha of Z](../images/beam-plastic-moment-3123e-10-rfad-alpha-Z.png)

![BeamPlasticMoment RFAD alpha of M](../images/beam-plastic-moment-3123e-11-rfad-alpha-M.png)

One figure per stochastic variable shows its alpha value, the component of the unit vector from the origin to the design point in standard normal space. With the default `alpha_direction: outward`, the resistance variables `Y` and `Z` have negative alpha values and the load `M` has positive values. At the base point, `α(Y) = −0.43`, `α(Z) = −0.17`, and `α(M) = 0.89`, the same values as in the importance factors plot. At every grid point, the squares of the alpha values add up to 1.

The alpha values show which variable controls the reliability in each part of the grid:

- Where the mean resistance is large and the mean load is small, `α(M)` is close to 1. The load controls the reliability.
- Where the mean resistance is small, `α(Y)` approaches −1 and `α(M)` drops to about 0.2. With its standard deviation fixed at 5, `Y` becomes relatively more uncertain as its mean drops, so it takes over.
- `α(Z)` stays small, between −0.24 and −0.08, over the whole grid. `Z` has the smallest coefficient of variation (0.05) and never controls the reliability.

### Changing the View

With `view: auto`, each figure gets its own viewing angle, chosen from its own surface. The figures above show the same grid from different sides: the resistance axis runs from 3.5 down to 0.5 in Figure 8, for example. Two more runs of the same command, each with a custom profile created with `brinkpy profile new` that changes only `view` under `rfad_plot_options`, show the reliability index of Figure 8 from fixed angles:

- `view: default`: `Beam_Plastic_Moment-36fd0`, profile `rfad-view-default`, command `brinkpy analyze rfad-view-default -r`
- `view: XY`: `Beam_Plastic_Moment-06834`, profile `rfad-view-xy`, command `brinkpy analyze rfad-view-xy -r`

These runs make only the failure assessment diagram, so the reliability index is Figure 3 of their PDF result files.

![BeamPlasticMoment RFAD reliability index with view default](../images/beam-plastic-moment-36fd0-03-rfad-beta-view-default.png)

With `view: default`, Matplotlib's standard angle, every figure is seen from the same side, with the resistance increasing from left to right, so figures can be compared directly. For this surface, the default angle looks along it almost edge-on and mostly hides the base point behind it. A tuple of elevation, azimuth, and roll, such as `(30, 120, 0)`, also keeps the same angle for every figure and can be chosen to show the surface better.

![BeamPlasticMoment RFAD reliability index with view XY](../images/beam-plastic-moment-06834-03-rfad-beta-view-xy.png)

With `view: XY`, the plot looks straight down on the plane of the two parameters, and the surface reads like a contour map. The contour lines of constant `β` and the base point show directly where a design stands, for example the `β = 3` contour crossing `μ(M) = 1000` near a mean resistance of 2130. It shows the values of `β` only through the colors and the contour lines.

## Profile Options

The `rfad_plot_options` section of the profile controls how the plots are drawn. This run uses the defaults:

```yaml
rfad_plot_options:
  n_x_points: 30
  n_y_points: 29
  plot_beta: true
  plot_alphas: true
  plot_base_point: true
  with_labels: true
  ignore_axis_funcs: false
  view: auto
  cmap: plasma
  type: surface
```

| Option | What to change it for |
|---|---|
| `n_x_points`, `n_y_points` | A finer or coarser grid. Brinkpy runs one FORM analysis per grid point (`n_x_points × n_y_points`), so the run time grows with the number of points. |
| `plot_beta` | Skip the reliability index plot (Figure 8) with `false`. |
| `plot_alphas` | Skip the alpha plots (Figures 9 to 11) with `false`. |
| `plot_base_point` | Hide the base point with `false`. |
| `with_labels` | Hide the `BP` label with `false`. |
| `ignore_axis_funcs` | Plot the swept parameters directly with `true`, ignoring `x_func` and `y_func`. In this example the x axis would show `μ(Y)` instead of `μ(Y) * μ(Z)`. |
| `view` | The viewing angle of the 3D plots. `auto` (the default) turns each figure around its vertical axis to an angle chosen from the positions of the surface's highest and lowest points, and keeps Matplotlib's default elevation of 30°. `default` uses the Matplotlib default view. `XY`, `XZ`, and `YZ` look straight at that plane, and the versions with a minus sign (for example `-XY`) look at it from the opposite side. A tuple sets the elevation, azimuth, and roll in degrees, for example `(30, 120, 0)`. With `XY`, the plots look like a classic contour map of the two parameters. |
| `cmap` | The colormap of the surfaces, as a Matplotlib colormap name. |
| `type` | `contour` to draw only the contour lines, still in a 3D plot, instead of the shaded surface. |

To change these options, create a custom profile and run it by name, for example `brinkpy analyze myprofile -r`. See [Profiles](../../profiles/index.md) and [RFAD Plot Options](../../profiles/profile-reference.md#rfad-plot-options) for the allowed values.
