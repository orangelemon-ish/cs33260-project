# Fate table summary

Output: fates_sample100.parquet (sample-mod 100). Counts only.

## A. Table size
| notes | in main window | in extended window | deleted-like | AI authors |
|---|---|---|---|---|
| 34,644 | 16,253 | 33,434 | 4,709 | 3,573 |

## B. Fates in the main window
Main population = in notes table, misleading class. S2 = every status-history note in the window (deleted included, no class filter).
| fate | main population | % | S2 | % |
|---|---|---|---|---|
| Published | 1,365 | 11.2% | 1,415 | 8.7% |
| Published-then-removed | 299 | 2.5% | 317 | 2.0% |
| Rated not helpful | 506 | 4.2% | 969 | 6.0% |
| Near miss | 216 | 1.8% | 235 | 1.4% |
| Unresolved | 7,066 | 58.0% | 9,801 | 60.3% |
| Under-rated | 2,722 | 22.4% | 3,516 | 21.6% |
| Total | 12,174 | 100% | 16,253 | 100% |

## C. S2 in the main window: final status by ratings up to lock (used to check against the 1% sample)
| final status | ratings up to lock | notes |
|---|---|---|
| CURRENTLY_RATED_HELPFUL | 10+ | 1,415 |
| CURRENTLY_RATED_NOT_HELPFUL | 1-4 | 1 |
| CURRENTLY_RATED_NOT_HELPFUL | 10+ | 585 |
| CURRENTLY_RATED_NOT_HELPFUL | 5-9 | 93 |
| NEEDS_MORE_RATINGS | 0 | 22 |
| NEEDS_MORE_RATINGS | 1-4 | 3,495 |
| NEEDS_MORE_RATINGS | 10+ | 8,474 |
| NEEDS_MORE_RATINGS | 5-9 | 2,168 |

## D. Check against ratings_checks.md (sample-mod 100)
Section C should read: Helpful 10+ = 1,415; Not Helpful 1-4 = 1, 5-9 = 93, 10+ = 585; NMR 0 = 22, 1-4 = 3,495, 5-9 = 2,168, 10+ = 8,474 (16,253 notes).
