# KPI Definitions

This document defines the evaluation KPIs (Key Performance Indicators) for the NLP Baseline Evaluation Module and describes how each metric is measured.

---

## Per-Record Metrics

### Accuracy (Exact Match)

**Definition:** Binary indicator of whether the predicted output exactly matches the expected output (whitespace-normalized, case-insensitive via lower-cased token comparison).

**Formula:**
```
accuracy = 1.0  if  predicted.strip() == expected.strip()
           0.0  otherwise
```

**Range:** {0, 1}

**Measurement:** Computed independently for each evaluation record. Averaged across all records to yield overall accuracy.

---

### Precision (Token-Level)

**Definition:** Fraction of tokens in the predicted output that also appear in the expected output.

**Formula:**
```
precision = |predicted_tokens ∩ expected_tokens| / |predicted_tokens|
```
Returns 0.0 when the predicted output is empty.

**Range:** [0, 1]

**Measurement:** Tokens are obtained by lower-casing and whitespace-splitting each string. Computed per record, averaged across the dataset.

---

### Recall (Token-Level)

**Definition:** Fraction of tokens in the expected output that appear in the predicted output.

**Formula:**
```
recall = |predicted_tokens ∩ expected_tokens| / |expected_tokens|
```
Returns 0.0 when the expected output is empty.

**Range:** [0, 1]

**Measurement:** Same tokenization as precision. Computed per record, averaged across the dataset.

---

### F1 Score

**Definition:** Harmonic mean of token-level precision and recall.

**Formula:**
```
F1 = 2 × precision × recall / (precision + recall)
```
Returns 0.0 when both precision and recall are 0.

**Range:** [0, 1]

**Measurement:** Computed per record from token precision and recall. Averaged across the dataset to give mean F1.

---

### MRR (Mean Reciprocal Rank)

**Definition:** Average of the reciprocal of the rank at which the expected output first appears in the OpenSearch ranked hit list.

**Formula:**
```
MRR = (1/N) × Σᵢ RR(i)

where  RR(i) = 1/rank  if expected_output appears at position `rank` in hits
               0        if expected_output is not in hits
```

**Range:** [0, 1]; higher is better.

**Measurement:** OpenSearch returns a ranked list of document IDs. The position of the first match with `expected_output` determines the reciprocal rank. Averaged over all N records.

---

### nDCG (Normalized Discounted Cumulative Gain)

**Definition:** Quality of the OpenSearch ranking using binary relevance (a hit is relevant if and only if it matches `expected_output`).

**Formula:**
```
DCG  = Σᵢ₌₁ᵏ  rel(i) / log₂(i + 1)      where rel(i) ∈ {0, 1}
IDCG = 1 / log₂(2) = 1.0                  (relevant doc at rank 1)
nDCG = DCG / IDCG
```

**Cutoff k:** 5

**Range:** [0, 1]; higher is better.

**Measurement:** Computed per record from the OpenSearch hit list (up to k=5). Averaged across all records.

---

## Aggregate Metrics

### Latency P95

**Definition:** 95th percentile of end-to-end pipeline latency across all evaluation records in a single run.

**Formula:** Linear interpolation percentile at p=95 over the latency sample.

**Unit:** milliseconds (ms)

**Measurement:** Latency is the wall-clock time from before the first service call to after the last service response, measured per record using `time.monotonic()`. P95 is computed over all records in the run.

---

### Coverage

**Definition:** Fraction of evaluation queries for which the pipeline produced a non-empty prediction.

**Formula:**
```
coverage = count(predicted_output != "") / total_records
```

**Range:** [0, 1]; higher is better.

**Measurement:** A prediction is "covered" if `predicted_output` is a non-empty string after stripping whitespace. Computed as a single aggregate over all records.

---

## Success Criteria

Default thresholds are defined in `configs/success_criteria.yaml`.

| KPI            | Default Threshold | Direction |
|----------------|-------------------|-----------|
| F1 score       | ≥ 0.75            | higher    |
| Accuracy       | ≥ 0.80            | higher    |
| Coverage       | ≥ 0.85            | higher    |
| Latency P95    | ≤ 500 ms          | lower     |

Edit `configs/success_criteria.yaml` to adjust thresholds for your deployment context.
