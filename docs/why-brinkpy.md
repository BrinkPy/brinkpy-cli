---
description: "Why use Brinkpy when AI can write reliability code: checks on every run, many methods from one problem file, and verification against published results."
---

# Why Use Brinkpy

Every result Brinkpy produces can, in principle, be reproduced with general scientific libraries and your own code. A first-order reliability method (FORM) analysis of a simple problem takes a few dozen lines with SciPy. Scripts like that are easier than ever to write, including with AI assistants.

The harder question is whether the number is right. A script that runs and returns a reasonable-looking reliability index is not the same as a result you can trust. In reliability analysis, a wrong answer rarely looks wrong. Brinkpy is built around that problem.

## Checks on Every Run

Brinkpy checks the problem and the solution, not only the arithmetic:

- **Problem validation.** Before any analysis, Brinkpy checks the stochastic variable definitions and the output of the limit state function, and reports how many function calls the check needed.
- **Derivative checks.** When the limit state function returns its gradient or Hessian, Brinkpy compares them with finite differences before using them. The same applies to the derivatives of design objective and constraint functions. A wrong derivative is one of the most common errors in hand-written reliability code, and it can lead the solver to the wrong point without any sign of failure. See [Derivative Checking](profiles/profile-reference.md#derivative-checking).
- **Bounds and constraints handled by the solver.** Variable bounds, truncated distributions, and constraints on functions of the variables are passed to the solver as constraints. Brinkpy reports which limits are active at the solution and how strongly they affect the result. A constraint can, for example, keep the search inside the range where a fitted limit state function is valid, as in the [pipeline corrosion example](problem-authoring/design/stochastic-constraints.md). See [Bounds and Truncation](problem-authoring/index.md#bounds-and-truncation) and [Constraints on Stochastic Variables](problem-authoring/index.md#constraints-on-stochastic-variables).
- **Diagnostic notes.** Each run reports notes about anything that deserves attention, such as non-finite limit state function values, the cost of building an importance sampling proposal, or Markov chain Monte Carlo (MCMC) convergence statistics.

## Details That Are Easy to Miss

Some mistakes in reliability code produce no error message, only a wrong number. Brinkpy handles them in every run. A few examples:

- **Scaling of the limit state function.** Optimizers stop when the constraint g = 0 is met within an absolute tolerance, so the units of g matter. With g in very small units, a search can accept any point, even the origin, as lying on the limit state surface. Brinkpy divides g by its rate of change in standard normal space, which makes the tolerances distances in that space, whatever the units, without moving the surface. A design with a reliability target uses the same idea for its reliability constraint. It divides g by its rate of change near the limit state surface and checks that rate again at the optimum, so the design meets the target within its tolerance from any starting design.
- **The sign of the reliability index.** β is a distance, so code that takes the length of the design point vector always reports a positive value. When the mean point already lies in the failure region, β is negative and the probability of failure is above 0.5. Brinkpy gives β its sign from the limit state function at the median.
- **Importance sampling with bounds.** When the variables have bounds or constraints, the samples outside them can be removed. Plain Monte Carlo then answers the question: of the cases within the bounds, what share fails? Importance sampling draws its samples near the failure region instead of across the whole distribution, so the same removal answers a different question: what share of all cases fails and is also within the bounds? The two answers differ by the share of cases within the bounds. Brinkpy estimates that share from a separate sample of the variables and divides by it, so both methods report the probability of failure among the cases within the bounds. That sample doesn't call the limit state function, only the bounds and any constraint functions, so it adds little to the cost of the run even when the limit state function is expensive.
- **Precision in the tails.** The search for the design point can try points far in the tails of the distributions, even when the design point itself isn't there. Code that transforms a variable with Φ⁻¹(F(x)) loses the upper tail beyond about 8 standard deviations, where F(x) rounds to exactly 1, and the search then stalls or fails without saying why. Brinkpy uses the probability of exceeding x in the upper tail, computed directly rather than as 1 − F(x), so the transformation stays accurate in both tails.
- **Variables with no influence.** SORM rotates the standard normal space so that one axis points to the design point, and builds the rotation with the Gram–Schmidt process from the direction of the design point. When a variable has no effect at the design point, for example one that a system component doesn't use, that process can fail or produce invalid values. Brinkpy perturbs the direction slightly (about 10⁻⁸) and reports it in a note.

## Many Methods, One Problem File

The same problem file runs with every method, under the same conventions for signs, transformations, and results:

- FORM, and the second-order reliability method (SORM) with ten approximations, including the second-order saddlepoint approximation (SOSPA) and the inverse fast Fourier transform (IFFT) method.
- Inverse FORM and Inverse SORM for reliability-targeted design values and partial factors.
- Reliability-based design optimization with an objective function and constraints.
- Monte Carlo simulation, with importance sampling proposals built by kernel density estimation, Gaussian mixtures, MCMC, or a normal distribution at the design point.
- Plots of the probability density functions, the limit state function, and the reliability-based failure assessment diagram (RFAD).
- Correlated and non-normal variables through the Nataf transformation.

Comparing methods on the same problem, for example FORM against several SORM approximations and Monte Carlo, takes a change of command flags or profile options, not new code.

## Verification

Brinkpy is verified against published results. Every [packaged example](examples.md) taken from a paper or book, and a larger set of problems from the literature, was checked against the results in that source, and the made-up `LinearSeriesCalibration` against an exact solution. The results agree, or the example's page explains the difference. These problems are part of the test suite of the Brinkpy API, which is run before every update of the API is deployed, so a change that breaks a known answer is caught before it reaches users.

## Reproducible Results

Each run saves a copy of the problem file, the profile with every setting used and the command of the run, a request ID, and the results in Excel and JSON files, with a PDF of the plots when the run makes them. Another person can rerun the same problem with the same settings, or check exactly how a result was produced. See [CLI Result Files](cli/results-files.md).

## Who Benefits Most

- **Students and instructors** can focus on the methods and the results instead of debugging an implementation. The [walkthrough examples](problem-authoring/index.md#how-this-section-is-organized) use problems from standard textbooks.
- **Researchers** can compare methods on the same problem and cite a fixed, versioned tool. See [Citing Brinkpy](index.md#citing-brinkpy).
- **Engineers** who need reliability results but not a reliability code of their own get a checked implementation without writing one.
