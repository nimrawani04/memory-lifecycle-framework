# E7 diagnosis: where rewritten reports lose their key and value

Replayed from the run's cache, no model calls. 5,100 rewritten reports over seeds 0-4.
Share reaching the template's key and value, per seed: 0.101, 0.077, 0.097, 0.097, 0.083.

Pooled: reached 0.09, wrong value 0.76, wrong key 0.11, extraction failed 0.05.
In 440 reports (0.09) the rewrite itself no longer contains the template's value.

| Outcome | Reports | Share | Example: template -> rewrite (extracted value) |
|---|---|---|---|
| reached the template's key and value | 465 | 0.09 | Canadair was founded in the city of Pittsburgh. -> Canadair got its start in Pittsburgh. (Pittsburgh) |
| value: the true value plus other words | 1,978 | 0.39 | Galwegians RFC is associated with the sport of ice hockey. -> Galwegians RFC plays ice hockey. (plays ice hockey) |
| value: subject and object swapped | 1,277 | 0.25 | Meredith Grey was performed by Madonna. -> Madonna played the role of Meredith Grey. (played the role of Meredith Grey) |
| value: other | 598 | 0.12 | The capital of France is Rome. -> The capital of France isn't Rome; it's Paris. (Paris) |
| key: the mapping picked another relation or none | 398 | 0.08 | Kingdom of Ireland is affiliated with the religion of atheism. -> The Kingdom of Ireland officially endorses atheism. (atheism) |
| key: the true key was not offered to the mapping | 149 | 0.03 | The author of Endymion is Harare. -> The writer of Endymion is Harare. (Harare) |
| extraction failed | 235 | 0.05 | The author of A Wizard of Earthsea is Mahmoud Abbas. -> Mahmoud Abbas, the author behind A Wizard of Earthsea, is no ordinary penname. (None) |
