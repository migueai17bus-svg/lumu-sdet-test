# Plan de Trabajo – Prueba Técnica SDET (Lumu Technologies)

> **Idioma de los entregables finales:** Inglés (código, `AGENTS.md`, `README.md`, reportes y commits).  
> **Stack confirmado:** Python 3 + Pytest + Playwright (`pytest-playwright`).

---

## 1. Resumen de Entregables

| # | Componente | Entregable esperado | Ubicación en repo | Estado |
|---|---|---|---|---|
| **0** | Guía de arquitectura y agentes | Contexto técnico, selectores DOM verificados, reglas y comandos | `AGENTS.md` | Completado |
| **1** | Automated Test Suite (`wordcounter.net`) | Suite Pytest + Playwright (POM) + reporte resumen obligatorio | `automated-tests/` | Completado |
| **2** | Failure Report (`wordcounter.net`) | Reporte estructurado de defectos y oportunidades de mejora | `docs/failure-report.md` | Pendiente |
| **3** | UX Matters | Reporte con 3 problemas de UX en una web pública conocida | `docs/ux-report.md` | Pendiente |
| **4** | Word Frequency Counter | Algoritmo propio en Python + histograma + complejidad + unit tests | `word-frequency-counter/` | Pendiente |
| **General** | Documentación principal | `README.md` con instrucciones detalladas y suposiciones | `README.md` | Pendiente |

---

## 2. Estructura del Repositorio

```text
lumu-sdet-test/
├── AGENTS.md                      # Guía técnica, reglas de arquitectura y referencia DOM de wordcounter.net
├── plan.md                        # Plan maestro de ejecución
├── README.md                      # Instrucciones de instalación, ejecución y suposiciones documentadas
├── requirements.txt               # Dependencias Python (pytest, playwright, pytest-playwright)
├── pytest.ini                     # Configuración de Pytest, markers (happy_path, boundary, negative)
├── automated-tests/               # Punto 1: Suite automatizada para https://wordcounter.net/
│   ├── conftest.py                # Fixtures de Playwright/POM y hooks del reporte resumen obligatorio
│   ├── pages/
│   │   ├── __init__.py
│   │   └── word_counter_page.py   # Page Object Model con selectores reales verificados
│   ├── reporters/
│   │   ├── __init__.py
│   │   └── summary_reporter.py    # Generador de reporte resumen (Markdown, HTML, JSON + consola)
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_word_counter.py   # Casos Happy Path, Boundary Conditions y Negative Test Cases
│   │   └── test_summary_reporter.py # Pruebas unitarias del generador de reportes (incluyendo fallos)
│   └── reports/                   # Carpeta de salida para summary-report.md / .html / .json
├── word-frequency-counter/        # Punto 4: Algoritmo contador de frecuencia de palabras (Python)
│   ├── src/
│   ├── tests/
│   └── sample_input.txt
└── docs/
    ├── failure-report.md          # Punto 2: Defectos y mejoras en wordcounter.net
    ├── ux-report.md               # Punto 3: 3 problemas de UX con pasos y evidencia
    └── assets/                    # Evidencia visual
```

---

## 3. Hallazgos Verificados del DOM en `https://wordcounter.net/`

Inspección realizada sin modificar ninguna configuración por defecto:

- **Editor principal:** `textarea#box`
- **Contador superior:** `#top_counter h1 span.counted[data-tr-detail="words_characters"]` (formato `" <N> word(s) <M> character(s)"`, usa singular cuando es `1`).
- **Contador inferior:** `.panel-footer h4 span.counted[data-tr-detail="words_characters"]`
- **Panel lateral *Details*:**
  - Palabras: `#word_count` (entero exacto)
  - Caracteres: `#character_count` (entero exacto)
- **Sección *Keyword Density*:**
  - Contenedor: `#kwd-density` (expandido por defecto, pestaña activa `#consecutive-1-link.active_consecutive` -> `x1`).
  - Lista de datos: `#kwd-accordion-data`
  - Estado vacío (`0` keywords): `#kwd-accordion-data p.message_for_empty_panel` (`"Start typing your document to get a list of most used keywords"`).
  - Ítems poblados: `#kwd-accordion-data a.list-group-item`
    - Palabra: `span.word`
    - Repeticiones y porcentaje: `span.badge` (formato `" <count> (<pct>%)"`, ej. `" 4 (40%)"`).
- **Reglas de negocio por defecto observadas:**
  - Saltos de línea (`\n`) **no** suman caracteres; espacios (`" "`) **sí** suman caracteres pero no palabras.
  - *Stop words* en inglés (`and`, `the`, `a`, `or`, `in`, `on`, etc.) se cuentan en `#word_count` y `#character_count`, pero se **excluyen** de *Keyword Density*.
  - Números (`123`, `456`) se cuentan como palabras, pero se **excluyen** de *Keyword Density*.
  - Símbolos puros (`@#$%`) **no** se cuentan como palabras (sí como caracteres) y no aparecen en *Keyword Density*.
  - Palabras con guion (`test-case`) cuentan como **1 palabra** y se mantienen intactas en *Keyword Density*.
  - Mayúsculas y signos de puntuación adjuntos se normalizan a minúsculas sin puntuación en *Keyword Density*.
  - Empates de frecuencia respetan el orden de primera aparición en el texto.

---

## 4. Catálogo de Casos de Prueba (Punto 1 – Python + Pytest)

### A. Happy Paths (`@pytest.mark.happy_path`)
- **`TC-HP-01`:** Texto estándar con Top 3 palabras repetidas claramente diferenciadas (`10` palabras, `105` caracteres, Top 3: `cybersecurity: 4`, `threat: 3`, `detection: 2`).
- **`TC-HP-02`:** Texto multilínea con filtrado por defecto de *stop words* (texto de ejemplo de Lumu: `16` palabras, `116` caracteres, Top 3: `lumu: 6`, `illuminates: 3`, `attacks: 2`).
- **`TC-HP-03`:** Normalización de mayúsculas/minúsculas y signos de puntuación adjuntos (`9` palabras, `77` caracteres, Top 3: `security: 4`, `threat: 3`, `alert: 2`).
- **`TC-HP-04`:** Actualización reactiva al reemplazar texto existente por otro nuevo sin recargar la página.
- **`TC-HP-05`:** Palabras compuestas con guion tratadas como unidad en conteo y Top 3 (`zero-trust: 3`, `test-case: 2`, `cyber-defense: 1`).

### B. Boundary Conditions (`@pytest.mark.boundary`)
- **`TC-BC-01`:** Límite vacío (`""`) al cargar y tras limpiar texto previo (`0` palabras, `0` caracteres, *Keyword Density* vacío).
- **`TC-BC-02`:** Límite mínimo de 1 carácter / 1 palabra (gramática singular `"1 word 1 character"` con `"a"` filtrada como *stop word*, y `"hello"` -> `"1 word 5 characters"` con `hello: 1`).
- **`TC-BC-03`:** Menos de 3 palabras clave únicas (`"alpha alpha beta"` -> solo 2 ítems en *Keyword Density*: `alpha: 2`, `beta: 1`).
- **`TC-BC-04`:** Empate exacto de frecuencias en el Top 3 (`"apple apple banana banana cherry cherry date"` -> `apple: 2`, `banana: 2`, `cherry: 2` por orden de aparición).
- **`TC-BC-05`:** Volumen alto de texto (`600` palabras, `5099` caracteres, Top 3: `malware: 300`, `phishing: 200`, `firewall: 100`).

### C. Negative Test Cases (`@pytest.mark.negative`)
- **`TC-NEG-01`:** Entrada compuesta únicamente por espacios en blanco (`"     "` -> `0` palabras, `5` caracteres, *Keyword Density* vacío).
- **`TC-NEG-02`:** Entrada compuesta únicamente por saltos de línea (`"\n\n\n"` -> `0` palabras, `0` caracteres, *Keyword Density* vacío).
- **`TC-NEG-03`:** Entrada compuesta únicamente por símbolos especiales (`"@#$% @#$%"` -> `0` palabras, `9` caracteres, *Keyword Density* vacío).
- **`TC-NEG-04`:** Entrada compuesta únicamente por *stop words* (`"the and or but in on at to for of with"` -> `11` palabras, `38` caracteres, `0` ítems en *Keyword Density*).
- **`TC-NEG-05`:** Mezcla de números, símbolos y palabras (`"123 123 123 @#$% test-case test-case 456"` -> `6` palabras, `40` caracteres, números y símbolos excluidos de *Keyword Density*, quedando solo `test-case: 2`).

---

## 5. Orden de Ejecución y Estado

- [x] **Fase 1:** Inspección real del DOM y comportamiento por defecto de `https://wordcounter.net/`.
- [x] **Fase 2:** Definición de stack Python + Pytest + Playwright, actualización de `plan.md` y creación de `AGENTS.md`.
- [x] **Fase 3:** Implementación del Punto 1 (POM, Summary Reporter en Markdown/HTML/JSON y 15 escenarios Happy Path / Boundary / Negative).
- [ ] **Fase 4:** Implementación del Punto 4 (Algoritmo Word Frequency Counter en Python + pruebas unitarias + análisis de complejidad).
- [ ] **Fase 5:** Redacción del Punto 2 (`docs/failure-report.md`) y Punto 3 (`docs/ux-report.md`).
- [ ] **Fase 6:** `README.md` final en inglés, validación integral y preparación para GitHub.
