# Description: Design of a structural member with a resistance R, a permanent load G and a variable load Q:
# g = z * R - G - Q, where z is the design variable (an area). The design finds the smallest z for a target
# reliability index of 3.8, and the partial factors at the characteristic values: the 5% fractile of R, the 50%
# fractile of G and the 98% fractile of Q. Sorensen finds z = 15.6 and the partial factors 1.01, 1.02 and 1.61.
# Sorensen (2004), Notes in Structural Reliability Theory and Risk Analysis, Aalborg University, Note 8 (Structural
# reliability: Level 1 approaches), Example 1, pp. 141-142:
# https://filelist.tudelft.nl/TBM/Over%20faculteit/Afdelingen/Values%2C%20Technology%20and%20Innovation/People/Full%20Professors/Pieter%20van%20Gelder/Citations/citatie215.pdf
# Sorensen gives a resistance partial factor as the characteristic value divided by the design value. Brinkpy divides
# the design value by the characteristic value for every variable, so its resistance factor is the reciprocal.
import numpy as np


def Problem():

    Problem = {
        "Name": "Member Design Dead Live",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": True,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["z"],
            "value": [10],
        },
        "StochasticVariables": {
            "name": ["R", "G", "Q"],
            "type": ["LogNormal", "Normal", "GumbelMax"],
            "mean": [1.0, 2.0, 3.0],
            "cv": [0.15, 0.10, 0.4],
        },
        "DesignProblem": {
            "DesignObjectiveFunction": DOF,
            "DOFisVectorized": True,
            "DOFisSmooth": True,
            "DOFreturnsGradient": True,
            "DOFreturnsHessian": True,
            "DesignVariables": ["z"],
            "InitialGuess": [1],
            "lb": [0.0],
            "ub": [np.inf],
            "TargetBeta": 3.8,
            "fractiles": [0.05, 0.5, 0.98],
        },
        "LSFplot": {
            "x_var": "R",
            "x_lim": [0.8, 1.2],
            "x_func": lambda S, D: S[0],
            "x_label": "Resistance: R",
            "y_var": "G",
            "y_lim": [1.5, 2.5],
            "y_func": lambda S, D: S[1] + S[2],
            "y_label": "Load: G + Q",
        },
    }

    return Problem


def DOF(d, D):
    # Objective function returns the function value, gradient and hessian
    # d is a (n,) design variable array where n is the number of design variables
    # D is a (m,) array of the deterministic variables excluding the design variables, a number when m = 1

    z = d
    f = z

    g = []
    h = []
    if d.ndim == 1:
        g = np.array([1.0])
        h = np.array([[0.0]])

    return f, g, h


def LSF(X, D):
    # X is a (n, m) matrix where n is the number of stochatic variables and
    # m is the number of samples
    # If X.ndim == 1 then X is a (n,) matrix where n is the number of
    # stochastic variables
    # D holds the deterministic variables: a (n,) array where n is the number of deterministic variables, a number when n = 1
    # A vectorized LSF drawing the LSF plot gets a (n, m) array instead, one column per point ((m,) when n = 1)

    z = D
    R, G, Q = X

    # Limit state
    Resistance = z * R
    Load = G + Q

    g = Resistance - Load

    # Gradient and Hessian of limit state
    gg = []
    gh = []

    if X.ndim == 1:
        gg = np.array([z, -1, -1])
        gh = np.zeros((3, 3))

    return g, gg, gh, Load, Resistance


# Path: problems/MemberDesignDeadLive.py
