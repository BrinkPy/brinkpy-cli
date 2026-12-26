# Author: Cesar Carrasco
# Description: Settlement of a rectangular footing. The settlement under the foundation pressure q, computed from
# elastic theory with the influence factors I1, I2 and If, the Poisson's ratio v and the Young's modulus E of the
# soil, must not exceed the limit dHlim: g = dHlim - settlement. q, v and E are normal.
# Chan and Low (2012), Practical second-order reliability analysis applied to foundation engineering, International
# Journal for Numerical and Analytical Methods in Geomechanics 36(11), 1387-1409: https://doi.org/10.1002/nag.1057
# Example 1, p. 1392
import numpy as np


def Problem():

    Problem = {
        "Name": "Rectangular Footing Settlement",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["B", "m", "I1", "I2", "If", "dHlim"],
            "value": [30.0, 4.0, 0.073, 0.089, 0.95, 50],
        },
        "StochasticVariables": {
            "name": ["q", "v", "E"],
            "type": ["normal", "normal", "normal"],
            "mean": [280.0, 0.25, 50.0],
            "std": [40.0, 0.08, 2.5],
        },
        "LSFplot": {
            "x_var": "q",
            "x_lim": [240.0, 380.0],
            # "x_func": lambda S, D: S[0],
            # "x_label": "q",
            "y_var": "v",
            "y_lim": [0.10, 0.35],
            # "y_func": lambda S, D: S[1],
            # "y_label": "v",
            "z_var": "dHlim",
        },
    }

    return Problem


def LSF(X, D):
    # X is a (n, m) matrix where n is the number of stochatic variables and
    # m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of
    # stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)

    q, v, E = X

    B, m, I1, I2, If, R = D  # R = dHlim

    Is = I1 + I2 * (1.0 - 2.0 * v) / (1.0 - v)
    L = q * 0.5 * B * (1.0 - v**2.0) * m * Is * If / E

    g = R - L

    gg = []
    gh = []

    if X.ndim == 1:
        gg = np.array(
            [
                (-0.5 * B * If * Is * m * (1.0 - v**2)) / E,
                (2.0 * B * If * m * q * (I1 * (-0.5 + 0.5 * v) * v + I2 * (-0.25 - 0.75 * v + 1.0 * v**2)))
                / (E * (-1.0 + v)),
                (-0.5 * B * If * Is * m * q * (-1.0 + v**2)) / E**2,
            ]
        )

    return g, gg, gh, L, R


# Path: problems/RectangularFootingSettlement.py
