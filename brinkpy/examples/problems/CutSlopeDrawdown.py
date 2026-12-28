# Description: Drawdown of the water table behind a cut slope. After the cut is made, the time for the water table to
# drop by half at a distance d from the face of the cut, t = (d / (2 zeta))^2 S / (K h0), must exceed a target time
# t_target. S is the storage coefficient and K the hydraulic conductivity (correlated, 0.5), h0 is the initial height
# of the water table above the impervious base, and zeta = erf^-1(0.5), rounded to 0.477 as in the source. g is
# negative when the drawdown takes longer than t_target.
# Sitar, Cawlfield and Der Kiureghian (1987), First-order reliability approach to stochastic analysis of subsurface
# flow and contaminant transport, Water Resources Research 23(5), 794-804: https://doi.org/10.1029/WR023i005p00794
# Example 1, pp. 798-799, Table 1. The model is from Nguyen and Chowdhury (1985), Geotechnique 35(1), 47-58.
import numpy as np


def Problem():

    Problem = {
        "Name": "Cut Slope Drawdown",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": True,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["d", "h0", "zeta", "t_target"],
            "value": [50.0, 30.0, 0.477, 60.0],
        },
        "StochasticVariables": {
            "name": ["S", "K"],
            "type": ["normal", "normal"],
            "cor_list": [["S", "K", 0.5]],
            "mean": [0.05, 0.1],
            "std": [0.005, 0.01],
        },
        "LSFplot": {
            "x_var": "S",
            "x_lim": [0.03, 0.07],
            "y_var": "K",
            "y_lim": [0.06, 0.14],
        },
        "ISplot": {
            "x_var": "S",
            "y_var": "K",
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

    S, K = X
    d, h0, zeta, t_target = D

    c = (d / (2 * zeta)) ** 2 / h0  # 91.56 days for the values above

    Load = c * S / K  # Time to 50% drawdown [days]
    Resistance = t_target

    g = Resistance - Load

    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([-c / K, c * S / K**2])
        gh = np.array([[0.0, c / K**2], [c / K**2, -2 * c * S / K**3]])

    return g, gg, gh, Load, Resistance


# Path: problems/CutSlopeDrawdown.py
