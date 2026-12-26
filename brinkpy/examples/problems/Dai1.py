# Description: A series system of four components, Example 1 of Dai et al. (2015), defined by one limit state function
# that returns the value of each component. X1 and X2 are standard normal. g1 and g2 fail in two curved parts at a
# distance of 3 from the origin, and g3 and g4 in two straight bands at a distance of 3.5. Dai et al. report a
# probability of failure of 2.21e-3 from 10^6 direct Monte Carlo samples.
# Dai, Zhang, Rasmussen and Wang (2015), Wavelet density-based adaptive importance sampling method, Structural Safety
# 52, 161-169: https://doi.org/10.1016/j.strusafe.2014.02.003
import numpy as np


def Problem():

    Problem = {
        "Name": "Dai 1",
        "SystemProblem": {
            "logic": "series",
            "components": ["g1", "g2", "g3", "g4"],
            "LimitStateFunction": LSF,
            "LSFisVectorized": True,
            "LSFisSmooth": True,
            "LSFisParallelizable": True,
            "LSFreturnsGradient": False,
            "LSFreturnsHessian": False,
            "LSFreturnsLandR": False,
        },
        "DeterministicVariables": {
            "name": [],
            "value": [],
        },
        "StochasticVariables": {
            "name": ["X1", "X2"],
            "type": ["normal", "normal"],
            "mean": [0.0, 0.0],
            "std": [1.0, 1.0],
        },
        "LSFplot": {
            "x_var": "X1",
            "x_lim": [-8, 8],
            "y_var": "X2",
            "y_lim": [-8, 8],
        },
        "ISplot": {
            "x_var": "X1",
            "x_lim": [-8, 8],
            "y_var": "X2",
            "y_lim": [-8, 8],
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
    X1, X2 = X

    # Limit state of each component, in the order of "components"
    g1 = 3 + (X1 - X2) ** 2 / 10 - (X1 + X2) / np.sqrt(2)
    g2 = 3 + (X1 - X2) ** 2 / 10 + (X1 + X2) / np.sqrt(2)
    g3 = X1 - X2 + 7 / np.sqrt(2)
    g4 = X2 - X1 + 7 / np.sqrt(2)
    g = [g1, g2, g3, g4]

    # Load and resistance
    L = []
    R = []

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    return g, gg, gh, L, R
