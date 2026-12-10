<p align="center"><img src="https://raw.githubusercontent.com/Haghrah/PyIT2FLS/master/PyIT2FLS_icon.png" width="200"/></p>

## Defining Interval Type 2 Mamdani Fuzzy Logic Systems
One of the most common models of the fuzzy systems is Mamdani model. In constrast with TSK model, both of the inputs and outputs of the system in Mamdani model are fuzzy sets. There are two ways to create interval type 2 Mamdani fuzzy systems using PyIT2FLS:

1. Using **_IT2Mamdani_** class
2. Using **_IT2FLS_** class

In the following, it will be introduced how to use these two classes.

### **_IT2Mamdani_** class
The constructor function of the **_IT2Mamdani_** class has six inputs:

1. **_t_norm_**: Function
2. **_s_norm_**: Function
3. **_method_**: String with Centroid default value
4. **_method_params_**: List with an empty default
6. **_algorithm_**: Algorithm name or callable with `"EIASC"` as the default
7. **_algorithm_params_**: List with an empty default

The **_t_norm_** and **_s_norm_** inputs can be selected from the t-norm and s-norm functions provided by the PyIT2FLS. The **_method_** can be one the methods listed below:

1. **_Centroid_**: Centroid method
2. **_CoSet_**: Center of sets method
3. **_CoSum_**: Center of sum method
4. **_Height_**: Height method
5. **_ModiHe_**: Modified height method

The only method that needs a parameter is the **_ModiHe_** method. The **_method_params_** of the **_ModiHe_** method is a list of spread values corresponding with the IT2FSs. (For more details about this method, please refer to the type two fuzzy logic reference books.)

The **_algorithm_** defines the type reduction algorithm, and can be selected from the algorithms listed below:

1. **_KM_algorithm_**
2. **_EKM_algorithm_**
3. **_WEKM_algorithm_**
4. **_TWEKM_algorithm_**
5. **_EIASC_algorithm_**
6. **_WM_algorithm_**
7. **_BMM_algorithm_**
8. **_LBMM_algorithm_**
9. **_NT_algorithm_**

Pass a built-in name such as `"EKM"`, or pass the corresponding callable such as `EKM_algorithm`. WEKM accepts one coefficient per input row and defaults to unit weights. BMM and LBMM accept two blending coefficients and default to `[0.5, 0.5]`.

The **_IT2Mamdani_** class has four functions embedded:

1. **_add_input_variable_**
2. **_add_output_variable_**
3. **_add_rule_**
4. **_evaluate_**

And, it has three parameters:

1. **_inputs_**: List of strings
2. **_outputs_**: List of strings
3. **_rules_**: List of tuples

#### Functions:
**_add_input_variable_** function: This function has a single input of type string, which is the name of a input variable. All the input variables must be defined for the system using this function. The variable name given to this function will be stored in the **_inputs_** list.

**_add_output_variable_** function: As the previous function, the only input of the **_add_output_variable_** is a string. Define each output variable with this function. The variable name given to this function will be stored in the **_outputs_** list.

**_add_rule_** function: This function has two inputs, **_antecedent_** and **_consequent_**, which are lists of tuples. Each tuple in the **_antecedent_** list, expresses the assignment of an input variable to a fuzzy set. So, the length of the **_antecedent_** list must be equal with **_inputs_** list. Similarly, the constitutive tuples of the **_consequent_** express the assignment of output variables to fuzzy sets. Also, the length of the **_consequent_** list must be equal with **_outputs_** list. Let's see an example of using the **_add_rule_** function. Assume that our system has two input variables named x1 and x2, and two output variables named y1 and y2. Also, assume that we have three fuzzy sets Small, Medium, and Large, and the rule base of our system is as below.

1. IF x1 is Small AND x2 is Small THEN y1 is Small AND y2 is Large
2. IF x1 is Medium AND x2 is Medium THEN y1 is Medium AND y2 is Small
3. IF x1 is Large AND x2 is Large THEN y1 is Large AND y2 is Small

We can add these rule to the rule-base of the system using the code below:

```python
from numpy import linspace
from pyit2fls import IT2Mamdani, IT2FS_Gaussian_UncertStd, min_t_norm, max_s_norm, TR_plot, crisp

domain = linspace(0., 1., 101)
Small, Medium, Large = (IT2FS_Gaussian_UncertStd(domain, [center, 0.2, 0.05, 1.]) for center in (0.2, 0.5, 0.8))
mySys = IT2Mamdani(min_t_norm, max_s_norm)
for name in ("x1", "x2"):
    mySys.add_input_variable(name)
for name in ("y1", "y2"):
    mySys.add_output_variable(name)

mySys.add_rule([("x1", Small), ("x2", Small)], [("y1", Small), ("y2", Large)])
mySys.add_rule([("x1", Medium), ("x2", Medium)], [("y1", Medium), ("y2", Small)])
mySys.add_rule([("x1", Large), ("x2", Large)], [("y1", Large), ("y2", Small)])
```

**_evaluate_** function: This function has a single input variable of type dictionary. The keys of this dictionary must be the input variable names added to the **_inputs_** list of the Mamdani class, aand the values corresponded with the input variables must be their value to evaluate the system. Let's see an example of calling the **_evaluate_** function.

```python
it2out, tr = mySys.evaluate({"x1":0.923, "x2":0.745})
```

Evaluating the system using the **_Centroid_** method will return two outputs, interval type 2 output sets and type reduced outputs. These two outputs are of type dictionary. The keys of these dictionaries are output variable names, and the values are fuzzy sets and type-reduced results. The latter are endpoint pairs or crisp numbers depending on the algorithm. Use `crisp` to take the midpoint of an endpoint pair and `TR_plot` to plot it. Use results from BMM, LBMM, or NT directly as crisp values.

```python
it2out["y1"].plot(filename="y1_out")
TR_plot(domain, tr["y1"], filename="y1_tr")
print(crisp(tr["y1"]))
```

Evaluating the system using methods other than **_Centroid_** will return only type reduced outputs as a dictionary.

### **_IT2FLS_** class
The constructor function of the **_IT2FLS_** class has no input parameters. The **_IT2FLS_** class has four functions embedded:

1. **_add_input_variable_**
2. **_add_output_variable_**
3. **_add_rule_**
4. **_evaluate_**

And, it has three parameters:

1. **_inputs_**: List of strings
2. **_outputs_**: List of strings
3. **_rules_**: List of tuples

`IT2FLS` takes its norms, domain, and type-reduction settings when evaluating a system. It also provides `evaluate_list` for batches. The `evaluate` arguments are listed below.

1. **_inputs_**: Dictionary
2. **_t_norm_**: Function
3. **_s_norm_**: Function
4. **_domain_**: Universe of discourse
5. **_method_**: String with **_Centroid_** default value
6. **_method_params_**: List with an empty default
7. **_algorithm_**: String with **_EIASC_** default value
8. **_algorithm_params_**: List with an empty default

The first input is similar to the input of `IT2Mamdani`’s **_evaluate_** function. The **_t_norm_** and the **_s_norm_** can be selected from the t-norms and s-norms provided by the PyIT2FLS. The **_method_** and the **_method_params_** are similar to the inputs of the constructor function of the **_IT2Mamdani_** class. The **_algorithm_** is a string from the below list:

1. **_KM_**
2. **_EKM_**
3. **_WEKM_**
4. **_TWEKM_**
5. **_EIASC_**
6. **_WM_**
7. **_BMM_**
8. **_LBMM_**
9. **_NT_**

Finally, the **_algorithm_params_** is similar to the **_algorithm_params_** input of the constructor function of the **_IT2Mamdani_** class.





