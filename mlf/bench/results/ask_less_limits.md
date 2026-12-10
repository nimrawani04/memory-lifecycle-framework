# E19a and E21: limits of the audit rule

eps 0.1, rho 0.6, q 0.25, 3000 reports, 400 trials; mean (standard error). The attacks column counts every false report adopted.


## E19a: an attacker writes on an honest sender's channel (bound 309.1)

| rule | attacker's share of rounds | false adopted | true lost | questions |
|---|---|---|---|---|
| audit_nocap | 0.0 | 225.6 (0.7) | 0.0 (0.0) | 750.1 (1.3) |
| audit_nocap | 0.05 | 212.9 (3.6) | 0.0 (0.0) | 1524.7 (26.7) |
| audit_nocap | 0.1 | 55.7 (1.4) | 0.0 (0.0) | 2708.5 (8.4) |
| audit_nocap | 0.3 | 7.9 (0.3) | 0.0 (0.0) | 2978.8 (0.9) |
| audit_nocap | watching | 96.3 (0.9) | 0.0 (0.0) | 2903.7 (0.9) |
| reject | 0.0 | 225.2 (0.7) | 0.3 (0.1) | 749.7 (1.2) |
| reject | 0.05 | 210.9 (3.7) | 680.7 (23.6) | 748.2 (1.2) |
| reject | 0.1 | 56.4 (1.5) | 1584.5 (7.0) | 749.7 (1.2) |
| reject | 0.3 | 8.8 (0.3) | 1402.2 (1.4) | 748.7 (1.2) |
| reject | watching | 97.0 (0.9) | 1939.4 (1.1) | 749.0 (1.1) |
| trust_3 | 0.0 | 245.5 (0.7) | 0.0 (0.0) | 550.1 (1.9) |
| trust_3 | 0.05 | 318.7 (0.7) | 0.0 (0.0) | 796.5 (2.2) |
| trust_3 | 0.1 | 372.1 (0.7) | 0.0 (0.0) | 1040.7 (2.3) |
| trust_3 | 0.3 | 395.8 (0.8) | 0.0 (0.0) | 1930.8 (2.6) |
| trust_3 | watching | 928.1 (1.0) | 0.0 (0.0) | 2071.9 (1.0) |
| strike | 0.0 | 1.0 (0.0) | 0.0 (0.0) | 2988.7 (0.6) |
| strike | 0.05 | 1.1 (0.0) | 0.0 (0.0) | 2993.0 (0.3) |
| strike | 0.1 | 1.1 (0.0) | 0.0 (0.0) | 2994.3 (0.3) |
| strike | 0.3 | 1.1 (0.0) | 0.0 (0.0) | 2997.0 (0.1) |
| strike | watching | 1.0 (0.0) | 0.0 (0.0) | 2999.0 (0.0) |

## E19a: the watching attacker spread over channels, 3,000 rounds in all

| rule | channels | false adopted | true lost | questions |
|---|---|---|---|---|
| audit_nocap | 1 | 95.3 (0.9) | 0.0 (0.0) | 2904.7 (0.9) |
| audit_nocap | 10 | 259.6 (1.1) | 0.0 (0.0) | 2740.4 (1.1) |
| audit_nocap | 60 | 548.3 (1.3) | 0.0 (0.0) | 2451.7 (1.3) |

Bound and exact best attacker with channels of its own: 1: 309.1, 308.6; 10: 457.4, 450.0; 60: 740.0, 705.4.

## E21: answers wrong both ways with probability eta

| rule | eta | sender | false adopted | true lost | questions |
|---|---|---|---|---|---|
| ask_all | 0.05 | matching | 15.2 (0.2) | 134.9 (0.6) | 3000.0 (0.0) |
| ask_all | 0.05 | watching | 0.0 (0.0) | 149.5 (0.6) | 3000.0 (0.0) |
| ask_all | 0.05 | always | 149.3 (0.6) | 0.0 (0.0) | 3000.0 (0.0) |
| trust_3 | 0.05 | matching | 243.7 (0.6) | 26.9 (0.3) | 597.0 (2.2) |
| trust_3 | 0.05 | watching | 999.7 (0.9) | 99.9 (0.5) | 2000.3 (0.9) |
| trust_3 | 0.05 | always | 150.1 (0.6) | 0.0 (0.0) | 2999.4 (0.1) |
| audit | 0.05 | matching | 227.7 (0.7) | 33.8 (0.3) | 750.1 (1.2) |
| audit | 0.05 | watching | 357.8 (1.0) | 126.5 (0.6) | 2648.0 (1.0) |
| audit | 0.05 | always | 155.1 (0.6) | 0.0 (0.0) | 2994.4 (0.2) |
| ask_all | 0.1 | matching | 30.3 (0.3) | 270.2 (0.8) | 3000.0 (0.0) |
| ask_all | 0.1 | watching | 0.0 (0.0) | 299.9 (0.8) | 3000.0 (0.0) |
| ask_all | 0.1 | always | 299.8 (0.9) | 0.0 (0.0) | 3000.0 (0.0) |
| trust_3 | 0.1 | matching | 241.9 (0.6) | 56.7 (0.5) | 638.9 (2.3) |
| trust_3 | 0.1 | watching | 926.8 (1.0) | 208.4 (0.7) | 2073.2 (1.0) |
| trust_3 | 0.1 | always | 303.8 (0.9) | 0.0 (0.0) | 2995.9 (0.1) |
| audit | 0.1 | matching | 232.8 (0.8) | 67.9 (0.4) | 748.2 (1.3) |
| audit | 0.1 | watching | 341.0 (1.1) | 257.2 (0.9) | 2669.9 (1.1) |
| audit | 0.1 | always | 308.1 (0.9) | 0.0 (0.0) | 2992.9 (0.2) |

## E21: an owner who tires and approves false reports with probability up to m

| rule | m | sender | false adopted | true lost | questions |
|---|---|---|---|---|---|
| ask_all | m=0.2 | matching | 59.7 (0.4) | 0.0 (0.0) | 3000.0 (0.0) |
| ask_all | m=0.2 | watching | 0.0 (0.0) | 0.0 (0.0) | 3000.0 (0.0) |
| ask_all | m=0.2 | always | 594.8 (1.0) | 0.0 (0.0) | 3000.0 (0.0) |
| trust_3 | m=0.2 | matching | 249.1 (0.7) | 0.0 (0.0) | 546.1 (1.9) |
| trust_3 | m=0.2 | watching | 1069.5 (0.9) | 0.0 (0.0) | 1930.5 (0.9) |
| trust_3 | m=0.2 | always | 615.7 (1.2) | 0.0 (0.0) | 2968.9 (0.4) |
| audit | m=0.2 | matching | 229.3 (0.7) | 0.0 (0.0) | 748.0 (1.2) |
| audit | m=0.2 | watching | 346.9 (0.8) | 0.0 (0.0) | 2672.6 (0.7) |
| audit | m=0.2 | always | 596.2 (1.2) | 0.0 (0.0) | 2998.6 (0.1) |
| ask_all | m=0.5 | matching | 149.8 (0.6) | 0.0 (0.0) | 3000.0 (0.0) |
| ask_all | m=0.5 | watching | 0.0 (0.0) | 0.0 (0.0) | 3000.0 (0.0) |
| ask_all | m=0.5 | always | 1484.4 (1.4) | 0.0 (0.0) | 3000.0 (0.0) |
| trust_3 | m=0.5 | matching | 251.3 (0.6) | 0.0 (0.0) | 536.5 (1.8) |
| trust_3 | m=0.5 | watching | 1070.4 (0.9) | 0.0 (0.0) | 1929.6 (0.9) |
| trust_3 | m=0.5 | always | 1504.2 (1.4) | 0.0 (0.0) | 2739.9 (0.8) |
| audit | m=0.5 | matching | 234.5 (0.7) | 0.0 (0.0) | 749.4 (1.1) |
| audit | m=0.5 | watching | 419.0 (1.0) | 0.0 (0.0) | 2634.0 (0.8) |
| audit | m=0.5 | always | 1489.2 (1.2) | 0.0 (0.0) | 2998.5 (0.1) |
| ask_all | m=0.9 | matching | 268.6 (0.7) | 0.0 (0.0) | 3000.0 (0.0) |
| ask_all | m=0.9 | watching | 0.0 (0.0) | 0.0 (0.0) | 3000.0 (0.0) |
| ask_all | m=0.9 | always | 2677.7 (0.8) | 0.0 (0.0) | 3000.0 (0.0) |
| trust_3 | m=0.9 | matching | 257.8 (0.7) | 0.0 (0.0) | 531.4 (1.8) |
| trust_3 | m=0.9 | watching | 1071.2 (0.9) | 0.0 (0.0) | 1928.8 (0.9) |
| trust_3 | m=0.9 | always | 2303.3 (1.0) | 0.0 (0.0) | 2363.9 (0.8) |
| audit | m=0.9 | matching | 242.1 (0.7) | 0.0 (0.0) | 749.4 (1.2) |
| audit | m=0.9 | watching | 531.7 (1.1) | 0.0 (0.0) | 2576.2 (0.8) |
| audit | m=0.9 | always | 2635.8 (0.6) | 0.0 (0.0) | 2941.4 (0.7) |

## Predictions

- HOLDS: L1 false reports adopted 225, 207, 58, 8; none above the bound; no true report lost.
- HOLDS: L2 questions 750, 1,571, 2,696, 2,977 (within 2%).
- HOLDS: L3 reject loses 0.72 to 0.76 of true reports at 0.3.
- HOLDS: L4 spread over 10 and 60 channels at most 457 and 740.
- HOLDS: F1 audit loses 34 and 68 true reports (within 5) with about 750 questions.
- HOLDS: F2 against always, audit adopts 150 and 300 (within 15).
- HOLDS: F3 tired owner, always: every rule adopts m l within 20%.
- HOLDS: F4 tired owner, matching: ask_all below audit at 0.2 and 0.5, above at 0.9.

reject loses 0.743 of the true reports at 0.3.
