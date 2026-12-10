from decimal import Decimal, localcontext
import unittest

import numpy as np

from pyit2fls import T1Mamdani_ML, T1TSK_ML
from pyit2fls.learning import T1Fuzzy_ML_Model


class GaussianLearningTests(unittest.TestCase):
    def set_parameters(self, learner, values):
        learner.params = np.array(values, dtype=float)
        learner.model = T1Fuzzy_ML_Model(learner.params, learner.N, learner.M,
                                        [[learner.mf] * learner.N] * learner.M)

    def test_gaussian_firing_strengths_at_underflow(self):
        learner = T1TSK_ML(1, 2)
        self.set_parameters(learner, [0, .001, 2, .001, 3, 7])
        inputs = np.array([[.9], [1.], [1.1]])
        with np.errstate(divide="raise", invalid="raise"):
            np.testing.assert_array_equal(learner.score(inputs), [3., 5., 7.])
            self.assertEqual(learner.score([1.]), 5.)
            self.assertEqual(learner.error(learner.params, inputs, [3, 5, 7]), 0.)

    def test_subnormal_firing_strengths_match_weighted_average(self):
        centers = np.sqrt([743., 744.])
        learner = T1TSK_ML(1, 2)
        self.set_parameters(learner, [centers[0], 1, centers[1], 1, 0, 1])
        with localcontext() as context:
            context.prec = 70
            first, second = [(-(Decimal(float(center)) ** 2)).exp() for center in centers]
            expected = float(second / (first + second))
        np.testing.assert_allclose(learner.score([0.]), expected, rtol=1e-13, atol=0)

    def test_normal_predictions_preserve_the_original_evaluation_order(self):
        learner = T1TSK_ML(2, 2)
        self.set_parameters(learner, [.1, .9, .8, 1.2, 1.3, .7, .2, .4, 3.2, -1.7])
        inputs = np.array([[.4, .9], [1.1, -.2], [-.3, 1.7]])
        expected = []
        for row in inputs:
            numerator = denominator = 0.
            for rule, consequent in zip(learner.model.p, learner.model.q):
                firing = 1.
                for value, (center, spread) in zip(row, rule):
                    firing *= np.exp(-((value - center) / spread) ** 2)
                numerator += consequent * firing
                denominator += firing
            expected.append(numerator / denominator)
        np.testing.assert_array_equal(learner.score(inputs), expected)

    def test_integer_targets_keep_fractional_predictions_in_the_loss(self):
        learner = T1TSK_ML(1, 1)
        self.set_parameters(learner, [0, 1, 1.5])
        self.assertEqual(learner.error(learner.params, [[0.]], [1]), .5)

    def test_exported_rules_preserve_gaussian_weights_and_consequents(self):
        inputs = np.array([[0.], [1.], [2.]])
        for learner_type in (T1TSK_ML, T1Mamdani_ML):
            with self.subTest(learner=learner_type.__name__):
                learner = learner_type(1, 2)
                self.set_parameters(learner, [0, 1, 2, 1.5, 3, 7])
                system = (learner.get_T1TSK() if learner_type is T1TSK_ML
                          else learner.get_T1Mamdani())
                terms = [antecedents[0][1] for antecedents, _ in system.rules]
                for term, (center, width) in zip(terms, ((0, 1), (2, 1.5))):
                    np.testing.assert_allclose(term(inputs[:, 0]),
                                               np.exp(-((inputs[:, 0] - center) / width) ** 2))
                if learner_type is T1TSK_ML:
                    predicted = [system.evaluate({"X1": x}, ())["Y"] for x in inputs[:, 0]]
                    np.testing.assert_allclose(predicted, learner.score(inputs))
