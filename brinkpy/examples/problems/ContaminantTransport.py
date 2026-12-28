# Description: One-dimensional transport of a contaminant in steady groundwater flow. The relative concentration at a
# distance x from the source and a time t is C/C0 = 0.5 erfc[(x - v t) / (2 sqrt(al v t))], with the seepage velocity
# v = q / n, where q is the specific discharge, n the porosity, and al the longitudinal dispersivity. g is negative
# when C/C0 exceeds a target, so the probability of failure is the probability of exceeding it. The formula is the
# first term of the solution of Ogata (1970), as the source writes it. The source analyzes three cases for al: normal
# with a standard deviation of 1 (this file) or 2.5, and uniform from 5 to 15. With a standard deviation of 2.5, al is
# negative with a probability of 3e-5, where the formula is undefined.
# Sitar, Cawlfield and Der Kiureghian (1987), First-order reliability approach to stochastic analysis of subsurface
# flow and contaminant transport, Water Resources Research 23(5), 794-804: https://doi.org/10.1029/WR023i005p00794
# Example 2, pp. 799-800, Table 2.
import math

import numpy as np
from scipy.special import erfc


def Problem():

    Problem = {
        "Name": "Contaminant Transport",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["x", "t", "c_target"],
            "value": [525.0, 100.0, 1e-4],
        },
        "StochasticVariables": {
            "name": ["q", "al", "n"],
            "type": ["normal", "normal", "normal"],
            "mean": [1.0, 10.0, 0.2],
            "std": [0.1, 1.0, 0.02],
        },
        "LSFplot": {
            "x_var": "q",
            "x_lim": [0.5, 1.5],
            "y_var": "n",
            "y_lim": [0.14, 0.26],
            "z_var": "al",
        },
        "ISplot": {
            "x_var": "q",
            "y_var": "n",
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

    q, al, n = X
    x, t, c_target = D

    v = q / n  # Seepage velocity [m/day]
    z = (x - v * t) / (2 * np.sqrt(al * v * t))
    c = 0.5 * erfc(z)  # Relative concentration C/C0

    Load = c
    Resistance = c_target

    g = Resistance - Load

    gg = []
    gh = []
    if X.ndim == 1:
        dc_dz = -math.exp(-(z**2)) / math.sqrt(math.pi)
        dz_dv = -x / (4 * math.sqrt(al * t) * v**1.5) - math.sqrt(t) / (4 * math.sqrt(al * v))
        dz_dal = -z / (2 * al)
        dc_dv = dc_dz * dz_dv
        gg = -np.array([dc_dv / n, dc_dz * dz_dal, -dc_dv * q / n**2])

    return g, gg, gh, Load, Resistance


# Path: problems/ContaminantTransport.py
