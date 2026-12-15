---
title: "Design Problem Definition"
description: "How to define a Brinkpy design problem, for partial factor calibration with inverse FORM or inverse SORM, or for reliability-based design optimization with an objective."
---

# Design Problem Definition

This section covers problem definition for the `design` command. Design problems extend the base problem dictionary with `DesignProblem` keys. The `design` command has two workflows, and Brinkpy chooses one automatically from the `DesignProblem` keys. See [Design Keys Reference](design-keys.md) for the keys each workflow requires.

| | Calibration with Inverse FORM or Inverse SORM | Objective optimization |
|---|---|---|
| Brinkpy runs it when | `DesignProblem` has no `DesignObjectiveFunction` | `DesignProblem` defines a `DesignObjectiveFunction` |
| Computes | Partial factors and design point values that reach the target reliability | Design variable values that minimize the objective while reaching the target reliability |
| Use it for | Partial factors for design codes and standards, load and resistance factors, or back-calculating characteristic values | Minimizing cost, weight, or another performance measure, with reliability as a constraint |
| Target reliability | `TargetBeta` or `TargetPf` | `TargetBeta` or `TargetPf`, as a constraint |
| With `--use-sorm` | Inverse SORM instead of Inverse FORM | SORM instead of FORM for the reliability constraint |
| Packaged examples | `CantileverBeamCalibration`, `FoundationSettlementDesign`, `LinearSeriesCalibration` | `CantileverBeam`, `CorrodedPipeBurst`, `Ji1`, `Ji2`, `MemberDesignDeadLive`, `ShortColumn`, `TravelTimeDesign` |
| Worked example | [Inverse FORM Example](inverse-form.md), [Systems Calibration Example](../systems/calibration.md) | [Objective Optimization Example](optimization.md) |

See [Packaged Examples](../../examples.md) for how to copy the examples into your project folder.

## Design Documentation Layout

- [Design Keys Reference](design-keys.md): full `DesignProblem` dictionary reference and validation rules.
- [Inverse FORM Example](inverse-form.md): a worked Inverse FORM example with multiple design cases (`FoundationSettlementDesign`).
- [Objective Optimization Example](optimization.md): worked objective optimization example (`MemberDesignDeadLive`) including additional optimization keys.
- [Random Design Parameters Example](random-design-parameters.md): how to model a design parameter that is also a random variable (`Ji1`), with limitations and exceptions.
- [Stochastic Variable Constraints Example](stochastic-constraints.md): how to keep the search for the design point inside the range where the limit state function is valid, with constraints on the stochastic variables (`CorrodedPipeBurst`), including a Monte Carlo run.
- [Design Constraints Example](design-constraints.md): a design whose optimum lies on a bound, and the same design with a constraint on the design variables, which becomes the active limit (`ShortColumn`).

## Notes On Cases

- A design problem can define a single default case or multiple named cases.
- This applies to both workflows: Inverse FORM and objective optimization.
- If `DesignProblem.cases` is omitted, Brinkpy creates a `default` case from the top-level `StochasticVariables` definition.
- Multi-case definitions are useful when target reliability remains fixed but statistical definitions or design context vary per scenario.
- Packaged examples with multiple cases: `FoundationSettlementDesign` (Inverse FORM) and `CorrodedPipeBurst` (objective optimization).
