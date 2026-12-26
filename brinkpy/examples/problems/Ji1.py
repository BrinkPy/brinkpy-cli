# Author: Cesar Carrasco
# Description: A design with a random design parameter, Example 1 of Ji et al. (2023): find the smallest mean Lambda
# of the lognormal parameter t that gives a reliability index of 2 for
#   g = exp(-t * (x1 + 2 * x2 + 3 * x3)) - x4 + 1.5
# with x1 to x4 standard normal. t is written as Lambda * t0, with t0 lognormal with mean 1, so that Lambda can be a
# deterministic design variable.
# Ji, Wang, Zhang and Liao (2023), Robust reliability-based design approach by inverse FORM with adaptive conjugate
# search algorithm, International Journal for Numerical and Analytical Methods in Geomechanics 47(8), 1481-1495:
# https://doi.org/10.1002/nag.3524
import numpy as np


def Problem():

    Problem = {
        "Name": "Ji 1",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": True,
        "LSFreturnsLandR": False,
        "DeterministicVariables": {
            "name": ["Lambda"],
            "value": [0.15],
        },
        "StochasticVariables": {
            "name": ["x1", "x2", "x3", "x4", "t0"],  # t0 is the normalized t: t = Lambda * t0 (see LSF)
            "type": ["normal", "normal", "normal", "normal", "lognormal"],
            "mean": [0, 0, 0, 0, 1],
            # t0 has a mean of 1, so its std of 0.8 is the paper's coefficient of variation of 0.8, which t keeps
            "std": [1, 1, 1, 1, 0.8],
        },
        "DesignProblem": {
            "DesignObjectiveFunction": DOF,
            "DOFreturnsGradient": True,
            "DOFisVectorized": True,
            "DOFisSmooth": True,
            "DOFreturnsHessian": True,
            "DesignVariables": ["Lambda"],
            "InitialGuess": [0.15],
            "lb": [0.01],
            "ub": [10.0],
            "TargetBeta": 2.0,
        },
    }

    return Problem


def DOF(d, D):
    # Objective function returns the function value, gradient and hessian
    # d is a (n,) array where n is the number of design variables
    # D is a (m,) array of the deterministic variables excluding the design variables, a number when m = 1

    Lambda = d
    f = Lambda

    g = []
    h = []
    if d.ndim == 1:
        g = np.array([1.0])
        h = np.array([[0.0]])

    return f, g, h


def LSF(X, D):
    # X is a nxm matrix where n is the number of stochatic variables and m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)
    x1, x2, x3, x4, t0 = X
    Lambda = D
    t = Lambda * t0  # The random design parameter: lognormal with mean Lambda and a coefficient of variation of 0.8

    # Limit state
    g = np.exp(-t * (x1 + 2 * x2 + 3 * x3)) - x4 + 1.5

    R = []
    L = []

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    if X.ndim == 1:
        A = x1 + 2 * x2 + 3 * x3
        E = np.exp(-t * A)

        # Gradient of limit state with respect to x1, x2, x3, x4 and t0 (dt/dt0 = Lambda)
        gg = np.array(
            [
                -t * E,
                -2 * t * E,
                -3 * t * E,
                -1,
                -Lambda * A * E,
            ]
        )

        # Hessian of limit state
        coeffs = np.array([1, 2, 3])
        gh = np.zeros((5, 5))
        # x1, x2, x3 block
        for i in range(3):
            for j in range(3):
                gh[i, j] = coeffs[i] * coeffs[j] * t**2 * E
        # x1, x2, x3 with t0
        for i in range(3):
            gh[i, 4] = gh[4, i] = coeffs[i] * Lambda * E * (-1 + t * A)
        # x4 derivatives
        gh[3, :] = 0
        gh[:, 3] = 0
        # t0, t0
        gh[4, 4] = Lambda**2 * A**2 * E

    return g, gg, gh, L, R


# Path: problems/Ji1.py
