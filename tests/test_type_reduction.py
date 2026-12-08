import functools
import importlib.util
import itertools
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import pyit2fls.pyit2fls as fuzzy


EXACT_ALGORITHMS = ("KM", "EKM", "EIASC")
LOWER_UPPER_BLEND = (0.25, 0.75)
EXAMPLE = np.array([[0, 0, .2, 1], [1, 1, .2, 1],
                    [2, 2, .2, 1], [100, 100, .2, 1]])
CROSSING = np.array([[0, 20, .2, .9], [10, 11, .4, .6],
                     [3, 12, .1, .8], [-100, 100, 0, 0]])
CANCELLATION = np.array([[-1e300, -1e300, 1, 1], [1, 1, 1, 1], [1e300, 1e300, 1, 1]])


@functools.lru_cache(maxsize=None)
def corner_choices(size):
    return np.array(list(itertools.product((False, True), repeat=size)), dtype=bool)


def exhaustive(intervals, coefficients=(1, 1)):
    """Enumerate all vertices of the weight box and discard zero mass."""
    rows = np.asarray(intervals, dtype=np.longdouble).reshape(-1, 4)
    weights = np.where(corner_choices(len(rows)), rows[:, 3], rows[:, 2])
    endpoints = []
    for column, choose in enumerate((min, max)):
        adjusted = weights * coefficients[column]
        totals = adjusted.sum(axis=1)
        active = totals > 0
        if not active.any():
            endpoints.append(0.)
        else:
            averages = (adjusted[active] @ rows[:, column]) / totals[active]
            endpoints.append(float(choose(averages)))
    return tuple(endpoints)


def trapezoid_coefficients(rows):
    coefficients = np.ones((2, len(rows)), dtype=np.longdouble)
    if len(rows):
        left = np.argsort(rows[:, 0], kind="stable")
        right = np.argsort(-rows[:, 1], kind="stable")
        coefficients[0, left[[0, -1]]] = 0.5
        coefficients[1, right[[0, -1]]] = 0.5
    return coefficients


def wm_formula(rows):
    rows = rows[rows[:, 3] > 0].astype(np.longdouble)
    if len(rows) == 0:
        return 0., 0.
    left, right, lower, upper = rows.T
    total_lower, total_upper = lower.sum(), upper.sum()
    if total_lower == 0:
        return left.min(), right.max()
    factor = (total_upper - total_lower) / (2 * total_lower * total_upper)
    inner_left = min(np.average(left, weights=lower), np.average(left, weights=upper))
    inner_right = max(np.average(right, weights=lower), np.average(right, weights=upper))
    a = np.dot(lower, left - left.min())
    b = np.dot(upper, left.max() - left)
    c = np.dot(upper, right - right.min())
    d = np.dot(lower, right.max() - right)
    left_correction = factor * a * b / (a + b) if a + b else 0
    right_correction = factor * c * d / (c + d) if c + d else 0
    return inner_left - left_correction, inner_right + right_correction


def random_intervals():
    rng = np.random.default_rng(123)
    for case in range(4000):
        size = rng.integers(1, 8)
        locations = np.sort(rng.normal(size=(size, 2)), axis=1)
        weights = np.sort(rng.random((size, 2)), axis=1)
        if case % 2:
            weights[rng.random(size) < 0.35, 0] = 0
            weights[rng.random(size) < 0.15] = 0
        coefficients = rng.uniform(0.01, 3, size=size)
        coefficients[rng.random(size) < 0.15] = 0
        yield np.column_stack((locations, weights)), coefficients


def marginal_intervals():
    # Unsupported extremes must have no influence on either endpoint.
    yield "empty", np.empty((0, 4))
    yield "zero upper", np.array([[1., 2., 0., 0.], [3., 4., 0., 0.]])
    yield "zero lower singleton", np.array([[2., 3., 0., 1.]])
    yield "single active row", np.array([[9., 10., 0., 0.], [2., 3., 0., 1.],
                                        [-10., -4., 0., 0.]])
    yield "zero lower throughout", np.array([[0., 4., 0., .1], [-9., 10., 0., 0.],
                                             [3., 3., 0., .9], [1., 5., 0., .5]])
    yield "point-valued weights", np.array([[4., 7., .25, .25],
                                            [0., 12., .75, .75]])
    yield "tied endpoints", np.array([[2., 4., 0., 1.], [2., 4., .1, .5],
                                      [2., 4., .4, .7]])
    # An absolute switch tolerance can be larger than the entire problem.
    yield "close endpoints", np.array([[0., 0., .2, 1.], [1e-12, 1e-12, .2, 1.],
                                       [2e-12, 2e-12, .2, 1.], [1e-10, 1e-10, .2, 1.]])
    yield "tiny products", np.array([[1e-290, 2e-290, 1e-290, 3e-290],
                                    [3e-290, 4e-290, 2e-290, 5e-290]])
    yield "near zero after removing dominant weights", np.array([
        [0., 0., 0., 1e-250], [2., 2., 0., 1.], [3., 3., 0., 1.],
        [4., 4., 1e-255, 1.], [5., 5., 0., 1.], [6., 6., 0., 1.],
    ])
    yield "maximal finite scales", np.array([[1e308, 1e308, .25, .5],
                                            [1.5e308, 1.5e308, .5, 1.]])


class PythonTypeReductionTests(unittest.TestCase):
    def assert_endpoints(self, method, rows, expected, params=(), atol=0):
        with np.errstate(divide="raise", invalid="raise", over="raise"):
            actual = method(rows, params)
        np.testing.assert_allclose(actual, expected, rtol=2e-14, atol=atol,
                                   err_msg=method.__name__)

    def test_reported_off_by_one(self):
        for name in (*EXACT_ALGORITHMS, "WEKM"):
            with self.subTest(algorithm=name):
                self.assert_endpoints(getattr(fuzzy, name + "_algorithm"),
                                      EXAMPLE, (7.1875, 62.875))
        self.assert_endpoints(fuzzy.TWEKM_algorithm, EXAMPLE, (5., 50.6))

    def test_exhaustive_random_endpoints(self):
        for index, (rows, weights) in enumerate(random_intervals()):
            with self.subTest(case=index):
                expected = exhaustive(rows)
                for name in EXACT_ALGORITHMS:
                    self.assert_endpoints(getattr(fuzzy, name + "_algorithm"),
                                          rows, expected, atol=2e-15)
                self.assert_endpoints(fuzzy.WEKM_algorithm, rows,
                                      exhaustive(rows, (weights, weights)), weights, atol=2e-15)
                self.assert_endpoints(fuzzy.TWEKM_algorithm, rows,
                                      exhaustive(rows, trapezoid_coefficients(rows)), atol=2e-15)

    def test_marginal_exact_endpoints(self):
        for label, rows in marginal_intervals():
            with self.subTest(case=label):
                expected = exhaustive(rows)
                for name in (*EXACT_ALGORITHMS, "WEKM"):
                    self.assert_endpoints(getattr(fuzzy, name + "_algorithm"), rows, expected)
                self.assert_endpoints(fuzzy.TWEKM_algorithm, rows,
                                      exhaustive(rows, trapezoid_coefficients(rows)))

    def test_signed_cancellation(self):
        mean = 1 / 3
        for name in (*EXACT_ALGORITHMS, "WEKM", "WM"):
            with self.subTest(algorithm=name):
                self.assert_endpoints(getattr(fuzzy, name + "_algorithm"),
                                      CANCELLATION, (mean, mean))
        self.assert_endpoints(fuzzy.TWEKM_algorithm, CANCELLATION, (.5, .5))
        for name in ("BMM", "LBMM", "NT"):
            with self.subTest(algorithm=name):
                self.assert_endpoints(getattr(fuzzy, name + "_algorithm"), CANCELLATION, mean)

    def test_weighted_rows_are_independent_of_sort_order(self):
        coeffs = np.array([3., 0., .25, 12.])
        expected = exhaustive(CROSSING, (coeffs, coeffs))
        for order in itertools.permutations(range(len(CROSSING))):
            indices = list(order)
            self.assert_endpoints(fuzzy.WEKM_algorithm, CROSSING[indices],
                                  expected, coeffs[indices])
        self.assert_endpoints(fuzzy.WEKM_algorithm, CROSSING, (0., 0.), np.zeros(4))
        for bad in ([1], [1, 2, 3, -1], [0, 1, 2, np.inf], [1, 2, 3, np.nan]):
            with self.subTest(coefficients=bad), self.assertRaises(ValueError):
                fuzzy.WEKM_algorithm(CROSSING, bad)

    def test_trapezoid_uses_full_grid_for_endpoint_weights(self):
        rows = np.vstack(([-10, -10, 0, 0], EXAMPLE, [200, 200, 0, 0]))
        self.assert_endpoints(fuzzy.TWEKM_algorithm, rows, (7.1875, 62.875))
        self.assert_endpoints(fuzzy.TWEKM_algorithm, CROSSING,
                              exhaustive(CROSSING, trapezoid_coefficients(CROSSING)))

    def test_wm_formula(self):
        for label, rows in itertools.chain([("crossing", CROSSING)], marginal_intervals()):
            with self.subTest(case=label):
                self.assert_endpoints(fuzzy.WM_algorithm, rows, wm_formula(rows))

    def test_crisp_formulas(self):
        for label, rows in itertools.chain([("crossing", CROSSING)], marginal_intervals()):
            rows = rows.astype(np.longdouble)
            left, right, lower, upper = rows.T
            midpoint = left / 2 + right / 2
            with self.subTest(case=label), np.errstate(divide="raise", invalid="raise", over="raise"):
                for m, n in (LOWER_UPPER_BLEND, (.5, .5)):
                    nt = bmm = lbmm = 0.
                    if upper.any():
                        nt = np.average(midpoint, weights=lower + upper)
                        bmm = np.average(midpoint, weights=upper)
                        lbmm = np.average(right, weights=upper)
                    if lower.any():
                        bmm = m * np.average(midpoint, weights=lower) + n * bmm
                        lbmm = m * np.average(left, weights=lower) + n * lbmm
                    params = (m, n) if m != .5 else ()
                    self.assert_endpoints(fuzzy.BMM_algorithm, rows, bmm, params)
                    self.assert_endpoints(fuzzy.LBMM_algorithm, rows, lbmm, params)
                    self.assert_endpoints(fuzzy.NT_algorithm, rows, nt)

    def test_mamdani_centroid_dispatch(self):
        domain = EXAMPLE[:, 0]
        term = fuzzy.IT2FS(domain, fuzzy.const_mf, [1.], fuzzy.const_mf, [.2])
        for name in (*EXACT_ALGORITHMS, "WEKM", "TWEKM", "WM", "BMM", "LBMM", "NT"):
            with self.subTest(algorithm=name):
                system = fuzzy.IT2Mamdani(fuzzy.min_t_norm, fuzzy.max_s_norm, algorithm=name)
                system.add_output_variable("y")
                system.add_rule([], [("y", term)])
                _, outputs = system.evaluate({})
                expected = getattr(fuzzy, name + "_algorithm")(EXAMPLE)
                np.testing.assert_allclose(outputs["y"], expected, rtol=2e-14, atol=0)

    def test_center_of_sums_uses_both_membership_functions(self):
        domain = np.array([0, 1, 2, 100])
        term = fuzzy.IT2FS(domain, fuzzy.const_mf, [1.], fuzzy.const_mf, [.2])
        expected = (7.1875, 62.875)
        np.testing.assert_allclose(fuzzy.CoSum([term], fuzzy.EKM_algorithm, domain), expected,
                                   rtol=2e-14, atol=0)
        system = fuzzy.IT2Mamdani(fuzzy.min_t_norm, fuzzy.max_s_norm,
                                  method="CoSum", algorithm="EKM")
        system.add_output_variable("y")
        system.add_rule([], [("y", term)])
        np.testing.assert_allclose(system.evaluate({})["y"], expected, rtol=2e-14, atol=0)

    def test_center_of_sets_accepts_crisp_consequent_centroids(self):
        domain = np.array([0, 1, 2, 100], dtype=float)
        consequent = fuzzy.IT2FS(domain, fuzzy.const_mf, [1.], fuzzy.const_mf, [.2])
        firing = np.array([[0., 1.]])
        for algorithm in (fuzzy.BMM_algorithm, fuzzy.LBMM_algorithm, fuzzy.NT_algorithm):
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(fuzzy.CoSet(firing, [consequent], algorithm, domain), 25.75)


class NativeTypeReductionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        compiler = shutil.which("cc")
        if compiler is None:
            raise unittest.SkipTest("a C compiler is required for native tests")
        source = Path(__file__).resolve().parents[1] / "typereduction" / "typereduction"
        cls.build = tempfile.TemporaryDirectory()
        package = Path(cls.build.name) / "typereduction"
        package.mkdir()
        wrapper = package / "typereduction.py"
        shutil.copyfile(str(source / wrapper.name), str(wrapper))
        library = Path(cls.build.name) / "typereduction.so"
        subprocess.run([compiler, "-std=c99", "-O2", "-Wall", "-Wextra", "-Wpedantic",
                        "-Werror", "-fPIC", "-shared", str(source / "typereduction.c"),
                        "-o", str(library), "-lm"], check=True)
        spec = importlib.util.spec_from_file_location("native_type_reduction", str(wrapper))
        cls.native = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.native)

    @classmethod
    def tearDownClass(cls):
        cls.build.cleanup()

    def test_native_random_exhaustive_and_wm_formula(self):
        for index, (rows, _) in enumerate(random_intervals()):
            with self.subTest(case=index):
                expected = exhaustive(rows)
                for name in EXACT_ALGORITHMS:
                    method = getattr(self.native, name + "_algorithm")
                    np.testing.assert_allclose(method(rows), expected, rtol=2e-14, atol=2e-15,
                                               err_msg=name)
                np.testing.assert_allclose(self.native.WM_algorithm(rows), wm_formula(rows),
                                           rtol=2e-14, atol=2e-15)

    def test_native_marginal_endpoints(self):
        for label, rows in itertools.chain([("report", EXAMPLE), ("crossing", CROSSING)],
                                           marginal_intervals()):
            with self.subTest(case=label):
                expected = exhaustive(rows)
                for name in EXACT_ALGORITHMS:
                    method = getattr(self.native, name + "_algorithm")
                    np.testing.assert_allclose(method(rows), expected, rtol=2e-14, atol=0)
                np.testing.assert_allclose(self.native.WM_algorithm(rows), wm_formula(rows),
                                           rtol=2e-14, atol=0)

    def test_native_signed_cancellation(self):
        for name in (*EXACT_ALGORITHMS, "WM"):
            with self.subTest(algorithm=name):
                method = getattr(self.native, name + "_algorithm")
                np.testing.assert_allclose(method(CANCELLATION), (1 / 3, 1 / 3),
                                           rtol=2e-14, atol=0)

    def test_native_inputs_are_not_reordered(self):
        data = np.ascontiguousarray(CROSSING)
        original = data.copy()
        for name in (*EXACT_ALGORITHMS, "WM"):
            with self.subTest(algorithm=name):
                method = getattr(self.native, name + "_algorithm")
                method(data, [1, 2])
                np.testing.assert_array_equal(data, original)
                data.setflags(write=False)
                method(data)
                np.testing.assert_array_equal(data, original)
                data.setflags(write=True)

    def test_native_accepts_noncontiguous_and_rejects_bad_shapes(self):
        rows = np.arange(24, dtype=np.int64).reshape(3, 8)[:, ::2]
        np.testing.assert_allclose(self.native.EKM_algorithm(rows), exhaustive(rows),
                                   rtol=2e-14, atol=0)
        np.testing.assert_array_equal(self.native.KM_algorithm([]), (0., 0.))
        for shape in ((3,), (2, 3), (2, 5)):
            with self.subTest(shape=shape), self.assertRaises(ValueError):
                self.native.EIASC_algorithm(np.zeros(shape))

    def test_native_mamdani_dispatch(self):
        term = fuzzy.IT2FS(EXAMPLE[:, 0], fuzzy.const_mf, [1.], fuzzy.const_mf, [.2])
        with patch.object(fuzzy, "typereduction", self.native, create=True), \
                patch.object(fuzzy, "isThereTypereduction", True):
            for name in (*EXACT_ALGORITHMS, "WM"):
                with self.subTest(algorithm=name):
                    system = fuzzy.IT2Mamdani(fuzzy.min_t_norm, fuzzy.max_s_norm, algorithm=name)
                    system.add_output_variable("y")
                    system.add_rule([], [("y", term)])
                    _, outputs = system.evaluate({})
                    expected = getattr(fuzzy, name + "_algorithm")(EXAMPLE)
                    np.testing.assert_allclose(outputs["y"], expected, rtol=2e-14, atol=0)


if __name__ == "__main__":
    unittest.main()
