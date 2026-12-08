# Automated Test Cases Catalog (`https://wordcounter.net/`)

All scenarios execute against `https://wordcounter.net/` using **default settings only** and validate:
1. `# of words` (across top banner, footer banner, and sidebar `#word_count`)
2. `# of characters` (across top banner, footer banner, and sidebar `#character_count`)
3. Top repeated words (up to Top 3) and their exact repetition counts in **Keyword Density (`x1`)**

---

## 1. Happy Path Scenarios (`@pytest.mark.happy_path`)

| ID | Scenario | Input Summary | Expected Words | Expected Chars | Expected Top 3 Keyword Density |
|---|---|---|---:|---:|---|
| `TC-HP-01` | Standard text with distinct Top 3 keywords | 10 cybersecurity words with clear repetition hierarchy | `10` | `105` | `cybersecurity: 4`, `threat: 3`, `detection: 2` |
| `TC-HP-02` | Multi-line text with default stop-word filtering | Lumu two-line sample containing `\n` and stop word `"and"` | `16` | `116` | `lumu: 6`, `illuminates: 3`, `attacks: 2` |
| `TC-HP-03` | Case-insensitivity & punctuation normalization | `"Security, SECURITY! security. Security? Threat! threat; THREAT: Alert, ALERT."` | `9` | `77` | `security: 4`, `threat: 3`, `alert: 2` |
| `TC-HP-04` | Dynamic recalculation when replacing text | `"lumu lumu attacks"` replaced by 6-word cybersecurity sentence | `3` -> `6` | `17` -> `65` | `cybersecurity: 3`, `threat: 2`, `detection: 1` |
| `TC-HP-05` | Hyphenated compound words | `"zero-trust"` (x3), `"test-case"` (x2), `"cyber-defense"` (x1) | `6` | `66` | `zero-trust: 3`, `test-case: 2`, `cyber-defense: 1` |

---

## 2. Boundary Condition Scenarios (`@pytest.mark.boundary`)

| ID | Scenario | Input Summary | Expected Words | Expected Chars | Expected Top 3 Keyword Density |
|---|---|---|---:|---:|---|
| `TC-BC-01` | Empty editor (initial load & after clearing) | `""` -> non-empty -> `""` | `0` | `0` | Empty state (`0` items) |
| `TC-BC-02` | Minimum non-empty boundary (singular labels) | `"a"` (stop word) then `"hello"` | `1` / `1` | `1` / `5` | Empty (`"a"`) / `hello: 1` (`"hello"`) |
| `TC-BC-03` | Fewer than 3 unique keywords | `"alpha alpha beta"` (only 2 unique words) | `3` | `16` | `alpha: 2`, `beta: 1` (`2` items total) |
| `TC-BC-04` | Exact tie in Top 3 keyword frequencies | `"apple apple banana banana cherry cherry date"` | `7` | `44` | `apple: 2`, `banana: 2`, `cherry: 2` |
| `TC-BC-05` | Large 600-word payload | `300x malware` + `200x phishing` + `100x firewall` | `600` | `5099` | `malware: 300`, `phishing: 200`, `firewall: 100` |

---

## 3. Negative & Special Input Scenarios (`@pytest.mark.negative`)

| ID | Scenario | Input Summary | Expected Words | Expected Chars | Expected Top 3 Keyword Density |
|---|---|---|---:|---:|---|
| `TC-NEG-01` | Spaces-only input | `"     "` (5 spaces) | `0` | `5` | Empty state (`0` items) |
| `TC-NEG-02` | Newlines-only input | `"\n\n\n"` (3 line breaks) | `0` | `0` | Empty state (`0` items) |
| `TC-NEG-03` | Special symbols-only input | `"@#$% @#$%"` | `0` | `9` | Empty state (`0` items) |
| `TC-NEG-04` | Stop-words-only input | `"the and or but in on at to for of with"` | `11` | `38` | Empty state (`0` items) |
| `TC-NEG-05` | Repeated numbers & symbol noise mixed with text | `"123 123 123 @#$% test-case test-case 456"` | `6` | `40` | `test-case: 2` (`1` item; numbers & symbols excluded) |
