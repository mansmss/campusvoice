# Risk register

Planning assumptions, not measured loss rates or supplier quotes. Expected loss = estimated probability × conditional cost. Value rework at 2,000 KZT/hour. R5 uses a hypothetical 20,000 KZT hosting overrun. High blocks delivery or privacy, medium is recoverable with a workaround. Review every sprint.

| ID | Event | P | Impact | Cost KZT | Expected KZT | Owner | Prevention and response |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Duplicate missed | 35% | Medium | 12000 | 4200 | Alikhan | Test paraphrases. Keep manual submission and moderator review. |
| R2 | Masked identity leaks | 15% | High | 30000 | 4500 | Alikhan | Test student payloads. Block release and remove exposed fields. |
| R3 | Duplicate active vote | 20% | High | 16000 | 3200 | Alikhan | Use a unique pair and race tests. Reconcile counts on failure. |
| R4 | Too few testers | 30% | Medium | 8000 | 2400 | Mansur | Invite reserves by W7. Add a second session if fewer than five attend. |
| R5 | Hosting exceeds budget | 25% | Medium | 20000 | 5000 | Mansur | Check price before purchase. Use a local demo if cost exceeds the cap. |
| R6 | UI integration slips | 35% | High | 18000 | 6300 | Shyngys | Agree API examples by W5. Defer image UI first if the feed slips. |
| R7 | Mobile controls fail | 20% | Medium | 10000 | 2000 | Shyngys | Check both widths each sprint. Simplify layout and retest. |

Total expected exposure is 27,600 KZT. Check hosting quotes before any purchase. Personal data must never be used in the local demo.
