# Author: Cesar Carrasco
# Description: A design problem, Example 2 of Ji et al. (2023): find the smallest mean of X1 that gives a reliability
# index of 2.3 for g = X1**3 + X1**2 * x2 + x2**3 - C, with X1 and x2 normal with a standard deviation of 5.
# The mean of X1 is the design variable Lambda. Design variables are deterministic in Brinkpy, so X1 = Lambda + x1,
# with x1 normal with a mean of 0 and the standard deviation of X1 (a shift keeps the standard deviation fixed, see
# the Random Design Parameters page of the docs).
# Ji, Wang, Zhang and Liao (2023), Robust reliability-based design approach by inverse FORM with adaptive conjugate
# search algorithm, International Journal for Numerical and Analytical Methods in Geomechanics 47(8), 1481-1495:
# https://doi.org/10.1002/nag.3524
import numpy as np


def Problem():

    Problem = {
        "Name": "Ji 2",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": True,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["C", "Lambda"],
            "value": [18, 1],
        },
        "StochasticVariables": {
            "name": ["x1", "x2"],
            "type": ["normal", "normal"],
            "mean": [0, 9.9],  # x1 is X1 - Lambda
            "std": [5, 5],
        },
        "DesignProblem": {
            "DesignObjectiveFunction": DOF,
            "DOFisVectorized": True,
            "DOFisSmooth": True,
            "DOFreturnsGradient": True,
            "DOFreturnsHessian": True,
            "DesignVariables": ["Lambda"],
            "InitialGuess": [1],
            "lb": [0.0],
            "ub": [np.inf],
            "TargetBeta": 2.3,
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

    x1, x2 = X
    C, Lambda = D
    X1 = Lambda + x1  # The random variable whose mean is the design variable

    L = C  # Load
    R = X1**3 + X1**2 * x2 + x2**3  # Resistance

    # Limit state
    g = R - L

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    if X.ndim == 1:
        # Gradient of limit state
        gg = np.array(
            [
                3 * X1**2 + 2 * X1 * x2,
                X1**2 + 3 * x2**2,
            ]
        )

        # Hessian of limit state
        gh = np.array(
            [
                [6 * X1 + 2 * x2, 2 * X1],
                [2 * X1, 6 * x2],
            ]
        )

    return g, gg, gh, L, R


# Path: problems/Ji2.py
