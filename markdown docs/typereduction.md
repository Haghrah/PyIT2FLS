<p align="center"><img src="https://raw.githubusercontent.com/Haghrah/PyIT2FLS/master/PyIT2FLS_icon.png" width="200"/></p>

## Type reduction algorithms
Type reduction algorithms have a key role in obtaining crisp numbers from type 2 fuzzy sets. Well-known type reduction algorithms, which are also supported by PyIT2FLS are listed as below:

|  Type Reduction Algorithm     | Corresponding Function in PyIT2FLS |
|:-----------------------------:|:----------------------------------:|
| Karnik-Mendel algorithm       | KM_algorithm |
| Enhanced KM algorithm         | EKM_algorithm |
| Weighted EKM algorithm        | WEKM_algorithm |
| Trapezoidal WEKM algorithm    | TWEKM_algorithm |
| Enhanced IASC algorithm       | EIASC_algorithm |
| Wu-Mendel algorithm           | WM_algorithm |
| Begian-Melek-Mendel algorithm | BMM_algorithm |
| BMM algorithm edited by Li et al.| LBMM_algorithm |
| Nie-Tan algorithm             | NT_algorithm |

Each algorithm takes rows ordered as `[left_value, right_value, lower_weight, upper_weight]`. KM, EKM, WEKM, TWEKM, EIASC, and WM return endpoint pairs. WM gives an approximation based on uncertainty bounds. Apply `crisp` to an endpoint pair to take its midpoint. BMM, LBMM, and NT return crisp values directly.

WEKM takes one nonnegative coefficient per row and defaults to unit weights. TWEKM assigns half weight to each boundary of the full sorted grid. BMM and LBMM default to equal blending and use the upper weighted mean when all lower weights are zero.

