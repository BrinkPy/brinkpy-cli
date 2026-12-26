# Description: A rigid-plastic single-bay portal frame, 10 m wide and 5 m high, Example 3 of Au and Beck (1999), who
# take it from Schueller, Bucher, Bourgund and Ouypornprasert (1989), Probabilistic Engineering Mechanics 4(1), 10-18.
# T1 to T5 are the plastic moment capacities at the joints (lognormal, mean 60, standard deviation 6), T6 a
# horizontal load at a height of 5 m and T7 a vertical load at midspan (Gumbel). The frame has three collapse
# mechanisms, each defined here by its own limit state function, and fails when any of them forms (a series
# system). The paper gives the exact probability of failure as 2.0e-2.
# Schueller et al. give the mechanisms only in a figure. Au and Beck's equation (30) prints the sway mechanism, mode 2,
# as T1 + 2 T2 + T4 + T5 - 5 T6. In a sway mechanism all four hinges rotate by the same angle, so virtual work gives
# T1 + T2 + T4 + T5 - 5 T6, which mode2 below uses, as do Dai, Zhang, Rasmussen and Wang (2015), Structural Safety 52,
# 161-169, Example 2, for the same frame with other statistics.
# Au and Beck (1999), A new adaptive importance sampling scheme for reliability calculations, Structural Safety
# 21(2), 135-158: https://people.duke.edu/~hpgavin/risk/Au-1999.pdf
import numpy as np


def Problem():

    Problem = {
        "Name": "Rigid Plastic Frame",
        "SystemProblem": {
            "logic": "series",
            "components": {
                "mode1": {
                    "LimitStateFunction": mode1,
                    "LSFisVectorized": True,
                    "LSFisSmooth": True,
                    "LSFisParallelizable": True,
                    "LSFreturnsGradient": True,
                    "LSFreturnsHessian": True,
                    "LSFreturnsLandR": False,
                },
                "mode2": {
                    "LimitStateFunction": mode2,
                    "LSFisVectorized": True,
                    "LSFisSmooth": True,
                    "LSFisParallelizable": True,
                    "LSFreturnsGradient": True,
                    "LSFreturnsHessian": True,
                    "LSFreturnsLandR": False,
                },
                "mode3": {
                    "LimitStateFunction": mode3,
                    "LSFisVectorized": True,
                    "LSFisSmooth": True,
                    "LSFisParallelizable": True,
                    "LSFreturnsGradient": True,
                    "LSFreturnsHessian": True,
                    "LSFreturnsLandR": False,
                },
            },
        },
        "DeterministicVariables": {
            "name": [],
            "value": [],
        },
        "StochasticVariables": {
            "name": ["T1", "T2", "T3", "T4", "T5", "T6", "T7"],
            "type": ["lognormal", "lognormal", "lognormal", "lognormal", "lognormal", "gumbelmax", "gumbelmax"],
            "mean": [60.0, 60.0, 60.0, 60.0, 60.0, 20.0, 25.0],
            "std": [6.0, 6.0, 6.0, 6.0, 6.0, 6.0, 7.5],
        },
        "LSFplot": {
            "x_var": "T6",
            "x_lim": [0.0, 70.0],
            "y_var": "T7",
            "y_lim": [0.0, 70.0],
        },
        "ISplot": {
            "x_var": "T6",
            "y_var": "T7",
        },
    }

    return Problem


def mode1(X, D):
    # X is a (n, m) matrix where n is the number of stochastic variables and
    # m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of
    # stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)
    T1, T2, T3, T4, T5, T6, T7 = X

    # Limit state
    g = T1 + 2 * T3 + 2 * T4 + T5 - 5 * T6 - 5 * T7

    # Load and resistance
    L = []
    R = []

    # Gradient and Hessian of limit state (linear: constant gradient, zero Hessian)
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([1.0, 0.0, 2.0, 2.0, 1.0, -5.0, -5.0])
        gh = np.zeros((7, 7))

    return g, gg, gh, L, R


def mode2(X, D):
    T1, T2, T3, T4, T5, T6, T7 = X

    # Limit state
    g = T1 + T2 + T4 + T5 - 5 * T6

    # Load and resistance
    L = []
    R = []

    # Gradient and Hessian of limit state
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([1.0, 1.0, 0.0, 1.0, 1.0, -5.0, 0.0])
        gh = np.zeros((7, 7))

    return g, gg, gh, L, R


def mode3(X, D):
    T1, T2, T3, T4, T5, T6, T7 = X

    # Limit state
    g = T2 + 2 * T3 + T4 - 5 * T7

    # Load and resistance
    L = []
    R = []

    # Gradient and Hessian of limit state
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.array([0.0, 1.0, 2.0, 1.0, 0.0, 0.0, -5.0])
        gh = np.zeros((7, 7))

    return g, gg, gh, L, R
