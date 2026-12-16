# Feature importance (T24)

Computed on the **validation** split, on run `d37b338ff6bf4956a290c47d5fc9d6a1`. The test split was not used.
Each field is shuffled 30 times; the table gives the score lost (mean and std).

| field | auc_pr_drop | recall_drop | auc_pr_drop_std | recall_drop_std |
| --- | --- | --- | --- | --- |
| age | 0.158 | 0.517 | 0.015 | 0.066 |
| bmi | 0.047 | 0.038 | 0.014 | 0.017 |
| work_type | 0.025 | 0.068 | 0.013 | 0.023 |
| avg_glucose_level | 0.003 | 0.012 | 0.013 | 0.012 |
| ever_married | -0.002 | 0.019 | 0.003 | 0.015 |
| gender | -0.004 | 0.014 | 0.003 | 0.012 |
| Residence_type | -0.006 | 0.011 | 0.003 | 0.01 |
| smoking_status | -0.009 | 0.029 | 0.016 | 0.015 |
| heart_disease | -0.013 | 0.0 | 0.005 | 0.0 |
| hypertension | -0.034 | 0.027 | 0.016 | 0.012 |

![Feature importance](figures/feature_importance.png)

Logistic regression coefficients (standardised inputs):

| column | coefficient |
| --- | --- |
| age | 2.04 |
| bmi_missing | 1.48 |
| work_type_children | -0.786 |
| hypertension | 0.687 |
| high_glucose | 0.617 |
| work_type_Govt_job | 0.471 |
| smoking_status_never smoked | -0.461 |
| smoking_status_smokes | 0.37 |
| smoking_status_Unknown | -0.309 |
| gender_Male | -0.305 |
| work_type_Self-employed | -0.294 |
| Residence_type_Urban | -0.292 |
| ever_married_No | -0.278 |
| heart_disease | 0.251 |
| work_type_Private | 0.219 |
| ever_married_Yes | -0.181 |
| Residence_type_Rural | -0.167 |
| bmi | 0.154 |
| gender_Female | -0.154 |
| smoking_status_formerly smoked | -0.059 |
| avg_glucose_level | -0.032 |

## Reading

Written by hand under the generated tables; a re-run keeps it. The run id above is the balanced
logistic regression on the local MLflow server, the equivalent of run `7c44c182` on the reference
server (README, "Choosing the final model"). It is the same model, so the same ranking.

- **Age dominates.** Shuffling it costs 0.158 AUC-PR and about half the recall (0.52 points of the 0.80 on validation); its coefficient (2.04) is the largest. Nothing else comes close.
- **`bmi` ranks second, but mostly through the missing value.** Shuffling `bmi` also moves the `bmi_missing` flag. The flag has the second largest coefficient (1.48), the `bmi` value itself only 0.15. So the model uses *whether the BMI was recorded* (19.9 % stroke rate when missing against 4.3 %, EDA) far more than the BMI. That is a feature of how the data was collected, not a clinical factor.
- **`work_type` comes third, probably as an age proxy.** The `children` level carries it (coefficient -0.79): children are young and had no stroke.
- **The other fields add little on validation.** Glucose, marital status, gender, residence and smoking are within the noise (the std of a drop is about 0.015 AUC-PR). Shuffling hypertension *raises* validation AUC-PR by 0.034 (about 2 std), although its coefficient is positive (0.69) and the EDA shows 13.8 % stroke rate with hypertension against 3.9 % without. Age carries most of the same information, and validation has only 50 strokes, so we do not read it as hypertension not mattering. Heart disease shows the same pattern, smaller (-0.013, coefficient 0.25).

Limits: the validation split has only 50 strokes, so small gaps between fields mean nothing. Age, `work_type`, `ever_married`, hypertension and heart disease share information, and permutation importance understates a field whose information another one still carries. A large coefficient is an association the model uses, not a cause of stroke and not advice about a patient.
