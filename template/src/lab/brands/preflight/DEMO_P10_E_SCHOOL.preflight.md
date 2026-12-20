# Brand pre-flight: Kestrel Bay College Basketball (DEMO_P10_E_SCHOOL)

type **academy** · tone **community** · demo **True** · ERROR 0 · WARN 1 · FIXED 1

palette: primary `#123F35` · accent `#8FD3E8` · ink `#FFFFFF` · defence `#9CA8A9` · error (defensive errors only) `#E04A3F`

| check | value | min | |
|---|---|---|---|
| number_on_jersey | 11.74 | 3 | ok |
| home_vs_rival_jersey | 9.76 | 3 | ok |
| accent_on_theme_navy | 7.07 | 2 | ok |
| ink_on_primary | 11.74 | 4.5 | ok |
| text_on_identity_tile | 11.74 | 3 | ok |
| accent_text_on_primary (large) | 7.07 | 3 | ok |

## Findings
- **INFO** `concept_label`: is_demo = true: every output carries "Concept identity · not a real academy"
- **FIXED** `wordmark_overflow`: name too wide for the grid intro in Inter Tight (1273 px > 900 px, each word, uppercase): intro switched to institutional
- **WARN** `error_on_primary`: defensive-error red #E04A3F on primary #123F35 = 2.92 (< 3): error marks rely on the court, not the cards
- **INFO** `crest`: generated crest /home/user/wt/client2/template/public/lab/brands/DEMO_P10_E_SCHOOL_crest.png
- **INFO** `ts_qc`: lab-brand-qc.mts PASS

Concept identity, not a real academy. Invented for demonstration; not trademark-checked.
