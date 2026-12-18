# keras_nn.py: what is this file for?

**In one sentence:** it builds a small neural network (a Keras dense network), trains it on the preprocessed
patients, stops it before it starts to memorise them, and saves it to a `.keras` file.

File: `back/src/ictus/models/keras_nn.py` · Run it with `uv run python -m ictus.models.keras_nn` from `back/`.

**How to read the boxes:** normal text explains, text in `code` names the function, class or setting that is called.

**Colour legend (same as `preprocessing.md`)**

| Colour | Meaning |
|---|---|
| 🟦 Blue | data (input, output) |
| 🟩 Green | a step that computes or converts |
| 🟧 Orange | a check or a decision |
| 🟪 Purple | something that is **learned from the train set** (weights) |
| 🟥 Red | an error or a stop |

---

## 1. Overview: 4 pieces

The file has no hidden state. Each piece is a plain function, and `run()` chains them.

```mermaid
flowchart LR
    CFG["① KerasConfig<br/><br/>all the settings in one place:<br/>units, dropout, l2, learning_rate,<br/>epochs, batch_size, patience, seed"]

    BUILD["② build_model(n_features, config)<br/><br/>draws the network and compiles it:<br/>64 → 32 → 1 neurons,<br/>Dropout, L2, sigmoid output"]

    FIT["③ fit_keras(X_train, y_train,<br/>X_val, y_val, config)<br/><br/>sets the seed, trains,<br/>early stopping on validation loss<br/>returns (model, history)"]

    SAVE["④ save_model / load_model<br/><br/>write and read the<br/>native .keras file"]

    CFG --> BUILD --> FIT --> SAVE

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    class CFG data
    class BUILD,FIT,SAVE step
```

**What the file does NOT do:** it does not clean the data (that is `preprocessing.py`), it does not pick the threshold
(`threshold.py`), and it does not log to MLflow (`keras_runs.py`, see `keras_runs.md`). It receives numbers, trains,
and returns a model. The imbalance is handled **inside** `fit_keras`, but only when `config.class_weight` is on.

---

## 2. The settings (`KerasConfig`)

A `@dataclass(frozen=True)`: once created it cannot be changed, so two runs can never share a modified config by
accident. To try another network, change a value here, not the code.

| Setting | Default | What it controls |
|---|---|---|
| `units` | `(64, 32)` | number of neurons in each hidden layer |
| `dropout` | `0.3` | share of neurons switched off at each training step, against memorising |
| `l2` | `1e-3` | strength of the penalty on large weights, also against memorising |
| `learning_rate` | `1e-3` | size of one weight update (too big: unstable, too small: very slow) |
| `epochs` | `200` | upper bound of passes over the train set (early stopping usually stops sooner) |
| `batch_size` | `64` | patients seen before each weight update |
| `patience` | `10` | epochs without improvement before early stopping fires |
| `seed` | `42` | fixes every random choice, so a run can be repeated exactly |
| `class_weight` | `False` | when `True`, a missed stroke costs more in the loss (`balanced_class_weight`, formula in section 8). Added in T19 |

---

## 3. The network (`build_model`)

```mermaid
flowchart LR
    IN["🔢 INPUT<br/><br/>keras.Input(shape=(n_features,))<br/><br/>21 numbers per patient<br/>(from build_preprocessor)"]

    D1["Dense(64, relu)<br/>kernel_regularizer=l2(config.l2)<br/><br/>64 neurons, each sees the 21 inputs<br/>1 408 weights"]
    DR1["Dropout(0.3)<br/><br/>switches off 30 % of the<br/>64 outputs, at random"]

    D2["Dense(32, relu)<br/>kernel_regularizer=l2(config.l2)<br/><br/>32 neurons, each sees the 64 outputs<br/>2 080 weights"]
    DR2["Dropout(0.3)<br/><br/>switches off 30 % of the<br/>32 outputs, at random"]

    OUT["Dense(1, sigmoid)<br/><br/>1 neuron, squeezes the result<br/>between 0 and 1<br/>33 weights"]

    P["🔢 OUTPUT<br/><br/>one probability per patient<br/>shape (n_patients, 1)"]

    IN --> D1 --> DR1 --> D2 --> DR2 --> OUT --> P

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    class IN,P data
    class D1,D2,OUT learn
    class DR1,DR2 step
```

About 3 500 weights in total (1 408 + 2 080 + 33 = 3 521). They are the only thing the training changes.

**Then `model.compile(...)` chooses two things:**
- **loss** = `binary_crossentropy`: the error to reduce. It punishes a low probability when there was a stroke, and
  a high probability when there was none.
- **optimizer** = `Adam(learning_rate=config.learning_rate)`: the method that moves the weights to reduce the loss.

**The three tools against memorising (overfitting):**

| Tool | Where | What it does |
|---|---|---|
| Dropout | after each hidden layer | the network cannot rely on one neuron, so it learns more general rules |
| L2 | on the weights of each hidden layer | large weights cost extra in the loss, so the network prefers simple rules |
| EarlyStopping | in `fit_keras` (next section) | stops when the validation loss stops improving |

Dropout only works **during training**. When the model predicts, Keras switches it off by itself.

---

## 4. The training (`fit_keras`)

```mermaid
flowchart TD
    A["📚 X_train, y_train (3 065 patients)<br/>📋 X_val, y_val (1 022 patients)"]
    S["keras.utils.set_random_seed(config.seed)<br/><br/>fixes the random choices of Python, NumPy and TensorFlow<br/>done BEFORE building, because the starting weights are drawn there"]
    B["model = build_model(X_train.shape[1], config)"]

    subgraph LOOP ["ONE EPOCH = one pass over the train set (repeated up to config.epochs times)"]
        direction TB
        E1["🧠 model.fit<br/>train patients, in batches of config.batch_size (64)<br/>after each batch: Adam moves the weights to lower the loss<br/>Dropout is active"]
        E2["model scores the validation patients<br/>→ val_loss<br/>the weights are NOT changed here, Dropout is off"]
        E3{"val_loss lower than<br/>the best one so far?"}
        E4["🧠 remember these weights as the best<br/>wait = 0"]
        E5["wait = wait + 1"]
        E6{"wait == config.patience (10)?"}
        E1 --> E2 --> E3
        E3 -- yes --> E4
        E3 -- no --> E5 --> E6
    end

    STOP["⛔ EarlyStopping stops the training"]
    END["epoch limit reached (200)<br/>(rare: early stopping usually comes first)"]
    R["restore_best_weights=True<br/><br/>the model goes back to the weights of the BEST epoch,<br/>not the last one"]
    OUT["📦 return model, history<br/><br/>history.history['val_loss'] = the loss of each epoch<br/>(used later for the loss curves, T15)"]

    A --> S --> B --> E1
    E4 --> E1
    E6 -- no --> E1
    E6 -- yes --> STOP --> R
    E1 -. "after epoch 200" .-> END --> R
    R --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class A,OUT data
    class S,B,E2,E5,R step
    class E1,E4 learn
    class E3,E6 check
    class STOP,END err
```

**Why the validation set?** The train loss always goes down: with enough epochs the network learns the train patients
by heart. The validation patients are never used to move the weights. If their loss goes up while the train loss goes
down, the network has started to memorise, and that is the moment to stop.

**Why `restore_best_weights=True`?** Without it you keep the weights of the last epoch, which is `patience` epochs
after the best moment, when the network already started to overfit.

**Why the seed is set first:** the starting weights are random. With another seed you get another starting point and
another result. With the same seed and the same config, two runs give the same predictions (tested).

---

## 5. What is learned, and from which data

```mermaid
flowchart TB
    TRAIN["📚 TRAIN (3 065 patients)"]
    VAL["📋 VALIDATION (1 022 patients)"]
    TEST["🔒 TEST (1 022 patients)"]
    W["🧠 the weights of the network<br/><br/>only the train patients move them"]
    STOPDEC["decision: when to stop,<br/>which epoch to keep"]
    FINAL["final score of the chosen model<br/>(T23, once)"]

    TRAIN -- "moves the weights" --> W
    VAL -- "measures only" --> STOPDEC
    W --> STOPDEC
    TEST -. "never read by this file" .-> FINAL

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class TRAIN,VAL data
    class W learn
    class STOPDEC check
    class TEST,FINAL err
```

`run()` only calls `load_part("train")` and `load_part("val")`. The test set is looked at once, for the final model.

---

## 6. The script from start to end (`run()`)

This is what `uv run python -m ictus.models.keras_nn` does.

```mermaid
flowchart TD
    L["load_part('train'), load_part('val')<br/><br/>reads data/splits/train.csv and val.csv<br/>(created by: uv run python -m ictus.split)"]

    P1["🧠 preprocessor = build_preprocessor()<br/>X_train = preprocessor.fit_transform(train)<br/><br/>learns mean, std and BMI median on TRAIN only<br/>→ 3 065 × 21 numbers"]
    P2["X_val = preprocessor.transform(val)<br/><br/>same rules, nothing re-learned<br/>→ 1 022 × 21 numbers"]
    CAST[".astype('float32')<br/><br/>the number format Keras works with"]
    Y["y_train, y_val = train[TARGET], val[TARGET]<br/><br/>the answer: stroke 0 or 1"]

    FIT["model, history = fit_keras(X_train, y_train, X_val, y_val)<br/><br/>section 4"]
    EP["print: stopped after N epochs, best epoch K<br/>(np.argmin of history val_loss)"]

    PRED["p_val = model.predict(X_val)<br/><br/>one probability per patient"]
    MET["metrics = compute_metrics(y_val, p_val, THRESHOLD)<br/><br/>val_recall, val_precision, val_f1,<br/>val_auc_roc, val_auc_pr<br/>(same names as the MLflow runs, tracking.py)"]
    OUT["🖨️ prints the metrics"]

    L --> P1 --> P2
    P1 --> CAST
    P2 --> CAST
    L --> Y
    CAST --> FIT
    Y --> FIT
    FIT --> EP --> PRED --> MET --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    class L,Y,OUT data
    class P2,CAST,FIT,EP,PRED,MET step
    class P1 learn
```

**Why the preprocessor is called here and not inside `fit_keras`:** a Keras network does not fit inside a scikit-learn
`Pipeline` as the baseline's logistic regression does. So the two steps stay separate here, and the future model
package (T20) will assemble preprocessor + network into one object for the API.

---

## 7. Saving and loading

```mermaid
flowchart LR
    M["🧠 trained model"]
    S["save_model(model, path)<br/><br/>creates the folder if needed<br/>model.save(path)"]
    F["📦 network.keras<br/><br/>architecture + weights<br/>+ compile settings"]
    L["load_model(path)<br/><br/>keras.saving.load_model"]
    M2["🧠 same model<br/>same predictions"]

    M --> S --> F --> L --> M2

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    class F data
    class S,L step
    class M,M2 learn
```

**Why `.keras` and never pickle or joblib:** it is the official Keras format, it keeps the whole network in one file,
and it does not run code when it is read (pickle can). The scikit-learn preprocessor is saved separately with joblib.

---

## 8. How to read the output

First run of `run()` on the real split (seed 42, exploratory, not a final result):

```
Stopped after 58 epochs, best epoch 48
Validation metrics at threshold 0.5:
  val_recall     0.000
  val_precision  0.000
  val_f1         0.000
  val_auc_roc    0.848
  val_auc_pr     0.244
Train-validation gap: not reported here; `keras_runs.py` reports it once the threshold is tuned.
```

| Line | How to read it |
|---|---|
| `Stopped after 58 epochs, best epoch 48` | early stopping waited 10 epochs (`patience`), then went back to epoch 48 |
| `val_recall` and `val_precision` = 0 | **not a bug.** Only ~5 % of patients have a stroke, and the network never goes above 42 %, so at threshold 0.5 it always answers "no" |
| `val_auc_roc` = 0.848 | the network ranks patients with a stroke above the others well (0.5 = chance) |
| `val_auc_pr` = 0.244 | more telling here than AUC-ROC. A random model scores about 0.05 (the stroke rate), so 0.244 is clearly better |
| no train-validation gap | recall is 0 on both sides at 0.5, so a gap of 0 would prove nothing. It comes back with the tuned threshold (`keras_runs.py`) |

**Compared with the logistic regression baseline (same split and preprocessor):** the AUC-ROC is the same
(0.848 vs 0.850) and the AUC-PR is very close (0.244 vs 0.232). With 50 strokes in validation, one patient moves the
recall by 2 points, so this difference is **noise**: at this stage the two models are equivalent.
The recall at threshold 0.5 is **not comparable**: the baseline uses `class_weight="balanced"` and this first network did not.
(T19 added `class_weight` as an option and tuned the threshold: results in `keras_runs.md` and in the README.)

**What comes next for the imbalance:**

```mermaid
flowchart LR
    NOW["T13 (this output)<br/>no class_weight<br/>threshold 0.5<br/>recall = 0"]
    CW["T19 (done): config.class_weight = True<br/>balanced_class_weight: n / (2 × count of the class)<br/>a missed stroke costs about 20 times more<br/>in the loss"]
    TH["T19 (done): the threshold is chosen<br/>on VALIDATION, with precision ≥ 0.15"]
    SEL["T21: model chosen by the written rule<br/>T23: test looked at once"]

    NOW --> CW --> TH --> SEL

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    class NOW data
    class CW,TH step
    class SEL check
```

---

## 9. The pieces of the code, in plain words

| Name in the code | In plain words | Learns from the train set? |
|---|---|---|
| `KerasConfig` | the settings of the network | no |
| `build_model()` | draws and compiles the network (weights start random) | no |
| `fit_keras()` | trains it, stops it in time, keeps the best epoch | **yes** (the weights) |
| `balanced_class_weight()` | the weight of each class from the train labels (used only if `class_weight=True`) | **yes** (counts the train labels) |
| `save_model()` / `load_model()` | write and read the `.keras` file | no |
| `run()` | the script: data → preprocessing → training → metrics | no (it calls the pieces above) |
| `THRESHOLD` | 0.5, **not tuned**, on purpose | no |

## 10. The tests that guard each rule (`back/tests/test_keras_nn.py`)

They use small synthetic data, so they are fast and need no CSV.

| Rule | Test |
|---|---|
| layers, dropout rate, L2 and learning rate follow the config | `test_architecture_follows_the_config` |
| default network is 64 → 32 → 1 | `test_default_architecture_is_64_then_32` |
| every output is a probability between 0 and 1 | `test_output_is_a_probability` |
| training stops early and keeps the best weights | `test_early_stopping_stops_and_keeps_the_best_weights` |
| the `.keras` file reloads with the same predictions | `test_saved_keras_file_reloads_with_the_same_predictions` |
| same seed twice gives the same predictions | `test_same_seed_twice_gives_the_same_predictions` |
