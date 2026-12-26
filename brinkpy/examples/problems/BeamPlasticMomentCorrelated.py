# Description: Plastic moment capacity of a steel beam, as in BeamPlasticMoment.py, with the yield strength Y and the
# plastic section modulus Z correlated (0.4): g = Y * Z - M.
# Ang and Tang (1984), Probability Concepts in Engineering Planning and Design, Vol. II, John Wiley and Sons,
# p. 368, Example 6.10
import numpy as np


def Problem():

    Problem = {
        "Name": "Beam Plastic Moment Correlated",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFisParallelizable": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": True,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": [],
            "value": [],
        },
        "StochasticVariables": {
            "name": ["Y", "Z", "M"],
            "type": ["lognormal", "lognormal", "gumbelmax"],
            "cor_list": [["Y", "Z", 0.4]],
            "mean": [40.0, 50.0, 1000.0],
            "std": [5.0, 2.5, 200.0],
        },
        "LSFplot": {
            "x_var": "Y",
            "x_lim": [20.0, 50.0],
            "y_var": "M",
            "y_lim": [900, 1900],
            "z_var": "Z",
        },
        "RFADplot": {
            "x_var": "Y",
            "x_param": "mean",
            "x_lim": [20.0, 50.0],
            "y_var": "M",
            "y_param": "mean",
            "y_lim": [900, 1900],
        },
        "ISplot": {
            "x_var": "Y",
            "y_var": "M",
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
    Y, Z, M = X

    L = M  # Load
    R = Y * Z  # Resistance

    # Limit state
    g = R - L

    # Gradient and Hessian of limit state
    gg = []
    gh = []
    if X.ndim == 1:
        # Limit state gradient
        gg = np.array([Z, Y, -1.0])

        # Limit state Hessian
        gh = np.array([[0.0, 1.0, 0.0], [1.0, 0.0, 0.0], [0.0, 0.0, 0.0]])

    return g, gg, gh, L, R


# Path: problems/BeamPlasticMomentCorrelated.py
