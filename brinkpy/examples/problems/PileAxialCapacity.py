# Description: Axial capacity of a pile in clay. The capacity, end bearing 9 * cp * Ap plus shaft adhesion
# a * cs * As, must exceed the vertical load Qv, where cp and cs are the undrained shear strengths at the base and
# along the shaft (correlated, 0.5) and Ap and As the base and shaft areas of a pile of diameter d and length L. The
# three variables have beta distributions bounded below and above.
# Chan and Low (2012), Practical second-order reliability analysis applied to foundation engineering, International
# Journal for Numerical and Analytical Methods in Geomechanics 36(11), 1387-1409: https://doi.org/10.1002/nag.1057
# Example 3, p. 1399
import math

import numpy as np


def Problem():

    Problem = {
        "Name": "Pile Axial Capacity",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["d", "L", "a"],
            "value": [0.5, 10.0, 1.0],
        },
        "StochasticVariables": {
            "name": ["Qv", "cp", "cs"],
            "type": ["beta", "beta", "beta"],
            "cor_list": [["cp", "cs", 0.5]],
            "param1": [5.0, 1.5, 1.5],
            "param2": [1.5, 5.0, 5.0],
            "lb": [90.0, 27.125, 19.375],
            "ub": [441.0, 61.25, 43.75],
        },
        "LSFplot": {
            "x_var": "Qv",
            "x_lim": [390.0, 400.0],
            "y_var": "cp",
            "y_lim": [30.0, 40.0],
            "z_var": "cs",
        },
        "ISplot": {
            "x_var": "Qv",
            "x_lim": [390.0, 480.0],
            "y_var": "cp",
            "y_lim": [20.0, 40.0],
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

    Qv, cp, cs = X
    d, L, a = D

    Ap = math.pi * d**2 / 4
    As = math.pi * d * L

    Resistance = 9 * cp * Ap + a * cs * As
    Load = Qv

    g = Resistance - Load

    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array(
            [
                -1.0,
                9 * Ap,
                a * As,
            ]
        )

    return g, gg, gh, Load, Resistance


# Path: problems/PileAxialCapacity.py
