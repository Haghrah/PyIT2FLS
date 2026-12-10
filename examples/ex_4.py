#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat May 18 13:13:55 2019

@author: arslan
"""
import numpy as np
import matplotlib.pyplot as plt
from pyit2fls import (IT2FS, IT2Mamdani, gaussian_mf, singleton_mf, min_t_norm, max_s_norm)
import PyIT2FLSPSO
from time import time

def mackey_glass(tav, n, beta, gamma, step):
    x = [np.random.random() for i in range(tav)]
    for i in range(step):
        x.append(x[-1] + beta * x[-tav] / (1 + x[-tav] ** n) - gamma * x[-1])
    return x[tav:]

mg = mackey_glass(2, 9.65, 2., 1., 1000)

# plt.figure()
# plt.plot(mg[200:600])
# plt.xticks([40 * i for i in range(11)], [str(40 * i + 200) for i in range(11)])
# plt.ylim(bottom=0, top=1.8)
# plt.legend(["Mackey-Glass dynamics\n" + r"$\gamma$=1, $\beta$=2, $\tau$=2, and $n$=9.65"])
# plt.grid(True)
# plt.savefig("mackey_glass_1.eps", format="eps", dpi=500, bbox_inches="tight")
# plt.show()

domain = np.linspace(0., 1.5, 15)
L = 100  # Learning set length
LearningSet = []
for i in range(200, 200 + L):
    LearningSet.append([[mg[i], mg[i - 1], mg[i - 2]], mg[i + 1]])

it2fls = IT2Mamdani(t_norm=min_t_norm, s_norm=max_s_norm,
                    method="Height", algorithm="EIASC")
it2fls.add_input_variable("A")
it2fls.add_input_variable("B")
it2fls.add_input_variable("C")
it2fls.add_output_variable("O")


def set_rules(parameters):
    def make_set(mean, std, spread):
        # A Gaussian depends on the magnitude of its width. Keep both
        # curves and assign the narrower one to the lower membership bound.
        lower, upper = sorted((abs(std - spread / 2), abs(std + spread / 2)))
        upper_mf, upper_params = (gaussian_mf, [mean, upper, 1.]) if upper else (
            singleton_mf, [mean, 1.])
        lower_mf, lower_params = (gaussian_mf, [mean, lower, 1.]) if lower else (
            singleton_mf, [mean, 1.])
        return IT2FS(domain, upper_mf, upper_params, lower_mf, lower_params)

    input_a, input_b, input_c, output = (
        [make_set(*params) for params in group]
        for group in np.asarray(parameters, dtype=float).reshape(4, 3, 3)
    )
    it2fls.rules[:] = [
        ([("A", a), ("B", b), ("C", c)], [("O", o)])
        for a, b, c, o in zip(input_a, input_b, input_c, output)
    ]


def calculate(x, i):
    set_rules(x)
    tr = it2fls.evaluate({"A": i[0], "B": i[1], "C": i[2]})
    o = tr["O"]
    return (o[0] + o[1]) / 2


def cost_func(x):
    set_rules(x)
    err = 0
    for L in LearningSet:
        tr = it2fls.evaluate({"A":L[0][0], "B":L[0][1], "C":L[0][2]})
        o = tr["O"]
        err += ((o[0] + o[1]) / 2 - L[1]) ** 2
    return err / len(LearningSet)


def solution_generator():
    return 3.5 * (np.random.rand(12 * 3) - 0.5)

def velocity_generator():
    return 6.0 * (np.random.rand(12 * 3) - 0.5)

mySolver = PyIT2FLSPSO.PyPSO(cost_func, 200, 100, solution_generator, velocity_generator)
t = time()
conv = mySolver.solve()
print(time() - t)

plt.figure()
plt.plot(conv)
plt.grid(which="major", linestyle="-", linewidth=0.75, color="gray", alpha=0.7)
plt.minorticks_on() 
plt.grid(which="minor", linestyle=":", linewidth=0.5, color="lightgray", alpha=0.7)
plt.xlabel("Iteration")
plt.ylabel("MSE")
plt.savefig("convergence.pdf", format="pdf", dpi=300, bbox_inches="tight")
plt.show()

out = []
correct = []
for i in range(200, 200 + L):
    out.append(calculate(mySolver.best_known_position, [mg[i], mg[i - 1], mg[i - 2]]))
    correct.append(mg[i + 1])

out = np.array(out)
correct = np.array(correct)
error = np.abs(out - correct)

plt.figure()
plt.plot(out, linewidth=1.)
plt.plot(correct, linewidth=1.)
plt.plot(error, linewidth=1.)
plt.grid(True)
plt.legend(["Predicted", "Real", "Error"], loc=1)
plt.xlabel("t")
plt.ylabel("y(t)")
plt.savefig("MackeyGlassSO1.pdf", format="pdf", dpi=300, bbox_inches="tight")
plt.show()


out = []
correct = []
for i in range(200 + L, 200 + 2 * L):
    out.append(calculate(mySolver.best_known_position, [mg[i], mg[i - 1], mg[i - 2]]))
    correct.append(mg[i + 1])
out = np.array(out)
correct = np.array(correct)
error = np.abs(out - correct)

plt.figure()
plt.plot(out, linewidth=1.)
plt.plot(correct, linewidth=1.)
plt.plot(error, linewidth=1.)
plt.grid(which="major", linestyle="-", linewidth=0.75, color="gray", alpha=0.7)
plt.minorticks_on() 
plt.grid(which="minor", linestyle=":", linewidth=0.5, color="lightgray", alpha=0.7)
plt.legend(["Predicted", "Real", "Error"], loc=1)
plt.xlabel("t")
plt.ylabel("y(t)")
plt.savefig("MackeyGlassSO2.pdf", format="pdf", dpi=300, bbox_inches="tight")
plt.show()

















