# Gate dependency map — executed r4 100%-gross contract

```mermaid
flowchart TD
 A[XNYS valid slot and full-session LONG] --> B[Completed raw signal prefix / prior daily closes]
 B --> C[Rank top/bottom basket and tenure buffer]
 C --> D[Initial LONG basket frozen while unfunded]
 D --> E[Exact current origin / ticker / fold S2C and b/floor]
 E --> F[Rolling and EWMA: all last 60 same-clock matured moves finite]
 F --> G[Every selected name and all four arms finite q]
 G --> H[Received mark age <=5min; global four-arm in-flight hold]
 H --> I[Shared membership committed]
 I --> J[Each account: NAV/state, side budget, cap water-fill, bands]
 J --> K[Signed net physical ticket; 10-minute expiry]
 K --> L[Next valid raw open; received prior volume <=1%; cash/collateral/caps]
 L --> M[Partial/full fill and known-receipt lock]
 M --> N[Inventory, actions, borrow and forced risk reductions]
```

Exact path/function/line locations are in REASON_DICTIONARY_CODE_LOCATIONS.csv.
`common_ready` tests only the selected basket, usually ten names, not every name
in the 20-stock universe. One missing risk-arm q for one selected stock vetoes all
four arms. This is intentional matched-gate behavior, not evidence that EQUAL
mathematically requires a neural forecast. A standalone EQUAL population is a
separate unpaired analysis. Physical/capital checks occur AFTER this veto and thus
cannot explain rejection before source admission.

Original flag order: empty-direction/capacity flag; each selected ticker's missing
q then stale mark; global in-flight hold. The first string flag is preserved as
the primary failure. The subtype CLASSICAL/S2C is a diagnostic lookup, not a logged
inside-ufunc short-circuit. Disjoint primary labels sum to every rejected event;
OVERLAPPING_EVENT_COUNTS are event counts, while original repeated ticker flags
and SOURCE_* counts are name-level and must not be summed as disjoint events.

RiskInputs.control uses `valid=(count==len(sample)) & (count>=40)`. At every actual
event the window is 60; therefore 59/60 valid is rejected despite the minimum-40
language in proposals. This is inherited explicit strict-known-missing policy,
not an accidental typo that can be silently corrected. source_movements uses only
the two genuine endpoint prices; missing one anchor/endpoint creates NaN. It does
NOT require all 240 intervening minute bars. build chooses same-slot endpoints
matured strictly before origin+2; values never rebuilds the window when queried at
a later candidate decision.

Initial pending_initial branch precedes `elif weekly`. Until funding, even a new
weekly review reuses the launch basket. On 2024-08-22 the original January-2021
basket's control mask finally passes. The directional snapshot is 914 sessions old;
the sizing forecast remains the genuine CURRENT origin. Do not call the forecast
itself three years stale. r4 logged signal_latest_complete as current origin even
on these reused-signal events; corrected diagnostic cutoff/source_signal_origin
fields expose the actual signal lineage rather than accepting that generic label.

Pre-rejection cash/claims, locates, individual action-state checks and actual
provider receipt timestamps were not saved as per-event gates. They remain
UNOBSERVABLE_FROM_SAVED_FIELDS. No hidden financing failure is invented. Fills are
conditional simulated raw-open executions, never certified quotes or broker fills.
