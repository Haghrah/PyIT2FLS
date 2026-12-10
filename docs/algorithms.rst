Algorithms
===================

Each row of the input array is ordered as
``[left_value, right_value, lower_weight, upper_weight]``.
Use ordered endpoint values and nonnegative weights with
``lower_weight <= upper_weight``.

KM, EKM, WEKM, TWEKM, and EIASC return type-reduction endpoint pairs.
WEKM and TWEKM include their respective row and grid weights. WM
approximates the endpoints using uncertainty bounds. Use
:func:`pyit2fls.crisp` to take the midpoint of a pair.
BMM, LBMM, and NT return crisp values directly. When no upper weights
are positive, endpoint algorithms return ``(0.0, 0.0)`` and crisp
algorithms return ``0.0``.

.. autofunction:: pyit2fls.KM_algorithm

.. autofunction:: pyit2fls.EKM_algorithm

.. autofunction:: pyit2fls.WEKM_algorithm

.. autofunction:: pyit2fls.TWEKM_algorithm

.. autofunction:: pyit2fls.EIASC_algorithm

.. autofunction:: pyit2fls.WM_algorithm

.. autofunction:: pyit2fls.BMM_algorithm

.. autofunction:: pyit2fls.LBMM_algorithm

.. autofunction:: pyit2fls.NT_algorithm
