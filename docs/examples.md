---
description: "The example problems packaged with Brinkpy CLI for reliability analysis, design, and simulation, and how to copy them into your project folder as templates."
---

# Packaged Example Problems

Brinkpy CLI includes packaged example problems to help you get started with reliability analysis, design optimization, and Monte Carlo simulation.

The examples are meant to be opened and modified. Use them as templates for your own problems, and see [Problem Definition](problem-authoring/index.md) for a full description of the problem file format.

!!! info "Before you start"
    - Install Brinkpy with `pip install brinkpy` (Python 3.11 or newer).
    - Open a terminal in your project folder. Brinkpy reads and writes its `problems/`, `profiles/`, and `results/` folders in the folder you run it from.
    - The first time you run `analyze`, `design`, or `simulate`, Brinkpy asks you to sign in through your browser.

    New to the command line? [CLI Essentials](cli/index.md) walks through these steps.

## Copying Examples to Your Project Folder

First, copy the packaged example problems into your project folder:

```bash
brinkpy examples copy
```

This creates a `problems/` folder in your project folder and copies the examples into it.

Copying never overwrites files that already exist in `problems/`, so your edits are safe if you run the command again. To restore the original versions of the examples, add `--force`:

```bash
brinkpy examples copy --force
```

## Listing Available Examples

List the packaged example files available in your installed Brinkpy package:

```bash
brinkpy examples list
```

This displays a table of packaged example problems. `brinkpy examples cp` and `brinkpy examples ls` are short forms of `copy` and `list`.

To see the files copied into your project folder, open `problems/` directly.

## Available Examples

Every example works with `analyze` and `simulate`. Examples marked in the **Design** column also define a `DesignProblem` and work with `design`. Nineteen examples have a step-by-step walkthrough in the documentation. Each example file also lists its source at the top.

Examples from papers and books use the problem the source defines and the result it reports. Brinkpy solves the problem with its own methods, not with the algorithm a paper may propose, so the comparison checks the problem and the answer.

| Example | Source | Design | Walkthrough |
|---|---|:-:|---|
| [`AssemblyHallEvacuation`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/AssemblyHallEvacuation.py) | [Magnusson et al. (1996)](https://doi.org/10.1016/S0379-7112(96)00050-1), scenario 6 | | [Uniform and Triangular Variables](problem-authoring/analyze/uniform-triangular-variables.md) |
| [`AuBeck1`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/AuBeck1.py) | [Au and Beck (1999)](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 1 | | |
| [`AuBeck2`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/AuBeck2.py) | [Au and Beck (1999)](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 2 | | [Systems Simulate Example](problem-authoring/systems/simulate.md#second-problem-aubeck2-a-component-with-two-design-points) |
| [`BeamPlasticMoment`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/BeamPlasticMoment.py) | Ang and Tang (1984), Vol. II, Example 6.8 | | [Probability Density Functions](problem-authoring/plots/probability-density-functions.md), [Limit State Function](problem-authoring/plots/limit-state-function.md), [Failure Assessment Diagram](problem-authoring/plots/rfad.md) |
| [`BeamPlasticMomentCorrelated`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/BeamPlasticMomentCorrelated.py) | Ang and Tang (1984), Vol. II, Example 6.10 | | [FORM](problem-authoring/analyze/form-only.md) |
| [`CantileverBeam`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CantileverBeam.py) | [Hu and Du (2019)](https://doi.org/10.1080/0305215X.2018.1440292), cantilever beam | ✓ | [Systems Design Example](problem-authoring/systems/design.md) |
| [`CantileverBeamCalibration`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CantileverBeamCalibration.py) | Made-up, with the variables of [Hu and Du (2019)](https://doi.org/10.1080/0305215X.2018.1440292) | ✓ | [Systems Calibration Example](problem-authoring/systems/calibration.md), [Systems Plot Examples](problem-authoring/systems/plots.md#failure-assessment-diagram-cantilever-beam) |
| [`ContaminantTransport`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/ContaminantTransport.py) | [Sitar et al. (1987)](https://doi.org/10.1029/WR023i005p00794), Example 2 | | |
| [`CorrodedPipeRemainingLife`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CorrodedPipeRemainingLife.py) | [Ahammed (1998)](https://doi.org/10.1016/S0308-0161(98)00006-4) | ✓ | [Stochastic Variable Constraints](problem-authoring/design/stochastic-constraints.md) |
| [`CutSlopeDrawdown`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/CutSlopeDrawdown.py) | [Sitar et al. (1987)](https://doi.org/10.1029/WR023i005p00794), Example 1 | | [Probability of Exceeding a Target](problem-authoring/analyze/probability-of-exceedance.md) |
| [`Dai1`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/Dai1.py) | [Dai et al. (2015)](https://doi.org/10.1016/j.strusafe.2014.02.003), Example 1 | | [Systems Simulate Example](problem-authoring/systems/simulate.md), [Systems Plot Examples](problem-authoring/systems/plots.md) |
| [`FootingBearingCapacity`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FootingBearingCapacity.py) | [Chan and Low (2012)](https://onlinelibrary.wiley.com/doi/full/10.1002/nag.1057), Example 2 | | [Classic Monte Carlo](problem-authoring/simulate/classic-monte-carlo.md) |
| [`FoundationSettlementDesign`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FoundationSettlementDesign.py) | Ang and Tang (1984), Vol. II, Example 6.24 | ✓ | [Inverse FORM](problem-authoring/design/inverse-form.md) |
| [`HeterogeneousSoilHead`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/HeterogeneousSoilHead.py) | [Sitar et al. (1987)](https://doi.org/10.1029/WR023i005p00794), Example 3 | | [Strongly Curved Limit State](problem-authoring/analyze/strongly-curved-limit-state.md) |
| [`Ji1`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/Ji1.py) | [Ji et al. (2023)](https://onlinelibrary.wiley.com/doi/10.1002/nag.3524), Example 1 | ✓ | [Random Design Parameters](problem-authoring/design/random-design-parameters.md) |
| [`Ji2`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/Ji2.py) | [Ji et al. (2023)](https://onlinelibrary.wiley.com/doi/10.1002/nag.3524), Example 2 | ✓ | |
| [`LinearSeriesCalibration`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/LinearSeriesCalibration.py) | Made-up, with an exact solution | ✓ | [Systems Calibration Example](problem-authoring/systems/calibration.md#check-with-an-exact-solution-linear-series) |
| [`MemberDesignDeadLive`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/MemberDesignDeadLive.py) | [Sørensen (2004)](https://filelist.tudelft.nl/TBM/Over%20faculteit/Afdelingen/Values%2C%20Technology%20and%20Innovation/People/Full%20Professors/Pieter%20van%20Gelder/Citations/citatie215.pdf), Note 8, Example 1 | ✓ | [Optimization](problem-authoring/design/optimization.md) |
| [`PileAxialCapacity`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/PileAxialCapacity.py) | [Chan and Low (2012)](https://onlinelibrary.wiley.com/doi/full/10.1002/nag.1057), Example 3 | | [SORM + Monte Carlo](problem-authoring/analyze/sorm-monte-carlo.md) |
| [`RectangularFootingSettlement`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/RectangularFootingSettlement.py) | [Chan and Low (2012)](https://onlinelibrary.wiley.com/doi/full/10.1002/nag.1057), Example 1 | | |
| [`RigidPlasticFrame`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/RigidPlasticFrame.py) | [Au and Beck (1999)](https://people.duke.edu/~hpgavin/risk/Au-1999.pdf), Example 3 | | [Systems Analyze Example](problem-authoring/systems/analyze.md) |
| [`ShortColumn`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/ShortColumn.py) | [Kuschel and Rackwitz (1997)](https://doi.org/10.1007/BF01194859), short column | ✓ | [Design Constraints](problem-authoring/design/design-constraints.md) |
| [`SumOfExponentials`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/SumOfExponentials.py) | [Engelund and Rackwitz (1993)](https://doi.org/10.1016/0167-4730(93)90056-7), Example 2 | | [Importance Sampling](problem-authoring/simulate/importance-sampling.md), [MCMC Importance Sampling](problem-authoring/simulate/importance-sampling-mcmc.md) |
| [`TravelTimeDesign`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/TravelTimeDesign.py) | Ang and Tang (1984), Vol. II, Example 6.22 | ✓ | |

The Ang and Tang examples come from *Probability Concepts in Engineering Planning and Design, Vol. II: Decision, Risk, and Reliability*, by A. H.-S. Ang and W. H. Tang (John Wiley and Sons, 1984).

## Using Example Problems

When you run analysis, design, or simulation, Brinkpy opens a file-selection dialog so you can choose a problem file from `problems/`.

Analysis:

```bash
brinkpy analyze
```

Design (choose an example marked in the **Design** column):

```bash
brinkpy design
```

Monte Carlo simulation:

```bash
brinkpy simulate
```

Each command runs with its default options and the built-in `default` profile. To learn what each command does, see [Choosing a Command](cli/index.md#choosing-a-command), which links to the options of each one.

Brinkpy asks which problem file to use each time you run a command. The choice is not saved in your profile.
