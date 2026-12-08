"""NumPy wrappers for the native type-reduction algorithms."""

from ctypes import c_int
from pathlib import Path

from numpy import ascontiguousarray, double, empty
import numpy.ctypeslib as npct

array_2d_double = npct.ndpointer(dtype=double, ndim=2, flags=("C_CONTIGUOUS", "ALIGNED"))
array_1d_double = npct.ndpointer(dtype=double, ndim=1, flags=("C_CONTIGUOUS", "ALIGNED"))

path = Path(__file__).resolve().parent.parent
libcd = npct.load_library("typereduction", str(path))

for name in ("EIASC_algorithm", "KM_algorithm", "EKM_algorithm", "WM_algorithm"):
    algorithm = getattr(libcd, name)
    algorithm.restype = None
    algorithm.argtypes = [array_2d_double, array_1d_double, c_int, array_1d_double]

_unused_params = empty(0, dtype=double)


def _reduce(algorithm, intervals):
    rows = ascontiguousarray(intervals, dtype=double)
    if rows.shape == (0,):
        rows = rows.reshape(0, 4)
    if rows.ndim != 2 or rows.shape[1] != 4:
        raise ValueError("intervals must have shape (n, 4)")
    if not rows.flags.aligned:
        rows = rows.copy()
    result = empty(2, dtype=double)
    algorithm(rows, _unused_params, len(rows), result)
    return result


def EIASC_algorithm(intervals, params=[]):
    return _reduce(libcd.EIASC_algorithm, intervals)


def KM_algorithm(intervals, params=[]):
    return _reduce(libcd.KM_algorithm, intervals)


def EKM_algorithm(intervals, params=[]):
    return _reduce(libcd.EKM_algorithm, intervals)


def WM_algorithm(intervals, params=[]):
    return _reduce(libcd.WM_algorithm, intervals)
