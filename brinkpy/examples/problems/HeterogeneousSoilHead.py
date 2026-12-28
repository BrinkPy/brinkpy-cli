# Description: Steady one-dimensional groundwater flow through a soil of length L = 100 cm made of m = 10 sections of
# equal length, each with its own hydraulic conductivity K1 to K10. The fluid potentials (heads) phi0 and phiL at the
# two ends are random too. Darcy's law gives the head at x as phi0 + (phiL - phi0) A / T, where T is the sum of
# (L/m) / Kj over all sections and A the same sum up to x. g is negative when the head at x = 45 cm exceeds a target,
# so the probability of failure is the probability of exceeding it. The source's Equations 25 and 26, from Freeze
# (1975), give the same head written another way. Table 3 of the source has targets of 10 cm (this file) and 90 cm.
# Sitar, Cawlfield and Der Kiureghian (1987), First-order reliability approach to stochastic analysis of subsurface
# flow and contaminant transport, Water Resources Research 23(5), 794-804: https://doi.org/10.1029/WR023i005p00794
# Example 3, pp. 800-801, Table 3 (stochastic boundaries, independent conductivities).
import numpy as np

M = 10  # Number of sections


def Problem():

    Problem = {
        "Name": "Heterogeneous Soil Head",
        "LimitStateFunction": LSF,
        "LSFisVectorized": True,
        "LSFisSmooth": True,
        "LSFreturnsGradient": True,
        "LSFreturnsHessian": False,
        "LSFreturnsLandR": True,
        "DeterministicVariables": {
            "name": ["L", "x", "phi_target"],
            "value": [100.0, 45.0, 10.0],
        },
        "StochasticVariables": {
            # The conductivities are lognormal with the mean and standard deviation of ln K (in cm/s) of 2.3 and 1.15,
            # from log10 K with a mean of 1.0 and a standard deviation of 0.5
            "name": [f"K{j}" for j in range(1, M + 1)] + ["phi0", "phiL"],
            "type": ["lognormal"] * M + ["normal", "normal"],
            "mean": [None] * M + [0.0, 100.0],
            "std": [None] * M + [5.0, 10.0],
            "param1": [2.3] * M + [None, None],
            "param2": [1.15] * M + [None, None],
        },
        "LSFplot": {
            "x_var": "K1",
            "x_lim": [1.0, 40.0],
            "y_var": "K6",
            "y_lim": [1.0, 40.0],
            "z_var": "phi0",
        },
        "ISplot": {
            "x_var": "phi0",
            "y_var": "phiL",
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

    K = X[:M]
    phi0, phiL = X[M], X[M + 1]
    L, x, phi_target = D

    dx = L / M  # Length of a section
    i = min(int(M * x / L), M - 1)  # Index (from 0) of the section that holds x
    r = x - i * dx  # Distance from the start of that section to x

    # Resistance to flow (length over conductivity) of each section up to x, and of the whole soil
    w = np.zeros(M)
    w[:i] = dx
    w[i] = r
    w_all = np.full(M, dx)
    w = w.reshape((M,) + (1,) * (K.ndim - 1))
    w_all = w_all.reshape(w.shape)
    A = np.sum(w / K, axis=0)
    T = np.sum(w_all / K, axis=0)

    phi = phi0 + (phiL - phi0) * A / T  # Head at x

    Load = phi
    Resistance = phi_target

    g = Resistance - Load

    gg = []
    gh = []
    if X.ndim == 1:
        # d(A/T)/dKj = (-w_j T + A w_all_j) / (Kj^2 T^2)
        dratio_dK = (-w * T + A * w_all) / (K**2 * T**2)
        dphi_dK = (phiL - phi0) * dratio_dK
        gg = -np.concatenate([dphi_dK, [1.0 - A / T, A / T]])

    return g, gg, gh, Load, Resistance


# Path: problems/HeterogeneousSoilHead.py
