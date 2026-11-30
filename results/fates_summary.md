# Fate table summary

Output: fates.parquet (sample-mod 1). Counts only.

## A. Table size
| notes | in main window | in extended window | deleted-like | AI authors |
|---|---|---|---|---|
| 3,455,402 | 1,634,642 | 3,336,511 | 463,203 | 357,365 |

## B. Fates in the main window
Main population = in notes table, misleading class. S2 = every status-history note in the window (deleted included, no class filter).
| fate | main population | % | S2 | % |
|---|---|---|---|---|
| Published | 139,408 | 11.4% | 143,616 | 8.8% |
| Published-then-removed | 29,135 | 2.4% | 31,273 | 1.9% |
| Rated not helpful | 52,903 | 4.3% | 102,518 | 6.3% |
| Near miss | 23,834 | 1.9% | 25,627 | 1.6% |
| Unresolved | 714,311 | 58.4% | 989,386 | 60.5% |
| Under-rated | 263,082 | 21.5% | 342,222 | 20.9% |
| Total | 1,222,673 | 100% | 1,634,642 | 100% |

## C. S2 in the main window: final status by ratings up to lock (used to check against the 1% sample)
| final status | ratings up to lock | notes |
|---|---|---|
| CURRENTLY_RATED_HELPFUL | 10+ | 143,503 |
| CURRENTLY_RATED_HELPFUL | 5-9 | 113 |
| CURRENTLY_RATED_NOT_HELPFUL | 1-4 | 139 |
| CURRENTLY_RATED_NOT_HELPFUL | 10+ | 61,016 |
| CURRENTLY_RATED_NOT_HELPFUL | 5-9 | 8,753 |
| NEEDS_MORE_RATINGS | 0 | 2,195 |
| NEEDS_MORE_RATINGS | 1-4 | 340,083 |
| NEEDS_MORE_RATINGS | 10+ | 863,235 |
| NEEDS_MORE_RATINGS | 5-9 | 215,605 |

## D. Notes in the notes table with no status-history row (never scored)
| notes |
|---|
| 254,804 |
