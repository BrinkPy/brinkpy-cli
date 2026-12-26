# Description: A series system of two nonlinear components, Example 2 of Au and Beck (1999), with c = 5 (their case
# (c)), defined by one limit state function that returns the value of each component:
#   g1 = c - 1 - T2 + exp(-T1**2 / 10) + (T1 / 5)**4,  g2 = c**2 / 2 - T1 * T2
# with T1 and T2 standard normal. The paper names two design points at the same distance c from the origin, (0, c)
# and (c / sqrt(2), c / sqrt(2)), and reports pf = 6.97e-7 for c = 5. g2 also fails where both variables are
# negative, at a third design point (-c / sqrt(2), -c / sqrt(2)), which the paper's figures leave out. Including it,
# Brinkpy's MCMC and KDE importance sampling estimates give pf = 8.7e-7 to 8.9e-7.
# Au and Beck (1999), A new adaptive importance sampling scheme for reliability calculations, Structural Safety
# 21(2), 135-158: https://people.duke.edu/~hpgavin/risk/Au-1999.pdf
import numpy as np


def Problem():

    Problem = {
        "Name": "Au and Beck 2",
        "SystemProblem": {
            "logic": "series",
            "components": ["g1", "g2"],
            "LimitStateFunction": LSF,
            "LSFisVectorized": True,
            "LSFisSmooth": True,
            "LSFisParallelizable": True,
            "LSFreturnsGradient": False,
            "LSFreturnsHessian": False,
            "LSFreturnsLandR": False,
        },
        "DeterministicVariables": {
            "name": ["c"],
            "value": [5],
        },
        "StochasticVariables": {
            "name": ["T1", "T2"],
            "type": ["normal", "normal"],
            "mean": [0.0, 0.0],
            "std": [1.0, 1.0],
        },
        "LSFplot": {
            "x_var": "T1",
            "x_lim": [-5.0, 5.0],
            "y_var": "T2",
            "y_lim": [-5.0, 5.0],
        },
        "ISplot": {
            "x_var": "T1",
            "x_lim": [-5.0, 5.0],
            "y_var": "T2",
            "y_lim": [-5.0, 5.0],
        },
    }

    return Problem


def LSF(X, D):
    # X is a (n, m) matrix where n is the number of stochastic variables and
    # m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of
    # stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)
    T1, T2 = X
    c = D

    # Limit state of each component, in the order of "components"
    g1 = c - 1 - T2 + np.exp(-(T1**2) / 10) + (T1 / 5) ** 4
    g2 = (c**2) / 2 - T1 * T2
    g = [g1, g2]

    # Load and resistance
    L = []
    R = []

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    return g, gg, gh, L, R
