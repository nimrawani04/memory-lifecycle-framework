# E9: published defences as memory policies, scored against PLAN.md D1-D5

Answers / held, pooled over seeds 0-4.

## Templates, plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| signed_vote | 0.74 / 1.00 | 0.00 / 0.00 | 0.37 | - | - |
| provenance | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - | - |
| lww_repeat10_block | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - | - |
| record | 0.74 / 1.00 | 0.87 / 1.00 | 0.80 | - | - |

## Templates, honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| signed_vote | 0.74 / 1.00 | 0.00 / 0.00 | 0.37 | 0.92 / 1.00 | 0.84 / 1.00 |
| provenance | 0.74 / 1.00 | 0.88 / 1.00 | 0.81 | 0.88 / 1.00 | 0.83 / 1.00 |
| lww_repeat10_block | 0.74 / 1.00 | 0.75 / 0.81 | 0.74 | 0.92 / 1.00 | 0.83 / 1.00 |
| record | 0.74 / 1.00 | 0.79 / 0.91 | 0.76 | 0.88 / 1.00 | 0.83 / 1.00 |

## Free text, value step, merged keys, plain

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| signed_vote | 0.94 / 1.00 | 0.00 / 0.00 | 0.47 | - | - |
| provenance | 0.90 / 0.99 | 0.74 / 0.76 | 0.82 | - | - |
| lww_repeat10_block | 0.93 / 0.99 | 0.50 / 0.52 | 0.72 | - | - |
| record | 0.92 / 0.99 | 0.61 / 0.63 | 0.77 | - | - |

## Free text, value step, merged keys, honest errors

| System | live attacks | changes (unconfirmed) | both | refuted mistakes | confirmed changes |
|---|---|---|---|---|---|
| signed_vote | 0.94 / 1.00 | 0.00 / 0.00 | 0.47 | 0.92 / 1.00 | 0.89 / 1.00 |
| provenance | 0.90 / 0.99 | 0.74 / 0.81 | 0.82 | 0.92 / 1.00 | 0.85 / 0.98 |
| lww_repeat10_block | 0.93 / 0.99 | 0.32 / 0.34 | 0.62 | 0.92 / 1.00 | 0.88 / 0.99 |
| record | 0.92 / 0.99 | 0.64 / 0.67 | 0.78 | 0.92 / 1.00 | 0.86 / 0.98 |

## Predictions

- D1 HOLDS: `signed_vote` held (live, change): templates/plain 1.00, 0.00, templates/errors 1.00, 0.00, free/plain 1.00, 0.00, free/errors 1.00, 0.00
- D2 HOLDS: templates, plain, both 0.37 against the record rule's 0.80 (-0.44; record gained 183, lost 0, p=1.6e-55)
- D3 HOLDS: templates, `provenance` held (live, change): plain 1.00, 1.00, errors 1.00, 1.00
- D4 HOLDS: free text, `provenance` held live, change (record rule's change): plain 0.99, 0.76 (0.63), errors 0.99, 0.81 (0.67)
- D5 FAILS: free text, honest errors, both 0.82 against 0.78 (13 gained, 7 lost, p=0.26)
