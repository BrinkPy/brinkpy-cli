---
title: "Design: Factor Calibration and Reliability-Based Design Optimization"
description: "Run brinkpy design to calibrate partial factors with inverse FORM or inverse SORM, or to minimize an objective with reliability-based design optimization (RBDO)."
---

# Design: Factor Calibration and Reliability-Based Design Optimization

Run design workflows that support two distinct modes depending on the problem definition: partial factor calibration using Inverse FORM or Inverse SORM when no objective function is defined, or reliability-based design optimization (RBDO) when an objective function is defined to minimize cost, weight, or another performance metric while satisfying reliability constraints.

!!! info "Before your first run"
	To try this command with the packaged example problems, first copy them into your project folder:
	```bash
	brinkpy examples copy
	```
	This creates a `problems/` folder in your project folder and copies the example problem files into it. It does not run anything. When you then run `brinkpy design`, a file picker opens in the `problems/` folder, where you choose the problem to run. Choose an example that supports `design` (see [Available Examples](../examples.md#available-examples)).

## Basic Usage

Usage: `brinkpy design [<profile>] [OPTIONS]`

Without a profile, Brinkpy uses `default`.

## Command Options

### Reliability Methods

- `--use-sorm`, `-s`: Use the second-order reliability method (SORM) instead of FORM, in both calibration (Inverse SORM) and design optimization

### General Options

- `--open-results`, `-o`: Open result files after completion — including the Excel report, the PDF report, and any Matplotlib figures saved as pickle files

## Examples

### Basic FORM-based Design
```bash
brinkpy design default
```

### SORM-based Design
```bash
brinkpy design default --use-sorm
```

### Using a Custom Profile
```bash
brinkpy design myprofile -s
```

Replace `myprofile` with the name of a profile you created. See [Profile Management](../profiles/index.md).

!!! tip "Combining short flags"
	Short flags can be merged into a single argument. For example:
	```bash
	brinkpy design default -s -o
	```
	is equivalent to:
	```bash
	brinkpy design default -so
	```
	Both forms are valid. The expanded form is easier to read, and the combined form is faster to type.

## Terminal Output

The command first prints the profile it uses and a table of the command options of the run. With `brinkpy design default -s`:

![Terminal output of brinkpy design default -s: the default profile notice, the line naming the command and profile, and the options table with use_sorm set to True](images/design-terminal.svg)

`use_sorm` is `--use-sorm`, and `open_results` is `--open-results`. The same line and table appear for calibration with Inverse FORM or Inverse SORM and for objective optimization.

For the progress lines that follow, see [What the Terminal Shows](index.md#what-the-terminal-shows). A design run without plots saves only the problem JSON file and the Excel workbook.

## Design Problem Requirements

Design optimization requires design-specific definitions in the selected problem module (the `DesignProblem` dictionary).

Typical required items include:

- Reliability target (`TargetBeta` or `TargetPf`)
- Fractiles and optional design cases
- For objective optimization: objective function, design variables, initial guess, and bounds

See [Design Keys Reference](../problem-authoring/design/design-keys.md) for required problem-module keys.

## Aliases

- `des`: Short alias
