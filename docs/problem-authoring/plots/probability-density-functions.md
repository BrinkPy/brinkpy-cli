---
title: "Plot Example: BeamPlasticMoment (Probability Density Functions)"
description: "How to plot the probability density function of each stochastic variable with the --plot-pdfs flag of brinkpy analyze or simulate, and how to read the plots."
---

# Plot Example: BeamPlasticMoment (Probability Density Functions)

This page shows how to plot the probability density function of each stochastic variable and how to read the plots. Brinkpy has no separate plotting command, so the plots come from an `analyze` or `simulate` run with the `--plot-pdfs` (`-p`) flag. This page covers only the plots. For the reliability results of an `analyze` run, see [FORM Only](../analyze/form-only.md).

## How to Generate the Plots

Add `--plot-pdfs` (`-p`) to an `analyze` or `simulate` command:

```bash
brinkpy analyze -p
```

```bash
brinkpy simulate -p
```

Unlike the limit state function plot and the reliability-based failure assessment diagram (RFAD), these plots need no extra key in the problem file. Brinkpy plots every stochastic variable from its `StochasticVariables` definition.

`analyze` always runs FORM, so the plots also mark each variable's value at the design point. With `simulate`, FORM runs only when you add `--include-form` (`-f`). Without FORM, there is no design point to mark.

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

The yield strength and the section modulus vary little and are lognormal, which keeps them positive. The moment varies most, and the Gumbel distribution of largest values, the usual model for the largest value of a load over a period of time, gives it a long upper tail. The density plots on this page show these shapes, and they explain the result: the large moments in the upper tail of `M` cause most failures. [FORM](../analyze/form-only.md) analyzes the same beam with `Y` and `Z` correlated.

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

## Profile Customization

The profile has no options for these plots. The [Reporting Options](../../profiles/profile-reference.md#reporting-options) `save_plots_to_pdf` and `save_plots_to_pickle` control whether the plots are saved to the PDF result file and the pickle file.

## Problem File Used

**Source:** Ang, A. H.-S., and Tang, W. H. (1984). *Probability Concepts in Engineering Planning and Design, Vol. II: Decision, Risk, and Reliability*. John Wiley and Sons. Example 6.8, p. 363.

`BeamPlasticMoment.py` defines the three variables by their means and coefficients of variation:

```python
"StochasticVariables": {
    "name": ["Y", "Z", "M"],
    "type": ["lognormal", "lognormal", "gumbelmax"],
    "mean": [40, 50.0, 1000.0],
    "cv": [0.125, 0.05, 0.2],
},
```

Its limit state function returns the resistance `R = Y × Z`, the load `L = M`, and `g = R - L`.

## How to Read the Plots

Each figure shows one stochastic variable:

- **Title:** the variable name and its distribution.
- **Subtitle:** the distribution parameters (`param1` and `param2`), not the mean and standard deviation. For a `lognormal` variable they are the mean `μ` and standard deviation `σ` of the natural logarithm of the variable. For a `gumbelmax` variable they are the location `μ` and the scale `β`. Here `β` is the Gumbel scale parameter, not the reliability index. See [Supported Statistical Distributions](../index.md#supported-statistical-distributions) for the parameters of every distribution. For a truncated variable, the subtitle gives the parameters as entered, before truncation, and ends with `[Un-Truncated Parameters]`, while the curve shows the truncated density (see [Bounds and Truncation](../index.md#bounds-and-truncation)).
- **Black curve:** the probability density function.
- **Red dot and label:** the value of the variable at the FORM design point (the `x` column of the FORM results).
- **Red shaded area:** the tail of the distribution beyond the design point value, on the side that leads toward failure. Its area is the probability that the variable alone falls beyond its design point value.

The plots show each variable on its own. When variables are correlated, the plots do not show the correlation.

## Generated Figures

The PDF result file of this run is `Beam_Plastic_Moment-3123e.pdf`. Because `analyze` always runs FORM, the file starts with the importance factors plot as Figure 1 (see [FORM Only](../analyze/form-only.md#figure-1-importance-factors)). The probability density functions follow as Figures 2 to 4, then the limit state function and failure assessment diagram plots as Figures 5 to 11 (see [Limit State Function](limit-state-function.md) and [Failure Assessment Diagram](rfad.md)).

### Figure 2: `Y` (Lognormal)

![BeamPlasticMoment probability density function of Y](../images/beam-plastic-moment-3123e-02-Y-pdf.png)

The subtitle values follow from the mean and coefficient of variation of `Y`: `σ = √ln(1 + 0.125²) = 0.1245` and `μ = ln(40) − σ²/2 = 3.681`. `Y` is part of the resistance, so failure lies toward small values and the lower tail is shaded. The design point value is `Y = 34.30`, and the shaded area is about 0.12.

### Figure 3: `Z` (Lognormal)

![BeamPlasticMoment probability density function of Z](../images/beam-plastic-moment-3123e-03-Z-pdf.png)

The subtitle values follow from the mean and coefficient of variation of `Z`, as for `Y`: `σ = √ln(1 + 0.05²) = 0.04997` and `μ = ln(50) − σ²/2 = 3.911`. `Z` is also part of the resistance, so the lower tail is shaded. The design point value `Z = 48.78` is close to the mean of 50, so the shaded area is large, about 0.32. A large shaded area means the design point value of the variable is not unusual.

### Figure 4: `M` (Gumbel Maximum)

![BeamPlasticMoment probability density function of M](../images/beam-plastic-moment-3123e-04-M-pdf.png)

The subtitle values are the location and scale of the Gumbel distribution, which follow from the mean of 1,000 and the standard deviation of 200: `β = 200 × √6 / π = 155.9` and `μ = 1000 − 0.5772 × β = 910.0`, with 0.5772 the Euler–Mascheroni constant. This β is the scale of the distribution, not the reliability index. `M` is the load, so failure lies toward large values and the upper tail is shaded. The design point value `M = 1673` is far in the upper tail, and the shaded area is only about 7.5 × 10⁻³. The axes use scientific notation, shown by the `×10⁻³` and `×10³` labels at the ends of the axes.

!!! note "Comparison with the book"
    Brinkpy's results agree with the book's. Ang and Tang (1984) solve this example by hand, with equivalent normal distributions at each assumed design point, and stop after four iterations with β = 2.745, which still changed by 0.01 in the last one. Brinkpy converges to β = 2.742, with the design point `Y` = 34.30, `Z` = 48.78, and `M` = 1673, against 34.22, 48.77, and 1670 after the book's fourth iteration. The book's direction cosines, 0.432, 0.173, and −0.885, match Brinkpy's alpha values, −0.428, −0.172, and 0.888, with the opposite sign. Brinkpy's default, `alpha_direction: outward`, points from the origin toward the design point, and the book's points the other way, which Brinkpy gives with `inward` (see [Alpha Direction](../../profiles/profile-reference.md#alpha-direction)).

## Interpretation Snapshot

- The shaded areas show where failure comes from. The design point value of `M` lies far in its upper tail, while those of `Y` and `Z` lie close to their means. Failure is driven mainly by a large load, which matches the importance factors in Figure 1.
- A small shaded area means the variable must take an unusual value for failure to occur. Such variables are good candidates for a closer look at their distribution, because the result depends on the shape of their tail.

## With Monte Carlo Simulation

When a run also includes Monte Carlo simulation, Brinkpy draws a histogram of the samples of each variable on the same plot. For example:

```bash
brinkpy analyze -m -p
```

The files of this run are named `Beam_Plastic_Moment-efa18`. The probability density function plots are again Figures 2 to 4, now with the histograms:

![BeamPlasticMoment probability density function of Y with the Monte Carlo histogram](../images/at68-efa18-02-Y-pdf-mc.png)

The histogram (blue) shows the 180,000 samples of `Y` from three Monte Carlo cycles of 60,000 samples, the number the FORM probability of failure calls for (see [Monte Carlo Settings](../../profiles/profile-reference.md#monte-carlo-settings)). It follows the black curve closely, which confirms that the samples come from the distribution defined in the problem file. With fewer samples the histogram is rougher, but it should still follow the curve. The figures for `Z` and `M` look the same.

The PDF result file also contains the Monte Carlo histograms of the limit state function and of the load and resistance (Figures 5 and 6). See [Classic Monte Carlo](../simulate/classic-monte-carlo.md) for those.

!!! note "Importance sampling"
    With importance sampling (`-i`), Brinkpy still draws the histograms on these plots, but the samples come from the proposal distribution, not from the distributions in the problem file. The histograms are not expected to follow the probability density functions. See [Importance Sampling](../simulate/importance-sampling.md).
