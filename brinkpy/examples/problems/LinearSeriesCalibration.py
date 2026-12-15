# Description: Partial factor calibration of a series system with an exact answer. A made-up example: two
# resistances share one load, g1 = R1 - S and g2 = R2 - S, all normal and uncorrelated, so the components are
# correlated through S.
#
# Both limit states are linear in normal variables, so FORM and inverse FORM are exact. With a common component
# reliability index beta_c, each component's design point is u* = beta_c alpha_i, and the series pf is
# 1 - Phi_2(beta_c, beta_c; rho) with rho = alpha_1 . alpha_2 = sigma_S^2 / sqrt((sigma_R1^2 + sigma_S^2)
# (sigma_R2^2 + sigma_S^2)) = 0.3922. beta_c follows from the target pf, then x* = mean + std u* and the partial
# factors x* / x_characteristic.
#
# Exact values for TargetPf = 1e-3 (target beta 3.090232), characteristic values at the fractiles 0.05, 0.05, 0.95:
#   beta_c = 3.287651
#   g1: x* = [7.67528, 12.0, 7.32472],     partial factors [0.918629, -, 1.102315]
#   g2: x* = [10.0, 7.896764, 6.823661],   partial factors [-, 0.828385, 1.026909]
# A component's design point leaves the variable it doesn't use at its mean (R2 for g1, R1 for g2), and its partial
# factor for that variable is empty.
import numpy as np


def Problem():

    Problem = {
        "Name": "Linear Series Calibration",
        "SystemProblem": {
            "logic": "series",
            "components": {
                "g1": {
                    "LimitStateFunction": g1,
                    "LSFisVectorized": True,
                    "LSFisSmooth": True,
                    "LSFisParallelizable": True,
                    "LSFreturnsGradient": True,
                    "LSFreturnsHessian": True,
                    "LSFreturnsLandR": True,
                },
                "g2": {
                    "LimitStateFunction": g2,
                    "LSFisVectorized": True,
                    "LSFisSmooth": True,
                    "LSFisParallelizable": True,
                    "LSFreturnsGradient": True,
                    "LSFreturnsHessian": True,
                    "LSFreturnsLandR": True,
                },
            },
        },
        "DeterministicVariables": {
            "name": [],
            "value": [],
        },
        "StochasticVariables": {
            "name": ["R1", "R2", "S"],
            "type": ["normal", "normal", "normal"],
            "mean": [10.0, 12.0, 5.0],
            "std": [1.0, 1.5, 1.0],
        },
        "DesignProblem": {
            "TargetPf": 1e-3,
            "fractiles": [0.05, 0.05, 0.95],
        },
    }

    return Problem


def g1(X, D):
    # X is a (n, m) matrix where n is the number of stochastic variables and m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    R1, R2, S = X
    g = R1 - S

    # Gradient and Hessian of limit state (single point only)
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([1.0, 0.0, -1.0])
        gh = np.zeros((3, 3))

    # Load and resistance
    return g, gg, gh, S, R1


def g2(X, D):
    # X is a (n, m) matrix where n is the number of stochastic variables and m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    R1, R2, S = X
    g = R2 - S

    # Gradient and Hessian of limit state (single point only)
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([0.0, 1.0, -1.0])
        gh = np.zeros((3, 3))

    # Load and resistance
    return g, gg, gh, S, R2
