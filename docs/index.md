---
title: "FORM, SORM, RBDO, and Monte Carlo Simulation in Python"
description: "Brinkpy CLI is a Python command-line tool for reliability analysis with FORM and SORM, reliability-based design optimization (RBDO), and Monte Carlo simulation."
---

# Brinkpy CLI: FORM, SORM, RBDO, and Monte Carlo Simulation in Python

[![PyPI](https://img.shields.io/pypi/v/brinkpy.svg)](https://pypi.org/project/brinkpy/) [![Python](https://img.shields.io/pypi/pyversions/brinkpy.svg)](https://pypi.org/project/brinkpy/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/BrinkPy/brinkpy-cli/blob/main/LICENSE) [![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.23752820-blue.svg)](https://doi.org/10.5281/zenodo.23752820)

Brinkpy CLI is a Python command-line tool for reliability analysis, reliability-based design optimization, and simulation workflows using profile-based configuration.

!!! quote "Why the Name Brinkpy?"
    Every reliability problem has an edge: the limit-state surface where safe becomes failed. The reliability index measures how far you stand from that **brink**{ .brand-word }. FORM and SORM find the point where you are most likely to cross it, design keeps you a set distance back, and simulation samples both sides to count how often you go over. The ***py***{ .brand-word } is, of course, for Python.

It supports First-Order Reliability Method (FORM), Second-Order Reliability Method (SORM), Inverse FORM, Inverse SORM, Reliability-Based Design Optimization (RBDO), Monte Carlo simulation, and Importance Sampling for rare-event probability estimation, with correlated and non-normal random-variable support via Nataf transformation. Brinkpy also analyzes, simulates, and designs systems with several failure modes, in series, in parallel, or as cut sets.

Run outputs include reliability metrics and design points, tabulated summaries (Excel/JSON), plot reports (PDF), and pickled Matplotlib figure objects for post-processing.

Brinkpy is free to use at this time. Two paid plans with a 14-day free trial are planned, and their start will be announced at least 30 days in advance (see [Pricing](#pricing)).

This documentation focuses on how to use Brinkpy, not on theory. Method descriptions are kept brief and cite the original sources where relevant. For a full treatment of the theory, see [Recommended Texts and References](problem-authoring/recommended-texts.md), which lists textbooks and papers that cover each method in depth.

## Who This Tool Is For

Brinkpy CLI was developed with academia in mind. The primary audience is students, instructors, and researchers working in risk and reliability, probabilistic failure analysis, and advanced probability and statistics.

Typical use cases include:

- Courses on risk and reliability methods, structural reliability, probabilistic analysis of failure, and advanced probability and statistics.
- Research at universities and research centers focused on reliability methods, failure analysis, code calibration and development, and related uncertainty-quantification workflows.

For what Brinkpy adds over general scientific libraries and your own code, see [Why Use Brinkpy](why-brinkpy.md).

## Core Workflows

Brinkpy CLI provides five core reliability workflows:

- **FORM**: Fast baseline reliability assessment.  
    → [Analyze Command](cli/analyze.md) | [FORM Example](problem-authoring/analyze/form-only.md)
- **SORM**: Curvature-aware reliability refinement at the design point.  
    → [SORM + Monte Carlo Example](problem-authoring/analyze/sorm-monte-carlo.md)
- **Inverse FORM / Inverse SORM**: Reliability-targeted factor calibration and design-point back-calculation.  
    → [Design Command](cli/design.md) | [Inverse FORM Example](problem-authoring/design/inverse-form.md)
- **RBDO**: Optimization under reliability constraints.  
    → [Design Command](cli/design.md) | [Optimization Examples](problem-authoring/design/optimization.md)
- **Monte Carlo + Importance Sampling**: Distribution-level failure-probability validation and tail exploration.  
    → [Simulate Command](cli/simulate.md) | [Classic Monte Carlo](problem-authoring/simulate/classic-monte-carlo.md) | [Importance Sampling](problem-authoring/simulate/importance-sampling.md) | [MCMC Importance Sampling](problem-authoring/simulate/importance-sampling-mcmc.md)

## New to CLI?

A CLI (command-line interface) is a way to run tools by typing commands in a terminal window.

Brinkpy CLI uses this workflow because it reduces custom scripting for routine workflows, supports reproducible runs, and enables easy automation.

If you are new to terminal-based tools, start with [CLI Essentials](cli/index.md) for a short orientation and first-run checklist.

## Requirements

- Python 3.11+
- Internet connection for API access and authentication

## Quick Start

```bash
pip install brinkpy
brinkpy examples copy
brinkpy analyze
```

Run these in a project folder of your own. `brinkpy examples copy` copies the packaged example problems into it, and `brinkpy analyze` lets you pick one and run a first analysis. The first run asks you to sign in through your browser and to accept the Terms of Service. For each step explained, see [CLI Essentials](cli/index.md). To choose among the examples, see [Packaged Example Problems](examples.md). Every command lists its options with `--help`, for example `brinkpy analyze --help`, and [Choosing a Command](cli/index.md#choosing-a-command) describes what each command does.

## Execution Model

Brinkpy CLI runs computations through the hosted Brinkpy API. The CLI handles local orchestration (profile loading, problem-file selection, command options, and local result saving), while the numerical reliability/design/simulation solve is executed on the API side.

!!! info "Data handling"
    Your problem file runs on the API in an isolated worker process. The process runs without administrator rights, can't open network connections, and can reach only its own files, so one run can't see another run's files. The problem file and the result files are deleted from the server when the run ends, and the connection between the CLI and the API is encrypted. Your problem file doesn't need to contain personal, student, or financial information. For what the API records and for how long, see the [Privacy Policy](legal/privacy.md).

## Pricing

!!! info "Pricing and Sustainability Notice"
    Brinkpy CLI is **free to use** at this time. The CLI communicates with a hosted API, and the associated computation and infrastructure costs are currently funded by the developer during this early phase of operation.

    To support ongoing maintenance and service delivery as usage grows, two paid plans are planned, each with a 14-day free trial:

    - **Academic**, for students and teachers with a university email address: **$8/month** or **$80/year**, tax included.
    - **Professional**: **$25/month** or **$250/year**, plus tax where it applies.

    Prices are in US dollars. The payment page may show them in your local currency.

    The start of paid plans will be announced at least 30 days in advance, and existing users will receive clear notice before any charge applies. See [Plans and Subscription](subscription.md) for details.

## Configuration

Brinkpy CLI uses YAML profile files to configure run parameters across `analyze`, `design`, and `simulate`, including reliability methods, plotting options for the limit state function (LSF) and the reliability-based failure assessment diagram (RFAD), and reporting outputs.

For profile workflows and command usage, see [Profiles](profiles/index.md).
For complete option keys and defaults, see [Profile Options Reference](profiles/profile-reference.md).

## Authentication

Brinkpy CLI authenticates automatically the first time you run any command. If no valid token is found, you will be prompted to log in before the command proceeds.

Before your first run, Brinkpy also asks you to accept the Terms of Service by typing `yes`, and again only when the terms change.

For manual authentication and status checks, use `brinkpy user auth` and `brinkpy user id`.
See [Auth](auth.md) for full flow details and troubleshooting.

## Citing Brinkpy

If you use Brinkpy in journal papers, reports, theses, or other scholarly work, cite Brinkpy itself. Additionally, cite the underlying reliability methods (FORM, SORM, Monte Carlo, etc.) based on relevant academic sources in your field.

- Carrasco, C. (2026). *Brinkpy CLI*. Zenodo. <https://doi.org/10.5281/zenodo.23752820>

Include the exact Brinkpy version used in your work. For version-specific DOI citations, use the corresponding Zenodo release record.

## Contact

To report a bug, or to suggest a feature, a method, an example problem, or a change to the documentation, open an [issue on GitHub](https://github.com/BrinkPy/brinkpy-cli/issues). See [Contributing](https://github.com/BrinkPy/brinkpy-cli/blob/main/CONTRIBUTING.md) for what to include. Issues are public, so don't include passwords, tokens, or private data.

For questions, your account or subscription, or anything private, write to [brinkpy.app@gmail.com](mailto:brinkpy.app@gmail.com).
