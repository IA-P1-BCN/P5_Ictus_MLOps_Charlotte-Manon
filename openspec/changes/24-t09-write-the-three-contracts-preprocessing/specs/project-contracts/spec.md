# Spec Delta

## Purpose
Written contracts (preprocessing, API, model package) that let both teammates work against stable interfaces.

## ADDED Requirements

### Requirement: Predict request contract
The API contract SHALL define the raw patient fields, allow a null `bmi`, and offer a non-binary gender option.

#### Scenario: Predict request contract
- **WHEN** a client reads `docs/tech.md`
- **THEN** it can build a valid request without knowing the preprocessing

#### Scenario: Field list
- **WHEN** the contract is read
- **THEN** it lists age, gender, hypertension, heart disease, ever married, work type, residence type, average glucose level, BMI and smoking status with types and allowed values

#### Scenario: Optional BMI
- **WHEN** a client omits `bmi` or sends null
- **THEN** the contract says the request is valid and the server fills the value as chosen in issue #73

#### Scenario: Derived values
- **WHEN** a client looks for `bmi_missing` or `high_glucose` in the request
- **THEN** the contract says they are computed server-side and a request that sends them, or any unknown field, gets a 422

#### Scenario: Error format
- **WHEN** a request is invalid
- **THEN** the contract defines the error body and the status 422

### Requirement: Model package contract
The model package SHALL accept raw patient fields and return a probability and a label using the stored threshold.

#### Scenario: Model package contract
- **WHEN** a caller passes raw fields to the package
- **THEN** it returns probability and label without any extra preprocessing

#### Scenario: Output fields
- **WHEN** a caller reads the package contract
- **THEN** it names probability, label and threshold and their ranges

#### Scenario: Versioning
- **WHEN** the model is retrained
- **THEN** the contract says the package carries a version that `/model-info` returns

### Requirement: Preprocessing and split contract
The preprocessing contract SHALL name the split files, the seed, the columns produced and the rules of docs/DECISIONS.md section 4b.

#### Scenario: Both teammates agree
- **WHEN** the contracts are merged
- **THEN** both have approved the pull request, so neither is blocked by an unwritten rule
