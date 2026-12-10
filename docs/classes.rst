Classes
=======

T1FS
----
.. autoclass:: pyit2fls.T1FS

.. automethod:: pyit2fls.T1FS.repr

.. automethod:: pyit2fls.T1FS.copy

.. automethod:: pyit2fls.T1FS.__call__

.. automethod:: pyit2fls.T1FS.__neg__

.. automethod:: pyit2fls.T1FS._CoG

.. automethod:: pyit2fls.T1FS.defuzzify

.. automethod:: pyit2fls.T1FS.plot

T1TSK
-----
.. autoclass:: pyit2fls.T1TSK

.. automethod:: pyit2fls.T1TSK.__repr__

.. automethod:: pyit2fls.T1TSK.copy

.. automethod:: pyit2fls.T1TSK.add_input_variable

.. automethod:: pyit2fls.T1TSK.add_output_variable

.. automethod:: pyit2fls.T1TSK.add_rule

.. automethod:: pyit2fls.T1TSK.evaluate

T1Mamdani
---------
.. autoclass:: pyit2fls.T1Mamdani

.. automethod:: pyit2fls.T1Mamdani.__repr__

.. automethod:: pyit2fls.T1Mamdani.copy

.. automethod:: pyit2fls.T1Mamdani.add_input_variable

.. automethod:: pyit2fls.T1Mamdani.add_output_variable

.. automethod:: pyit2fls.T1Mamdani.add_rule

.. py:method:: pyit2fls.T1Mamdani.evaluate(inputs)

   Evaluate the configured inference engine for a dictionary of crisp input
   values. With CoG, return a pair of dictionaries containing the aggregated
   output fuzzy sets and their defuzzified values, keyed by output name.
   With CoA, return the dictionary of crisp outputs alone.

.. automethod:: pyit2fls.T1Mamdani._CoG

.. automethod:: pyit2fls.T1Mamdani._CoA

.. automethod:: pyit2fls.T1Mamdani._product_evaluate

.. automethod:: pyit2fls.T1Mamdani._minimum_evaluate

.. automethod:: pyit2fls.T1Mamdani._lukasiewicz_evaluate

.. automethod:: pyit2fls.T1Mamdani._zadeh_evaluate

.. automethod:: pyit2fls.T1Mamdani._dienes_rescher_evaluate

IT2FS
-----
.. autoclass:: pyit2fls.IT2FS

.. automethod:: pyit2fls.IT2FS.__repr__

.. autoproperty:: pyit2fls.IT2FS.upper

.. autoproperty:: pyit2fls.IT2FS.lower

.. automethod:: pyit2fls.IT2FS.check_set

.. automethod:: pyit2fls.IT2FS.copy

.. automethod:: pyit2fls.IT2FS.plot

.. automethod:: pyit2fls.IT2FS.__neg__

IT2FLS
------
.. autoclass:: pyit2fls.IT2FLS

.. automethod:: pyit2fls.IT2FLS.__repr__

.. automethod:: pyit2fls.IT2FLS.add_input_variable

.. automethod:: pyit2fls.IT2FLS.add_output_variable

.. automethod:: pyit2fls.IT2FLS.add_rule

.. automethod:: pyit2fls.IT2FLS.copy

.. automethod:: pyit2fls.IT2FLS.evaluate_list

.. automethod:: pyit2fls.IT2FLS.evaluate

IT2TSK
------
.. autoclass:: pyit2fls.IT2TSK

.. automethod:: pyit2fls.IT2TSK.__repr__

.. automethod:: pyit2fls.IT2TSK.add_input_variable

.. automethod:: pyit2fls.IT2TSK.add_output_variable

.. automethod:: pyit2fls.IT2TSK.add_rule

.. automethod:: pyit2fls.IT2TSK.copy

.. automethod:: pyit2fls.IT2TSK.evaluate

IT2Mamdani
----------
.. autoclass:: pyit2fls.IT2Mamdani

.. automethod:: pyit2fls.IT2Mamdani.add_input_variable

.. automethod:: pyit2fls.IT2Mamdani.add_output_variable

.. automethod:: pyit2fls.IT2Mamdani.add_rule

.. automethod:: pyit2fls.IT2Mamdani.copy

.. py:method:: pyit2fls.IT2Mamdani.evaluate(inputs)

   Evaluate the configured type-reduction method for a dictionary of crisp
   input values. Centroid returns a pair of dictionaries containing the
   aggregated output sets and the type-reduced values. The other methods
   return the type-reduced dictionary alone. Values are endpoint pairs or
   crisp numbers, according to the selected algorithm.


T1Fuzzy_ML
----------
.. autoclass:: pyit2fls.T1Fuzzy_ML

.. automethod:: pyit2fls.T1Fuzzy_ML.error

.. automethod:: pyit2fls.T1Fuzzy_ML.fit

.. automethod:: pyit2fls.T1Fuzzy_ML.score


T1Mamdani_ML
------------
.. autoclass:: pyit2fls.T1Mamdani_ML

.. automethod:: pyit2fls.T1Mamdani_ML.get_T1Mamdani


T1TSK_ML
--------
.. autoclass:: pyit2fls.T1TSK_ML

.. automethod:: pyit2fls.T1TSK_ML.get_T1TSK


Linear_System
-------------
.. autoclass:: pyit2fls.Linear_System

.. automethod:: pyit2fls.Linear_System.__call__

.. automethod:: pyit2fls.Linear_System.Y

.. automethod:: pyit2fls.Linear_System.__repr__

.. automethod:: pyit2fls.Linear_System.__str__

.. automethod:: pyit2fls.Linear_System.__add__

.. automethod:: pyit2fls.Linear_System.__sub__

.. automethod:: pyit2fls.Linear_System.__neg__

.. automethod:: pyit2fls.Linear_System.__mul__

.. automethod:: pyit2fls.Linear_System.__truediv__

.. automethod:: pyit2fls.Linear_System.__isub__

.. automethod:: pyit2fls.Linear_System.__iadd__

.. automethod:: pyit2fls.Linear_System.__imul__


T1_TS_Model
-----------
.. autoclass:: pyit2fls.T1_TS_Model

.. automethod:: pyit2fls.T1_TS_Model.d0

.. automethod:: pyit2fls.T1_TS_Model.__call__

.. automethod:: pyit2fls.T1_TS_Model.Y



IT2TSK_ML_Model
---------------
.. autoclass:: pyit2fls.IT2TSK_ML_Model

.. automethod:: pyit2fls.IT2TSK_ML_Model.__call__


IT2TSK_ML
---------
.. autoclass:: pyit2fls.IT2TSK_ML

.. automethod:: pyit2fls.IT2TSK_ML.error

.. automethod:: pyit2fls.IT2TSK_ML.fit

.. automethod:: pyit2fls.IT2TSK_ML.score


IT2Mamdani_ML_Model
-------------------
.. autoclass:: pyit2fls.IT2Mamdani_ML_Model

.. automethod:: pyit2fls.IT2Mamdani_ML_Model.__call__


IT2Mamdani_ML
-------------
.. autoclass:: pyit2fls.IT2Mamdani_ML

.. automethod:: pyit2fls.IT2Mamdani_ML.error

.. automethod:: pyit2fls.IT2Mamdani_ML.fit

.. automethod:: pyit2fls.IT2Mamdani_ML.score


IT2_TS_Model
------------
.. autoclass:: pyit2fls.IT2_TS_Model

.. automethod:: pyit2fls.IT2_TS_Model.d0

.. automethod:: pyit2fls.IT2_TS_Model.__call__

.. automethod:: pyit2fls.IT2_TS_Model.Y


GA
--
.. autoclass:: pyit2fls.GA

.. automethod:: pyit2fls.GA.tournament_selection

.. automethod:: pyit2fls.GA.mutate

.. automethod:: pyit2fls.GA.crossover

.. automethod:: pyit2fls.GA.iterate


PSO
---
.. autoclass:: pyit2fls.PSO

.. automethod:: pyit2fls.PSO.iterate


GWO
---
.. autoclass:: pyit2fls.GWO

.. automethod:: pyit2fls.GWO.iterate

.. automethod:: pyit2fls.GWO._update_leaders


WOA
---
.. autoclass:: pyit2fls.WOA

.. automethod:: pyit2fls.WOA.iterate


FFA
---
.. autoclass:: pyit2fls.FFA

.. automethod:: pyit2fls.FFA.iterate


CuckooSearch
------------
.. autoclass:: pyit2fls.CuckooSearch

.. automethod:: pyit2fls.CuckooSearch.iterate

.. automethod:: pyit2fls.CuckooSearch.get_cuckoo

.. automethod:: pyit2fls.CuckooSearch.get_best_solution


ICA
---
.. autoclass:: pyit2fls.ICA

.. automethod:: pyit2fls.ICA.iterate

.. automethod:: pyit2fls.ICA.get_best_solution




