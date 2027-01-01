---
description: "The meaning of each column in the Results worksheet of the Brinkpy Excel result file, for FORM, SORM, Monte Carlo, design, and system results."
---

# Results Tables Reference

This page explains the columns of the tables in the `Results` worksheet of the Excel result file. The worked example pages in this section show these tables for specific runs and link here for the column meanings.

For where result files are saved and what each file contains, see [Result Files](../cli/results-files.md).

The example pages omit some columns to keep their tables readable: `lb`, `ub`, and `truncated` of the stochastic variables, `param1`, `param2`, and `z` in the FORM tables, and some Lagrange multiplier columns (each page's note says which). Your own result files always include them.

## How to Use This Page

The `Results` worksheet starts each table with a heading. Find the heading in the table below, or search this page for the column name.

<div class="wrap-first-column" markdown>

| Heading in the worksheet | Section on this page |
|---|---|
| `Deterministic variables data:` | [Deterministic Variables](#deterministic-variables) |
| `System results:` | [System Results](#system-results), followed by [Component Correlations](#component-correlations) and, for some systems, [Cut Sets](#cut-sets) and [Groups of Components That Fail Together](#groups-of-components-that-fail-together) |
| `Component ... results:` | The FORM and SORM tables of one component of a system (see [FORM](#form) and [SORM](#sorm)), or its Inverse FORM tables in a calibration (see [Calibration of a Series System](#calibration-of-a-series-system)) |
| `FORM results:` | [FORM Results](#form-results), also used for the FORM results at the optimum of a design |
| `Stochastic variables data and design point results from FORM:` | [Stochastic Variable Inputs and FORM Design Point Outputs](#stochastic-variable-inputs-and-form-design-point-outputs), followed by [Correlations](#correlations) when the problem defines them |
| `Stochastic variables constraints results from FORM:` | [Stochastic Variables Constraints](#stochastic-variables-constraints) |
| `SORM results:` | [SORM Results](#sorm-results) |
| `SORM limit state function fit parameters:` | Values that depend on the SORM method (see [SORM Results](#sorm-results)) |
| `Monte Carlo results:` or `Monte Carlo results (with importance sampling):` | [Monte Carlo Results](#monte-carlo-results), followed by [Monte Carlo Variable Statistics and Correlations](#monte-carlo-variable-statistics-and-correlations) |
| `Stochastic variables data:` | [Stochastic Variables Definition](#stochastic-variables-definition) |
| `Importance sampling method-specific results (...):` | [Importance Sampling Method-Specific Results](#importance-sampling-method-specific-results) |
| `Design results:` | [Design Results](#design-results), followed by the tables of each design case under `Design case '...':` |
| `Inverse FORM results:` | [Inverse FORM Results](#inverse-form-results) |
| `Design point stochastic variables result:` | [Design Point Stochastic Variables](#design-point-stochastic-variables) |
| `Stochastic variables data and design point results from Inverse FORM:` | [Inverse FORM Stochastic Variables](#inverse-form-stochastic-variables) |
| `Stochastic variables constraints results from Inverse FORM:` | [Inverse FORM Stochastic Variables Constraints](#inverse-form-stochastic-variables-constraints) |
| `Load and resistance partial factors:` | [Load and Resistance Partial Factors](#load-and-resistance-partial-factors) |
| `Design data:` | [Objective Optimization: Design Data](#objective-optimization-design-data), or [Inverse SORM: Design Data](#inverse-sorm-design-data) for a calibration with `--use-sorm` |
| `Design variables result:` | [Objective Optimization: Design Variables Result](#objective-optimization-design-variables-result) |
| `Design constraints result:` | [Objective Optimization: Design Constraints Result](#objective-optimization-design-constraints-result) |

</div>

The `bnds_mult` and `constr_mult` columns appear in several tables, with a different scaling in each. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints).

## Deterministic Variables

| Column | Meaning |
|---|---|
| `var_name` | Deterministic variable name |
| `value` | Value from the problem file |

In objective optimization, the table leaves out the design variables, because their values are results of the run (see [Objective Optimization: Design Variables Result](#objective-optimization-design-variables-result)). A note under the table names them. When every deterministic variable is a design variable, the worksheet has no deterministic variables table.

## FORM

### FORM Results

| Column | Meaning |
|---|---|
| `beta` | Reliability index (β). |
| `pf` | Probability of failure. |
| `beta_count` | Number of calls to the function that calculates β. |
| `hbeta_count` | Number of calculations of the Hessian of β. |
| `lsf_count` | Number of limit state function calls. |
| `glsf_count` | Number of limit state function gradient calculations. |
| `hlsf_count` | Number of limit state function Hessian calculations. |
| `nit` | Number of iterations used by SciPy's `minimize` function. |
| `min_tries` | Number of attempts to find a solution. When an attempt fails, Brinkpy tries again from a new random starting point. For a smooth function with bounds or constraints, an attempt can also succeed with a result that Brinkpy judges not yet accurate enough. Brinkpy then restarts the optimizer from that result, as many times as needed, and each restart counts as an attempt. So a `min_tries` above 1 doesn't by itself mean an attempt failed. The profile option `max_minimize_attempts` limits the total number of attempts (see [General Reliability Settings](../profiles/profile-reference.md#general-reliability-settings)). |
| `min_method` | Optimizer used. For a non-smooth function it is SciPy's [`COBYQA`](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-cobyqa.html). For a smooth function, Brinkpy uses SciPy's [`trust-constr`](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-trustconstr.html), and the column shows the algorithm `trust-constr` chose: `equality_constrained_sqp` when the problem has only equality constraints, such as the `g = 0` constraint of FORM, or `tr_interior_point` when it also has bounds or inequality constraints. See [Smooth and Non-Smooth Functions](index.md#smooth-and-non-smooth-functions). |
| `lsf_mult` | Lagrange multiplier of the constraint `g = 0` at the design point. FORM minimizes β², so its absolute value is 2β / \|∇ᵤg\|, where \|∇ᵤg\| is the length of the gradient of the limit state function in standard normal space: about how much β² changes when the failure limit moves by one unit of the limit state function. It is empty when Brinkpy uses `COBYQA`, for a non-smooth function. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints) for the multipliers of bounds and constraints. |

### Stochastic Variable Inputs and FORM Design Point Outputs

The design point, also called the most probable point (MPP), is the point of the limit state surface closest to the origin in standard normal space: the most likely combination of values at which failure occurs. Its distance from the origin is the reliability index β. Inverse FORM reports the design point at the target reliability index (see [Inverse FORM Stochastic Variables](#inverse-form-stochastic-variables)).

| Column | Meaning |
|---|---|
| `var_name` | Stochastic variable name. |
| `var_type` | Distribution type. |
| `mean`, `std` | Mean and standard deviation of the distribution. For a truncated variable, of the distribution before truncation, as entered in the problem (see [Bounds and Truncation](index.md#bounds-and-truncation)). |
| `skewness` | Skewness of a generalized extreme value variable defined by its moments, as entered in the problem. Present only when the problem has a generalized extreme value variable, and empty for one defined by its natural parameters and for the other variables. |
| `param1`, `param2` | Natural parameters of the distribution. For a truncated variable, of the distribution before truncation. For a variable with a threshold, of the distribution before the shift. |
| `param3` | Shape `ξ` of a generalized extreme value variable, as entered or as computed from its skewness (see [Generalized Extreme Value Distribution](index.md#generalized-extreme-value-distribution)). Present only when the problem has a generalized extreme value variable, and empty for the other variables. |
| `threshold` | The threshold of the variable, the lower end of its range (see [Threshold](index.md#threshold)). Present only when the problem uses the `threshold` key, and empty for a variable whose distribution doesn't take one. |
| `lb`, `ub` | Lower and upper bounds of the variable. If the problem does not define them, they are the natural bounds of the distribution, for example `0` and `inf` for a lognormal variable, the threshold instead of `0` for a variable with one, and `-inf` and `inf` for a normal variable. |
| `truncated` | Whether the distribution is truncated to `[lb, ub]`. If the problem does not define it, the default is `False`. |
| `x` | Design point in real space. |
| `z` | Design point in correlated standard normal space, the intermediate step between `x` and `u` in the Nataf transformation. |
| `u` | Design point in (uncorrelated) standard normal space. |
| `alpha` | Direction cosines of the design point (the alpha vector). |
| `importance` | Importance factors: the alpha vector transformed to real space and normalized to unit length (the γ vector in Equation 10 of Kim and Song, 2018, [→](https://doi.org/10.1016/j.ress.2018.01.005)). |
| `bnds_mult` | For an active bound, about how much the reliability index changes per unit change in the bound, in the variable's own units. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints). |

### Correlations

The problem defines the correlations between stochastic variables in real space, with one of two keys of `StochasticVariables` (see [`StochasticVariables` Keys](index.md#stochasticvariables-keys)):

- `cor_list`: a list of `[var_1, var_2, value]` entries, for example `"cor_list": [["Y", "Z", 0.4]]` in [`BeamPlasticMomentCorrelated.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/BeamPlasticMomentCorrelated.py).
- `cor`: the full n × n correlation matrix, in the same variable order as `name`, as in [`FootingBearingCapacity.py`](https://github.com/BrinkPy/brinkpy-cli/blob/main/brinkpy/examples/problems/FootingBearingCapacity.py).

FORM transforms the variables to standard normal space with the Nataf transformation, which changes the correlations. The result file reports both:

| Column | Meaning |
|---|---|
| `var 1`, `var 2` | The pair of correlated variables. |
| `cor_x` | The correlation defined in the problem, in real space (an input). |
| `cor_z` | The equivalent correlation in standard normal space, calculated by the Nataf transformation (a result). It differs from `cor_x` for a pair in which at least one variable is not normal or is truncated (see [Bounds and Truncation](index.md#bounds-and-truncation)). When every correlated pair consists of normal variables that are not truncated, the two are equal and the results show only `cor_x`. |

The Excel file shows the correlations in one of two layouts, depending on their size:

- As columns of the variable table, when the correlation matrices fit in six columns: up to five variables with `cor_x` only, or two variables with `cor_x` and `cor_z`. Each matrix starts with a `cor_x` or `cor_z` column with the row variable's name, followed by one column per variable.
- Otherwise, as the table above, with one row per correlated pair.

When no variables are correlated, neither appears.

### Stochastic Variables Constraints

This table appears when `StochasticVariables` defines `constraints` (see [Constraints on Stochastic Variables](index.md#constraints-on-stochastic-variables)). It has one row per output of each constraint function, evaluated at the design point.

| Column | Meaning |
|---|---|
| `constr_name` | Name of the constraint function. |
| `constr_row` | Output number within the constraint function, starting at 1. A function that returns one value has only row 1. |
| `lb`, `ub` | Lower and upper limits of that output, from the problem file. If the constraint leaves one out, the default is `-inf` or `inf`. |
| `value` | Value of that output at the design point. |
| `constr_count` | Number of calls to the constraint function. It appears once per function, on its first row. |
| `constr_mult` | For an active limit, about how much the reliability index changes per unit change in the limit, in the units of the constraint's output. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints). |

## SORM

### SORM Results

| Column | Meaning |
|---|---|
| `beta` | Reliability index (β) from SORM. |
| `pf` | Probability of failure from SORM. |
| `minR`, `Ravg`, `maxR` | Minimum, average, and maximum radius of curvature of the limit state surface at the design point. A curvature below 10⁻⁶ in absolute value is 0 to rounding, for example in the direction of a variable that a system component doesn't use. Brinkpy treats it as flat: its radius is infinite (`inf`), and `lsf_class` ignores it. |
| `minabsR` | Smallest absolute radius of curvature. |
| `Ks` | Sum of the curvatures. |
| `lsf_class` | Shape classification of the limit state surface (for example, `Convex ellipsoid`). |
| `sor_method` | SORM method used (profile option `sor_method`). |
| `sor_approximation` | SORM approximation used (profile option `sor_approximation`). |
| `sor_fit_method` | Fit method used (profile option `sor_fit_method`). |
| `fit_radius` | Distance from the design point to the sampled points, in every direction, when fitting the limit state surface by points. Used when `sor_fit_method` is `Kiureghian` or `ZhaoPF`. |
| `ifft_n` | Number of points used in the inverse fast Fourier transform (IFFT). Used when `sor_method` is `IFFT`. It can be larger than the profile option `ifft_n`, because Brinkpy increases the number of points (up to 2^16) when the characteristic function has not decayed enough at its tail for an accurate probability of failure. |
| `lsf_count` | Number of limit state function calls during SORM. |

The worksheet also includes a table titled `SORM limit state function fit parameters:`. Its columns depend on the SORM options. The most common ones are:

| Column | Meaning |
|---|---|
| `a0` | Constant term of the second-order Taylor expansion of the limit state function at the design point. |
| `gamma` | Linear terms of the expansion, one per stochastic variable. |
| `lambda` | Second-order terms of the expansion, one per stochastic variable. |
| `k` | Principal curvatures of the limit state surface at the design point, one fewer than the number of stochastic variables. When `sor_approximation` is `Taylor2`, they appear only if the profile option `force_curvatures` is `true`. |

The [`sor_approximation`](../profiles/profile-reference.md#sorm-references) entry gives the equations that use these values. The expansion has no cross terms, G ≈ a0 + Σ γᵢ yᵢ + Σ λᵢ yᵢ², where the yᵢ are standard normal variables. `a0`, `gamma`, and `lambda` appear when `sor_fit_method` is `ZhaoPF`, or when `sor_method` is `IFFT` and `sor_approximation` is `Taylor2`. With `ZhaoPF`, the yᵢ are the independent standard normal variables and the terms are fitted through points around the design point, as in Zhao and Ono (1999b). Otherwise, the yᵢ are rotated so that the second-order terms have no cross products, and the expansion is scaled by the length of the gradient at the design point, as in Tvedt (1990), Appendix I.

When `sor_method` is `SOSPA_L` or `SOSPA_H`, the table also includes the saddlepoint approximation values:

| Column | Shown for | Meaning |
|---|---|---|
| `at_mean` | `SOSPA_L`, `SOSPA_H` | `true` when the mean of the second-order approximation of the limit state function is at the failure limit or close to it. The formulas below for the probability of failure then divide by numbers near zero that cancel, so Brinkpy uses their limit at the mean instead, Equation 5 of Chen and Giles (2008) for `SOSPA_L` and Equation 16 for `SOSPA_H`. For `SOSPA_L`, it does so when the absolute value of `wh` or `uh` is below about 1.5 × 10⁻⁸. For `SOSPA_H`, it does so already when the absolute value of `wh` is below 10⁻³, because rounding errors make its higher-order correction inaccurate sooner. The probability of failure changes by less than 0.1% across that range. |
| `ts` | `SOSPA_L`, `SOSPA_H` | Saddlepoint t̂, the solution of the saddlepoint equation K′(t) = y (Chen and Giles, 2008, Equation 4). K is the cumulant generating function of the second-order approximation of the limit state function, and y is the failure limit. With `sor_approximation: Taylor2`, the approximation is that of the limit state function divided by the length of its gradient at the design point, so `ts` doesn't depend on the units of the limit state function. |
| `wh` | `SOSPA_L`, `SOSPA_H` | ŵ = sgn(t̂) √(2 [t̂ y − K(t̂)]) (Equation 2). With `uh`, it gives the Lugannani–Rice probability of failure, pf ≈ Φ(ŵ) + φ(ŵ) (1/ŵ − 1/û) (Equation 1), where Φ and φ are the standard normal cumulative distribution function and probability density function. |
| `uh` | `SOSPA_L`, `SOSPA_H` | û = t̂ √K″(t̂) (Equation 3). |
| `E3`, `E4` | `SOSPA_H` | Standardized derivatives of the cumulant generating function at the saddlepoint, Eᵣ = K⁽ʳ⁾(t̂) / [K″(t̂)]^(r/2) (Equation 5). `SOSPA_H` adds the higher-order correction of Daniels (1987) to the Lugannani–Rice formula, which uses `E3` and `E4` (Equation 15). When `at_mean` is `true`, they are evaluated at t = 0 instead, where they are the skewness and excess kurtosis of the approximation. |
| `E5` | `SOSPA_H` when `at_mean` is `true` | E₅ at t = 0, used with `E3` and `E4` in the formula at the mean (Equation 16). Equation 16 as printed has two errors: it divides by 2π instead of √(2π), and its last term has E₃² instead of E₃³. Brinkpy uses the corrected form, which follows from the Edgeworth expansion at the mean and matches the √(2π) of Equation 5. |

References for the SORM tables:

- Zhao, Y.-G., and Ono, T. (1999b). New approximations for SORM: Part 2. *Journal of Engineering Mechanics*, 125(1), 86–93. [→](https://ascelibrary.org/doi/10.1061/%28ASCE%290733-9399%281999%29125%3A1%2886%29)
- Tvedt, L. (1990). Distribution of quadratic forms in normal space: Application to structural reliability. *Journal of Engineering Mechanics*, 116(6), 1183–1197. [→](https://ascelibrary.org/doi/10.1061/%28ASCE%290733-9399%281990%29116%3A6%281183%29)
- Chen, Q., and Giles, D. E. (2008). General saddlepoint approximations: Application to the Anderson-Darling test statistic. *Communications in Statistics – Simulation and Computation*, 37(4), 789–804. [→](https://doi.org/10.1080/03610910701730141)
- Daniels, H. E. (1987). Tail probability approximations. *International Statistical Review*, 55(1), 37–48. [→](https://doi.org/10.2307/1403269)

## Monte Carlo

### Monte Carlo Results

| Column | Meaning |
|---|---|
| `beta` | Reliability index (β) corresponding to the estimated probability of failure. |
| `pf` | Estimated probability of failure. |
| `cv` | Coefficient of variation of the estimated probability of failure. |
| `max_cv` | Target coefficient of variation (profile option `mc_max_cv`). |
| `size` | Total number of samples. |
| `%_removed` | Percentage of samples removed from the statistics. A sample is removed when the limit state function returns a value that is not a finite real number (NaN, Inf or complex), which can happen when a sampled variable becomes NaN or Inf during the transformation from standard normal space to real space. When the profile option `mc_remove_oob` is `true`, a sample is also removed when it falls outside the bounds (`lb`, `ub`) of a stochastic variable or violates a constraint on the stochastic variables. Brinkpy reports the share removed by each constraint in a note. |
| `cycles` | Number of sampling cycles. |
| `auto_size` | Whether the sample size was chosen automatically (profile option `mc_n` is `null`). |
| `mc_with_is` | Whether importance sampling was used. |

With importance sampling, more columns appear. Which ones depend on the proposal method (profile option `is_method`):

| Column | Shown for | Meaning |
|---|---|---|
| `method` | All methods | Importance sampling proposal method: `kde`, `mixture`, `mpp_normal`, or for Markov chain Monte Carlo (MCMC) `mcmc+kde` or `mcmc+mixture`, which adds the fitting method (profile option `is_mcmc_fit_method`) |
| `bandwidth` | `kde`, `mcmc+kde` | Kernel density estimation (KDE) bandwidth used for the proposal distribution (profile option `is_kde_bandwidth`) |
| `fit_samples` | `kde`, `mixture` | Number of samples used to fit the proposal distribution (profile option `is_fit_samples`) |
| `components` | `mixture` | Number of Gaussian mixture components (profile option `is_mixture_components`) |
| `chains` | `mcmc` | Number of MCMC chains (profile option `is_mcmc_chains`) |
| `length` | `mcmc` | Number of samples kept from each chain, after burn-in and thinning (profile option `is_mcmc_chain_length`) |
| `burn_in` | `mcmc` | Number of initial steps discarded from each chain (profile option `is_mcmc_burnin`) |
| `thinning` | `mcmc` | Thinning interval: after burn-in, every `thinning`-th step of each chain is kept (profile option `is_mcmc_thinning`) |

The `mpp_normal` method adds no columns to this table. Its proposal distribution is a normal distribution centered at the design point (the most probable point, MPP), so Brinkpy first runs FORM to find it, and the worksheet also includes a [FORM Results](#form-results) table. For a system, the proposal is a mixture of normal distributions centered at the design points of the system (see [Design Points of a System](#design-points-of-a-system)).

### Stochastic Variables Definition

| Column | Meaning |
|---|---|
| `var_name`, `var_type` | Stochastic variable name and distribution type. |
| `mean`, `std` | Mean and standard deviation of the distribution. For a truncated variable, of the distribution before truncation, as entered in the problem (see [Bounds and Truncation](index.md#bounds-and-truncation)). |
| `skewness` | Skewness of a generalized extreme value variable defined by its moments, as entered in the problem. Present only when the problem has a generalized extreme value variable, and empty for one defined by its natural parameters and for the other variables. |
| `param1`, `param2` | Natural parameters of the distribution. For a truncated variable, of the distribution before truncation. For a variable with a threshold, of the distribution before the shift. |
| `param3` | Shape `ξ` of a generalized extreme value variable, as entered or as computed from its skewness (see [Generalized Extreme Value Distribution](index.md#generalized-extreme-value-distribution)). Present only when the problem has a generalized extreme value variable, and empty for the other variables. |
| `threshold` | The threshold of the variable, the lower end of its range (see [Threshold](index.md#threshold)). Present only when the problem uses the `threshold` key, and empty for a variable whose distribution doesn't take one. |
| `lb`, `ub` | Lower and upper bounds of the variable. If the problem does not define them, they are the natural bounds of the distribution, for example `0` and `inf` for a lognormal variable, the threshold instead of `0` for a variable with one, and `-inf` and `inf` for a normal variable. |
| `truncated` | Whether the distribution is truncated to `[lb, ub]`. If the problem does not define it, the default is `False`. |

### Monte Carlo Variable Statistics and Correlations

| Column | Meaning |
|---|---|
| `var_name` | Stochastic variable name. |
| `mean`, `std` | Mean and standard deviation of the samples. For a truncated variable, these are after truncation, so they differ from the entered `mean` and `std`, and a note below the table names the truncated variables. With importance sampling, a note below the table says that the statistics differ from the original distributions. |
| `%_oob` | Percentage of that variable's samples outside its bounds. |
| `cor_x` and the columns after it | The sample correlation matrix, in real space. `cor_x` repeats the row variable's name, and each following column is named after a variable. Each cell is the sample correlation between the row variable and the column variable. |

With importance sampling, these statistics describe the samples drawn from the proposal distribution, so they do not match the original input distributions.

### Importance Sampling Method-Specific Results

For the `mixture` and `mcmc` methods, and for `mpp_normal` with a system, the worksheet adds a section titled **Importance sampling method-specific results**, followed by the method name. The `kde` method does not add this section, nor does `mpp_normal` with one limit state function.

#### Design Points of a System

With `mpp_normal` and a system problem, the section describes the mixture of standard normal distributions centered at the design points of the system: the design point of each component for a series system, the joint design point of all the components for a parallel system, and the design point of each cut set for cut sets. Each column after `var_name` is a design point, named after its component or after the components of its cut set, such as `g1 and g3`. See the [Systems Simulate Example](systems/simulate.md).

| Table | Meaning |
|---|---|
| Weight (per design point) | Weight of each design point in the mixture, proportional to its probability of failure from FORM, or from SORM if the run includes it. The weights add up to 1. |
| Design points on the u-space (centers of the standard normals) | Each design point in standard normal space (u-space), one column per design point. |

#### Gaussian Mixture Components

With `mixture`, the section describes the fitted Gaussian mixture. Columns `1`, `2`, and so on are the mixture components.

| Table | Meaning |
|---|---|
| Weight (per mixture component) | Weight of each component in the mixture. The weights add up to 1. Components with very small weights contribute almost nothing to the proposal distribution. |
| Mean on the u-space | Mean of each component for each variable, in standard normal space (u-space). |
| Std on the u-space | Standard deviation of each component for each variable, in u-space. |
| Mean on the x-space, Std on the x-space | The same values transformed to the original variable space (x-space), for diagnostics. |

#### MCMC Diagnostics

With `mcmc`, the section has one table of statistics for the norm of the MCMC samples in u-space, that is, each sample's distance from the origin. The statistics are calculated with [ArviZ](https://www.arviz.org/), and the convergence measures follow [Vehtari et al. (2021)](https://doi.org/10.1214/20-BA1221).

| Column | Meaning |
|---|---|
| `mean`, `sd` | Mean and standard deviation of the sample norms. |
| `eti89_lb`, `eti89_ub` | Lower and upper limits of the 89% equal-tailed interval of the sample norms. |
| `ess_bulk` | Effective sample size for the center of the distribution: the number of independent samples that would give the same precision as the correlated MCMC samples. |
| `ess_tail` | Effective sample size for the tails of the distribution. |
| `r_hat` | Convergence measure that compares the variation within each chain to the variation between chains. Values close to 1 mean the chains agree. Values below 1.01 are often recommended. |
| `mcse_mean`, `mcse_sd` | Monte Carlo standard errors of `mean` and `sd`. |

Brinkpy reports these values but does not enforce a limit. The chains start from points spread over the failure region: Brinkpy draws candidate points with a Latin hypercube sample, which covers the standard normal space evenly, and moves each one into the failure region (see the [MCMC references](../profiles/profile-reference.md#importance-sampling-references)). When the failure region has several separate parts at different distances from the origin, chains that start in different parts can stay there, and `r_hat` then stays above 1 however long the chains run, as in the [Dai 1 MCMC run](systems/simulate.md#second-proposal-mcmc) of the Systems Simulate example. That alone doesn't make the result wrong. The MCMC samples only build the proposal distribution, and the coefficient of variation `cv` in the [Monte Carlo Results](#monte-carlo-results) measures the precision of the probability of failure. If `r_hat` is high because a chain drifts or moves slowly (see the trace plots), or the effective sample sizes are too low, increase `is_mcmc_chain_length`, `is_mcmc_burnin`, or `is_mcmc_chains` in the profile and run again.

`r_hat` also can't show whether the chains found every part of the failure region. Parts at about the same distance from the origin give similar norms, so they don't raise `r_hat`. The **MCMC: Samples by Chain** figures show which part each chain sampled, with one color per chain (see [`ISplot`](index.md#isplot)). In the [AuBeck2 run](systems/simulate.md#second-problem-aubeck2-a-component-with-two-design-points), the chains split over three parts of the failure region, all about 5 from the origin, and `r_hat` stays close to 1.

## Design

### Design Results

| Column | Meaning |
|---|---|
| `target_beta`, `target_pf` | The reliability target. The problem defines one (`TargetBeta` or `TargetPf`), and Brinkpy calculates the other. |

For Inverse FORM, the workbook then repeats the tables below for each design case, under a heading with the case name (`Design case 'default'` when `DesignProblem` defines no `cases`). The example pages combine the cases into one table with a `case` column.

### Inverse FORM Results

| Column | Meaning |
|---|---|
| `beta`, `pf` | Distance of the design point from the origin in standard normal space, and the corresponding probability of failure. Inverse FORM constrains this distance to the target, so `beta` equals `target_beta`. It is the reliability index of the design only when `lsf_value` is close to zero. |
| `lsf_value` | Limit state function value at the design point. Inverse FORM finds the lowest value of the limit state function among all points at the target reliability index, so the sign shows whether the design meets the target. A value close to zero means the design meets the target exactly. A positive value means it exceeds the target, and a negative value means it falls short. |
| `bsr_mult` | Lagrange multiplier for the beta squared residual constraint. The optimizer requires the reliability index to match the target by driving the residual `beta`² − `target_beta`² to zero. |

The table also has the columns `lsf_count`, `glsf_count`, `hlsf_count`, `beta_count`, `hbeta_count`, `nit`, `min_tries`, and `min_method`, with the same meaning as in [FORM Results](#form-results).

### Design Point Stochastic Variables

| Column | Meaning |
|---|---|
| `var_name` | Stochastic variable name |
| `x` | Design point value |
| `fractile` | Fractile used for the characteristic value (from `fractiles`): the probability that the variable is at most its characteristic value (see [Core `DesignProblem` Keys](design/design-keys.md#core-designproblem-keys)) |
| `char_value` | Characteristic value, the variable's value at that fractile |
| `partial_factor` | Partial factor: `x` divided by `char_value` |

!!! note "Partial factor convention"
    Brinkpy computes every partial factor as the design point value divided by the characteristic value, for loads and resistances alike. Some textbooks (for example, Sørensen) divide the characteristic value by the design value for resistance variables, so a resistance factor reported by Brinkpy is the reciprocal of the textbook value.

### Inverse FORM Stochastic Variables

The Excel file also includes a table of the stochastic variables and the Inverse FORM design point. It has the same columns as [Stochastic Variable Inputs and FORM Design Point Outputs](#stochastic-variable-inputs-and-form-design-point-outputs), plus the correlation matrix when the problem defines correlations (see [Correlations](#correlations)). Only the meaning of `bnds_mult` differs:

| Column | Meaning |
|---|---|
| `bnds_mult` | For an active bound, about how much the limit state function at the design point changes per unit change in the bound, in the variable's own units. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints). |

### Inverse FORM Stochastic Variables Constraints

When `StochasticVariables` defines `constraints`, the Excel file also includes a constraints table for the Inverse FORM design point. It has the same columns as [Stochastic Variables Constraints](#stochastic-variables-constraints), evaluated at the design point. Only the meaning of `constr_mult` differs:

| Column | Meaning |
|---|---|
| `constr_mult` | For an active limit, about how much the limit state function at the design point changes per unit change in the limit, in the units of the constraint's output. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints). |

### Load and Resistance Partial Factors

This table appears only when the limit state function returns load and resistance values (`LSFreturnsLandR = True`). Brinkpy evaluates the load and resistance at the design point values and at the characteristic values.

| Column | Meaning |
|---|---|
| `Load` | Load at the design point divided by load at the characteristic values |
| `Resistance` | Resistance at the design point divided by resistance at the characteristic values |

### Inverse SORM: Design Data

With `--use-sorm`, the calibration of a single limit state function writes this `Design data:` table for each design case. Inverse SORM searches for a shift of the target reliability index: Inverse FORM runs at the shifted target, and SORM at the design point it finds must give `target_beta`.

| Column | Meaning |
|---|---|
| `beta_shift` | The shift found. Inverse FORM ran at `target_beta` + `beta_shift`. The shift corrects for the curvature of the limit state surface. |
| `target_beta`, `target_pf` | The reliability target, as in [Design Results](#design-results). |
| `actual_beta`, `actual_pf` | SORM reliability index and probability of failure at the final design point. They match the target when the search converged. |
| `use_sorm` | `true`, since Inverse SORM was used. |
| `beta_shift_count` | Number of shifts evaluated. Each one runs Inverse FORM and SORM. |
| `nit` | Number of iterations of the search for the shift, over all attempts. |
| `root_method` | Method of the search, from SciPy's `root_scalar` (`secant`). |
| `root_tries` | Number of attempts. After a failed attempt, Brinkpy starts again from a random pair of shifts. |

The Inverse FORM tables of an Inverse SORM run come from its last search, at `target_beta` + `beta_shift`. Their `beta` is that shifted distance, and their `bsr_mult` and `bnds_mult` belong to that search.

### Objective Optimization: Design Data

These tables appear when `DesignProblem` defines a `DesignObjectiveFunction`.

| Column | Meaning |
|---|---|
| `obj_value` | Value of the design objective function at the optimum. |
| `target_beta`, `target_pf` | The reliability target (`TargetBeta` or `TargetPf`). |
| `actual_beta`, `actual_pf` | The reliability reached at the optimum. |
| `use_sorm` | Whether SORM was used for the reliability constraint (`--use-sorm`). |
| `dof_count` | Number of design objective function calls. |
| `beta_count`, `nit`, `min_tries`, `min_method` | Same as in [FORM Results](#form-results). |
| `br_mult` | Lagrange multiplier for the reliability constraint. By default, Brinkpy uses the performance measure approach ([Tu, Choi, and Park, 1999](recommended-texts.md#reliability-based-design)): for each design, Inverse FORM finds the smallest value of the limit state function at a distance `target_beta` from the mean in standard normal space, and the optimizer drives that value to zero. Brinkpy scales the value so that, for a linear limit state function, it equals `beta` − `target_beta`. With `--use-sorm`, the constraint is `beta` − `target_beta`, with `beta` from SORM. |

### Objective Optimization: Design Variables Result

| Column | Meaning |
|---|---|
| `var_name` | Design variable name (from `DesignVariables`). |
| `opt_value` | Optimal value of the design variable. |
| `lb`, `ub` | Lower and upper bounds of the design variable (from `DesignProblem`). |
| `bnds_mult` | For an active bound, about how much the design objective function changes per unit change in the bound. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints). |

### Objective Optimization: Design Constraints Result

This table appears when `DesignProblem` defines `DesignConstraints` (see [Design Constraints](design/design-keys.md#design-constraints)). It has one row per output of each design constraint function, evaluated at the optimum.

| Column | Meaning |
|---|---|
| `constr_name`, `constr_row`, `lb`, `ub`, `value`, `constr_count` | Same as in [Stochastic Variables Constraints](#stochastic-variables-constraints), evaluated at the optimal design. |
| `constr_mult` | For an active limit, about how much the design objective function changes per unit change in the limit, in the units of the constraint's output. See [Lagrange Multipliers for Bounds and Constraints](#lagrange-multipliers-for-bounds-and-constraints). |

The **FORM Results (At Optimum)** table uses the same columns as [FORM Results](#form-results), evaluated at the optimal design.

## System

These tables appear only for a system problem (see [Systems: Overview and Keys](systems/index.md)). Its worksheet shows them first, before the results of the components. Each component then has its own section, headed with its name, such as `Component stress results:`, with the same [FORM](#form) and [SORM](#sorm) tables as a problem with one limit state function.

With importance sampling and the `mpp_normal` method, the Monte Carlo section of a system also describes the design points of the proposal distribution (see [Design Points of a System](#design-points-of-a-system)).

### System Results

| Column | Meaning |
|---|---|
| `beta` | Reliability index (β) of the system. |
| `pf` | Probability of failure of the system. |
| `use_sorm` | `true` when the components' probabilities of failure come from SORM, `false` when they come from FORM. |
| `logic` | System logic: `series`, `parallel`, or `cut_sets`. |
| `lsf_calls` | Number of calls to the limit state functions, for all components. In an analysis, it counts the whole run, including the derivative checks. In a design, it counts the calls of the design search, and the notes give those of the checks. When one function returns every component, one call counts once. This is the cost of the run. The `lsf_count` of each component counts that component's evaluations in its own FORM or SORM, and in a design only in its last search. |

### Component Correlations

The `component_cor` table is the correlation between each pair of components, ρ = α₁ · α₂, from their sensitivity vectors at their design points. Components that depend on the same variables in the same way are strongly correlated, and fail together more often than independent components would.

### Cut Sets

For `cut_sets` logic, the `cut_sets` table lists the cut sets of the problem.

### Groups of Components That Fail Together

For a parallel system, and for each cut set with more than one component, Brinkpy finds the joint design point of the components that must fail together (see [How Brinkpy Computes the System Reliability](systems/index.md#how-brinkpy-computes-the-system-reliability)).

| Column | Meaning |
|---|---|
| `group` | The components of the group. |
| `joint_point_found` | `true` when Brinkpy found a point where all the components of the group fail. |
| `joint_beta` | Distance of the joint design point from the origin in standard normal space. Empty when no joint point was found. |
| `pf` | Probability that all the components of the group fail, from their linearizations at the joint design point. It is 0 when no joint point was found. |
| `method` | Optimizer used for the joint design point. |

### Calibration of a Series System

A calibration of a series system (a `DesignProblem` with no `DesignObjectiveFunction`) gives every component the same reliability index, chosen so that the system reaches the target (see the [Systems Calibration Example](systems/calibration.md)). Its design case has these tables:

| Heading in the worksheet | Contents |
|---|---|
| `Design data:` | The columns below. |
| `Design point stochastic variables result:` | `var_name`, `fractile`, and `char_value` as in [Design Point Stochastic Variables](#design-point-stochastic-variables), then an `x` and a `partial_factor` column for each component, such as `x (stress)` and `partial_factor (stress)`. A partial factor is empty for a variable the component's limit state function doesn't use. |
| `Load and resistance partial factors:` | The columns of [Load and Resistance Partial Factors](#load-and-resistance-partial-factors), with one row per component, named in a `component` column. |
| `System results:` | [System Results](#system-results) and [Component Correlations](#component-correlations), with the components at their common reliability index. |
| `Component ... results:` | Each component's `Inverse FORM results:` and `Stochastic variables data and design point results from Inverse FORM:`, described in [Inverse FORM Results](#inverse-form-results) and [Inverse FORM Stochastic Variables](#inverse-form-stochastic-variables). With `--use-sorm`, the titles say `Inverse FORM with SORM beta shift`, and a `SORM results:` table follows. |

The `Design data:` table has these columns:

| Column | Meaning |
|---|---|
| `target_beta`, `target_pf` | The reliability target of the system (`TargetBeta` or `TargetPf`) |
| `actual_beta`, `actual_pf` | The reliability of the system with every component at the common reliability index |
| `beta_shift (...)` | With `--use-sorm`, one column per component: the shift of the component's limit state function that makes its SORM reliability index equal the common one |
| `use_sorm` | Whether Inverse SORM was used (`--use-sorm`) |
| `nit` | Number of iterations of the search for the common reliability index |
| `root_method` | How the common reliability index was found: `fixed_point` when the repeated update converged, `brentq` when Brinkpy used a root search instead |

The common reliability index is the `beta` of each component's Inverse FORM results, or of its SORM results with `--use-sorm`.

## Lagrange Multipliers for Bounds and Constraints

The `bnds_mult` and `constr_mult` columns show how strongly each bound or constraint limit affects the result. Both come from the Lagrange multipliers of the optimization, which Brinkpy reports only for smooth functions (see [Smooth and Non-Smooth Functions](index.md#smooth-and-non-smooth-functions)). For the meaning of a multiplier as the rate of change of the optimum, see Boyd and Vandenberghe (2004), *Convex Optimization*, Section 5.6.3 ([free PDF](https://web.stanford.edu/~boyd/cvxbook/)). The multipliers of each method's main constraint, `lsf_mult` ([FORM Results](#form-results)), `bsr_mult` ([Inverse FORM Results](#inverse-form-results)), and `br_mult` ([Objective Optimization: Design Data](#objective-optimization-design-data)), are described in their own tables. Brinkpy scales `bnds_mult` and `constr_mult` differently in each table, so that each value is a change in the quantity being minimized per unit change in the bound or limit:

| Table | Column | Value | Change in, per unit change in the bound or limit |
|---|---|---|---|
| [Stochastic Variable Inputs and FORM Design Point Outputs](#stochastic-variable-inputs-and-form-design-point-outputs) | `bnds_mult` | Multiplier divided by 2\|β\|, since FORM minimizes β², and converted from standard normal space to the variable's units | Reliability index |
| [Stochastic Variables Constraints](#stochastic-variables-constraints) | `constr_mult` | Multiplier divided by 2\|β\| | Reliability index |
| [Inverse FORM Stochastic Variables](#inverse-form-stochastic-variables) | `bnds_mult` | Multiplier converted from standard normal space to the variable's units | Limit state function at the design point |
| [Inverse FORM Stochastic Variables Constraints](#inverse-form-stochastic-variables-constraints) | `constr_mult` | Multiplier, with the scaling undone | Limit state function at the design point |
| [Objective Optimization: Design Variables Result](#objective-optimization-design-variables-result) | `bnds_mult` | Multiplier as the optimizer reports it | Design objective function |
| [Objective Optimization: Design Constraints Result](#objective-optimization-design-constraints-result) | `constr_mult` | Multiplier as the optimizer reports it | Design objective function |

FORM and Inverse FORM search in standard normal space, so the multiplier of a bound on a stochastic variable is converted to the variable's units. A constraint limit applies to the output of the constraint function, in its own units, and design variables are deterministic, so the other values need no conversion. Inverse FORM also searches on a scaled limit state function (see [Why Use Brinkpy](../why-brinkpy.md#details-that-are-easy-to-miss)), and Brinkpy undoes that scaling, so its values are in the units of the limit state function.

The same rules apply in every table:

- **Sign.** Negative for an active lower bound or limit, positive for an active upper one. Relaxing an active bound or limit lowers the quantity being minimized: the design objective function, the limit state function at the Inverse FORM design point, or a positive reliability index in FORM. A negative reliability index rises toward zero instead.
- **Active or inactive.** Brinkpy decides from the distance to the bound, not from the size of the multiplier. A bound counts as active when the point lies within 1% of the bound, or within 0.01 if that is larger, which matters only for bounds near zero. For a constraint, the same rule applies to the constraint's `value`. For an inactive bound or limit, the value is close to zero but not exactly zero. Brinkpy lists the active bounds and limits, with these values, in a note.
- **Equalities.** A design constraint whose `lb` equals its `ub` is always active, so its multiplier is usually not zero. The note does not list it.
- **Empty values.** The values are empty when the function is not smooth (`LSFisSmooth` is `False` for the FORM and Inverse FORM tables, or `DOFisSmooth` is `False` for the design tables), in FORM when β is zero, for a stochastic variable with no bounds other than the natural limits of its distribution, and for all design variables when `DesignProblem` gives none of them a finite bound in `lb` or `ub`.
