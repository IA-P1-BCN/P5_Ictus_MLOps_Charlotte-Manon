# Final test evaluation (T23)

The test split was scored once, on run `7c44c1829392420fb2c777d9b7c5a287`, threshold 0.54.
No model or threshold choice depends on these numbers.

| Metric | Value |
|---|---|
| test_recall | 0.720 |
| test_precision | 0.137 |
| test_f1 | 0.231 |
| test_auc_roc | 0.808 |
| test_auc_pr | 0.206 |
| train_test_gap | 0.112 |

| | predicted no stroke | predicted stroke |
|---|---|---|
| actual no stroke | 746 | 226 |
| actual stroke | 14 | 36 |

![Confusion matrix](figures/test_confusion_matrix.png)

Recall 95 % interval (Wilson): 0.58 to 0.83, on 50 strokes: it is wide.

Train-test recall gap: 0.112, above 0.05.

This is a classification of who had a stroke in this dataset, not a proven future risk.

## Reading the gap

Added by hand after the single evaluation; nothing was changed or re-run.

- Recall is 0.832 on train, 0.800 on validation and 0.720 on test. The train-validation gap was small (0.032), so strong overfitting is an unlikely cause.
- The test has 50 strokes, so one patient moves recall by 2 points. Validation found 40 and test found 36. The test interval (0.58 to 0.83) still contains the validation recall.
- The threshold was chosen on validation, and the model was picked for its validation recall, so validation figures are likely optimistic.
- Precision is 0.137 on test, under the 0.15 floor that the threshold met on validation: about six alerts out of seven are false.

The model and the threshold stay as they are.
