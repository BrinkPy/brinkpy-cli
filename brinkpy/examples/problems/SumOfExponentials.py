# Author: Cesar Carrasco
# Description: The sum of 20 independent exponential variables with a rate of 1 falls below a threshold C:
# g = X1 + ... + X20 - C. It is Example 2 of Engelund and Rackwitz (1993), a standard test for importance sampling
# methods: the limit state is linear in the variables but strongly curved in standard normal space, so FORM and SORM
# are far off. The sum has a gamma distribution with shape 20, so the exact probability of failure is the gamma
# distribution function at C. C = 5.343 gives 10^-6, the case with the smallest probability in the source.
# Engelund and Rackwitz (1993), A benchmark study on importance sampling techniques in structural reliability,
# Structural Safety 12(4), 255-276: https://doi.org/10.1016/0167-4730(93)90056-7
# Example 2 (Section 5.2), pp. 265-267, Tables 1 and 2 (negative curvatures).
import numpy as np

N = 20  # Number of exponential variables


def Problem():

    Problem = {
        "Name": "Sum of Exponentials",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": True,
        "LSFreturnsLandR": False,
        "DeterministicVariables": {
            "name": ["C"],
            "value": [5.343],
        },
        "StochasticVariables": {
            "name": [f"X{i + 1}" for i in range(N)],
            "type": ["exponential"] * N,
            "mean": [1.0] * N,  # A rate of 1
            "std": [None] * N,  # An exponential variable is defined by its mean alone
        },
        "ISplot": {
            "x_var": "X1",
            "x_lim": [0.0, 1.5],
            "y_var": "X2",
            "y_lim": [0.0, 1.5],
        },
    }

    return Problem


def LSF(X, D):
    # X is a (n, m) matrix where n is the number of stochatic variables and
    # m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of
    # stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1

    C = D

    # Limit state: the sum of the 20 variables minus the threshold
    g = np.sum(X, axis=0) - C

    L = []
    R = []

    # Gradient and Hessian of the limit state (linear: constant gradient, zero Hessian)
    gg = []
    gh = []
    if X.ndim == 1:
        gg = np.ones(N)
        gh = np.zeros((N, N))

    return g, gg, gh, L, R


# Path: problems/SumOfExponentials.py
