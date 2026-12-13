# preprocessing.py: what is this file for?

**In one sentence:** it turns a patient's record (text and numbers) into a list of 21 numbers,
because a model can only read numbers.

File: `back/src/ictus/preprocessing.py` · The same code is used for training AND for the application.

**How to read the boxes:** normal text explains, text in `code` names the function or class that is called.

**Colour legend (valid for all diagrams)**

| Colour | Meaning |
|---|---|
| 🟦 Blue | data (input, output) |
| 🟩 Green | a step that computes or converts |
| 🟧 Orange | a check or a decision |
| 🟪 Purple | something that is **learned from the train set** (mean, median, neighbours) |
| 🟥 Red | an error |

> This page is a hand-written copy of `preprocessing.py` (columns, steps, test names):
> **update it whenever `preprocessing.py` changes.**

---

## 1. Overview: 3 steps in a row

Everything is assembled by `build_preprocessor()`, which returns a `Pipeline` of 3 named steps: `fields`, `encode`, `impute`.

```mermaid
flowchart LR
    IN["📋 PATIENT RECORD<br/><br/>10 fields: gender, age, hypertension,<br/>heart_disease, ever_married, work_type,<br/>Residence_type, avg_glucose_level,<br/>bmi, smoking_status<br/><br/>= RAW_FIELDS"]

    E1["① PREPARE<br/><br/>step 'fields'<br/>DerivedFields(bmi_flag)<br/><br/>Clean + add 2 indicators:<br/>bmi_missing, high_glucose"]

    E2["② CONVERT TO NUMBERS<br/><br/>step 'encode'<br/>ColumnTransformer([...])<br/><br/>numbers: StandardScaler<br/>text: OneHotEncoder"]

    E3["③ FILL THE BMI<br/><br/>step 'impute'<br/>BmiImputer(strategy,<br/>bmi_column, distance_columns)<br/><br/>If the BMI is empty, guess it"]

    OUT["🔢 21 NUMBERS<br/><br/>np.ndarray<br/>get_feature_names_out()<br/>gives the 21 names"]

    IN --> E1 --> E2 --> E3 --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    class IN,OUT data
    class E1,E2,E3 step
```

**Why 3 steps?** Each has a simple role and can be tested alone.
A `Pipeline` is a chain: the output of one step is the input of the next.

---

## 2. What the pipeline "learns" (and only on the train set)

```mermaid
flowchart TB
    TRAIN["📚 TRAINING DATA<br/>(train, 3,065 patients)"]
    LEARN["🧠 preprocessor.fit(train)<br/><br/>calls fit() of each step:<br/>• StandardScaler.fit: mean and standard deviation<br/>  of age, avg_glucose_level, bmi<br/>• BmiImputer.fit: median of the BMI<br/>  (SimpleImputer.fit) or patients of the train set<br/>  (KNNImputer.fit)"]
    NEW["🆕 NEW PATIENTS<br/>(validation, test, application)"]
    USE["preprocessor.transform(patients)<br/><br/>applies what was kept,<br/>without recomputing anything"]
    WHY["⚠️ WHY?<br/>If these values were computed with the test set,<br/>the model would have seen the answers in advance.<br/>This is called 'data leakage'."]

    TRAIN --> LEARN --> USE
    NEW --> USE
    WHY -.- LEARN

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef warn fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    class TRAIN,NEW data
    class LEARN learn
    class USE step
    class WHY warn
```

---

## 3. Step ① PREPARE (class `DerivedFields`, method `transform`)

Nothing is learned here: `fit()` just returns `self`. These are fixed rules, applied patient by patient.

```mermaid
flowchart TD
    A["📋 Table of patients (DataFrame X)"]
    B{"for field in RAW_FIELDS:<br/>field in X.columns?"}
    ERR["❌ raise ValueError<br/>'Missing columns: age, ...'"]
    C["X[RAW_FIELDS]<br/><br/>keeps the 10 fields by name<br/>id and stroke are ignored"]
    D[".astype(dict.fromkeys(NUMERIC, float))<br/><br/>age, glucose, bmi as numbers<br/>(None becomes NaN)"]
    F["if bmi_flag:<br/>fields['bmi_missing'] =<br/>fields['bmi'].isna().astype(int)<br/><br/>1 if the BMI is empty, otherwise 0"]
    G["fields['high_glucose'] =<br/>(avg_glucose_level >= HIGH_GLUCOSE_MG_DL)<br/>.astype(int)<br/><br/>HIGH_GLUCOSE_MG_DL = 126"]
    H["📋 Table of 12 columns<br/>(11 if bmi_flag=False)"]

    A --> B
    B -- no --> ERR
    B -- yes --> C --> D --> F --> G --> H

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef err fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    class A,H data
    class C,D,F,G step
    class B check
    class ERR err
```

**Why two indicators?**
- `bmi_missing`: patients without a BMI have more strokes (19.9 % against 4.3 %). If we fill the BMI without saying so,
  we lose this information.
- `high_glucose`: above 126 mg/dL is the diabetic range (a fixed medical threshold, not learned).
  It is computed **before** the glucose scale is changed, otherwise 126 would no longer mean anything.

---

## 4. Step ② CONVERT TO NUMBERS (`ColumnTransformer`)

Three groups of columns, three treatments. The groups are the lists `NUMERIC`, `passthrough` and `CATEGORIES`.

```mermaid
flowchart LR
    subgraph G1 ["GROUP 1: the measurements  ('num', NUMERIC)"]
        direction TB
        N1["age · avg_glucose_level · bmi"]
        N2["StandardScaler()<br/><br/>new = (value − mean) / standard deviation<br/><br/>e.g. age 67 → +1.1"]
        N1 --> N2
    end

    subgraph G2 ["GROUP 2: already 0 / 1  ('flags', passthrough)"]
        direction TB
        F1["BINARY = hypertension, heart_disease<br/>+ bmi_missing + high_glucose"]
        F2["passthrough<br/><br/>nothing is changed"]
        F1 --> F2
    end

    subgraph G3 ["GROUP 3: the categories  ('cat', CATEGORIES)"]
        direction TB
        C1["gender · ever_married · work_type<br/>Residence_type · smoking_status"]
        C2["OneHotEncoder(<br/>categories=CATEGORIES.values(),<br/>handle_unknown='ignore',<br/>sparse_output=False)<br/><br/>e.g. Private → 0 1 0 0"]
        C1 --> C2
    end

    OUT["🔢 3 + 4 + 14 = 21 columns"]

    N2 --> OUT
    F2 --> OUT
    C2 --> OUT

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef plain fill:#f1f5f9,stroke:#64748b,stroke-width:2px,color:#0f172a
    class OUT data
    class N1,F1,C1 plain
    class N2 learn
    class F2,C2 step
```

**Why put everything on the same scale?** Age goes from 0 to 82 and BMI from 10 to 98. Without it, the big numbers
would crush the small ones in the model's calculation.

**One-hot example** with `work_type`. The columns are in a fixed order, written in `CATEGORIES`:

| The patient is... | Govt_job | Private | Self-employed | children |
|---|---|---|---|---|
| Private | 0 | **1** | 0 | 0 |
| Never_worked (no column of its own) | 0 | 0 | 0 | 0 |
| A word never seen | 0 | 0 | 0 | 0 |

The last case does not crash (`handle_unknown="ignore"`): we simply get zeros. The choices are written in the code
so that the 21 columns stay identical, even if a small piece of the data does not contain every value.

---

## 5. Step ③ FILL THE BMI (class `BmiImputer`)

Models do not accept an empty cell. Two methods are possible, chosen with `build_preprocessor(bmi_imputer=...)`.
The class finds the columns by **position** (`bmi_column`), because after step ② it is only a numpy array.

```mermaid
flowchart TD
    START["🔢 Table of 21 columns (np.ndarray)<br/>some BMI values are empty (NaN)"]
    CHOICE{"self.strategy?"}

    subgraph MED ["METHOD 'median' (default)"]
        direction TB
        M1["🧠 BmiImputer.fit<br/>self.imputer_ = SimpleImputer(strategy='median')<br/>fit on the bmi column of the train set only"]
        M2["BmiImputer.transform<br/>imputer_.transform(...)<br/>every empty BMI gets the median"]
        M1 --> M2
    end

    subgraph KNN ["METHOD 'knn'"]
        direction TB
        K1["🧠 BmiImputer.fit<br/>self.imputer_ = KNNImputer(n_neighbors=5)<br/>fit on all the columns, but the distance uses<br/>`distance_columns` only"]
        K2["BmiImputer.transform<br/>imputer_.transform(...)<br/>1. finds the 5 closest patients<br/>2. BMI = average of their BMI"]
        K1 --> K2
    end

    COPY["table[:, bmi_column] = filled[...]<br/>only the bmi column is copied back,<br/>into a copy: np.array(X)"]
    DONE["🔢 Table of 21 columns<br/>no empty cell left"]

    START --> CHOICE
    CHOICE -- median --> M1
    CHOICE -- knn --> K1
    M2 --> COPY
    K2 --> COPY
    COPY --> DONE

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef learn fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95
    classDef check fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    class START,DONE data
    class M2,K2,COPY step
    class M1,K1 learn
    class CHOICE check
```

**How the KNN decides "who looks alike":** it measures a distance between two patients, by adding up the gaps
column by column:

```
distance = square root( gap_age² + gap_glucose² + gap_hypertension² + ... )
```

The smaller the distance, the more alike the patients are.
Empty columns are ignored in this calculation. Only `distance_columns` take part: age, glucose, bmi,
hypertension, heart_disease and high_glucose. The one-hot columns and `bmi_missing` are left out, so they
cannot outweigh age and glucose.

---

## 6. One patient, from start to end

```mermaid
flowchart TD
    P["📋 RECORD<br/>Man, 67 years old, glucose 228,<br/>BMI unknown, Never_worked, hypertension yes"]

    P1["① DerivedFields.transform<br/>• bmi_missing = 1<br/>• high_glucose = 1 (because 228 ≥ 126)"]

    P2["② ColumnTransformer.transform<br/>• StandardScaler: age 67 → around +1<br/>• StandardScaler: glucose 228 → around +1.5<br/>• bmi stays NaN for now<br/>• OneHotEncoder: gender_Male = 1, gender_Female = 0<br/>• OneHotEncoder: work_type = 0, 0, 0, 0 (Never_worked has no column)"]

    P3["③ BmiImputer.transform<br/>BMI = median of the train set<br/>(SimpleImputer)"]

    R["🔢 21 NUMBERS<br/>sent to the model"]

    P --> P1 --> P2 --> P3 --> R

    classDef data fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef step fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    class P,R data
    class P1,P2,P3 step
```

---

## 7. The pieces of the code, in plain words

| Name in the code | In plain words | Learns from the train set? |
|---|---|---|
| `DerivedFields` | prepares the fields and creates the 2 indicators | no |
| `StandardScaler` | puts age, glucose and BMI on the same scale | yes (mean, standard deviation) |
| `OneHotEncoder` | turns text into 0/1 columns | no (choices written in `CATEGORIES`) |
| `BmiImputer` | fills the empty BMI values | yes (median or neighbours) |
| `build_preprocessor()` | assembles the 3 steps, without training them | no |

## 8. The tests that guard each rule (`back/tests/test_preprocessing.py`)

| Rule | Test |
|---|---|
| 21 columns, in the right order | `test_output_columns_follow_the_contract` |
| no empty cell left, for the 4 combinations of options | `test_every_option_fills_every_blank` |
| empty BMI → median of the train set + indicator at 1 | `test_default_fills_a_blank_bmi_...` |
| the KNN uses patients that look alike | `test_knn_estimates_bmi_from_similar_patients` |
| no leakage: only the train statistics are used | `test_statistics_come_from_the_rows_given_to_fit` |
| glucose ≥ 126 → indicator | `test_high_glucose_flag` |
| unknown category → only zeros | `test_unseen_gender_encodes_as_all_zeros` |
| Never_worked gets no work_type column (all zeros) | `test_never_worked_belongs_to_no_work_type` |
| the saved file gives the same result | `test_saved_preprocessor_gives_the_same_output` |
