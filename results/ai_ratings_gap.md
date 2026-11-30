# Why do AI notes get fewer ratings?

Main population created 2026-05-01 to 2026-09-06. 'Ratings' = ratings up to lock time. 'AI' = apiEarnedIn author. Counts only.

## 1. The gap
| author | notes | mean ratings | median ratings | % under 5 | % 10 or more |
|---|---|---|---|---|---|
| AI | 151,521 | 28.6 | 10.0 | 31.2 | 50.2 |
| other | 177,386 | 62.0 | 16.0 | 24.8 | 60.9 |

## 2. By how early the note comes after the post
| latency | author | notes | mean ratings | median ratings | % under 5 | % 10 or more |
|---|---|---|---|---|---|---|
| 1: under 15 min | AI | 1,214 | 22.5 | 8.0 | 38.2 | 45.6 |
| 1: under 15 min | other | 2,901 | 64.0 | 10.0 | 34.0 | 51.6 |
| 2: 15-60 min | AI | 9,925 | 29.1 | 9.0 | 33.0 | 49.2 |
| 2: 15-60 min | other | 9,497 | 73.5 | 14.0 | 30.0 | 57.1 |
| 3: 1-6 h | AI | 61,079 | 32.6 | 12.0 | 27.3 | 54.9 |
| 3: 1-6 h | other | 48,786 | 80.5 | 22.0 | 19.2 | 67.6 |
| 4: 6-24 h | AI | 73,053 | 25.3 | 8.0 | 33.5 | 47.0 |
| 4: 6-24 h | other | 78,458 | 59.3 | 17.0 | 22.1 | 63.4 |
| 5: over 24 h | AI | 6,250 | 27.1 | 7.0 | 37.8 | 44.4 |
| 5: over 24 h | other | 37,744 | 40.8 | 9.0 | 35.7 | 48.8 |

## 3. First note on the post vs. a later note
| position | author | notes | mean ratings | median ratings | % under 5 | % 10 or more |
|---|---|---|---|---|---|---|
| first note on post | AI | 117,241 | 27.2 | 9.0 | 32.4 | 48.8 |
| first note on post | other | 142,104 | 54.0 | 14.0 | 26.4 | 58.7 |
| later note | AI | 34,280 | 33.1 | 11.0 | 27.0 | 55.0 |
| later note | other | 35,282 | 94.3 | 25.0 | 18.3 | 69.8 |

## 4. Media notes
| type | author | notes | mean ratings | median ratings | % under 5 | % 10 or more |
|---|---|---|---|---|---|---|
| media note | other | 14,786 | 78.3 | 21.0 | 18.1 | 67.5 |
| regular note | AI | 151,521 | 28.6 | 10.0 | 31.2 | 50.2 |
| regular note | other | 162,600 | 60.6 | 15.0 | 25.4 | 60.3 |

## 5. How ratings arrive
| author | median hours to first rating | % of ratings within 24h | % from population-sampled (notification) ratings | mean population-sampled ratings per note |
|---|---|---|---|---|
| AI | 0.21 | 88.5 | 2.9 | 0.83 |
| other | 0.18 | 85.1 | 2.3 | 1.41 |

## 6. By the post's request signal (notes created 2026-08-13 to 09-06; highest feed the post reached)
| level | author | notes | mean ratings | median ratings | % under 5 | % 10 or more |
|---|---|---|---|---|---|---|
| no request in file | AI | 8,234 | 17.2 | 6.0 | 40.9 | 39.0 |
| no request in file | other | 17,502 | 24.6 | 8.0 | 34.7 | 47.0 |
| XL only | AI | 7,055 | 16.8 | 7.0 | 38.7 | 40.3 |
| XL only | other | 4,761 | 51.6 | 19.0 | 20.4 | 65.3 |
| Large | AI | 11,388 | 24.1 | 8.0 | 34.0 | 46.5 |
| Large | other | 7,213 | 69.7 | 25.0 | 17.0 | 71.3 |
| Small / in-app | AI | 5,722 | 64.7 | 26.0 | 11.2 | 76.8 |
| Small / in-app | other | 4,441 | 147.7 | 56.0 | 8.5 | 84.4 |

## 7. AI share of notes by request signal (same notes)
| level | AI share of notes % | notes |
|---|---|---|
| Large | 61.2 | 18,601 |
| Small / in-app | 56.3 | 10,163 |
| XL only | 59.7 | 11,816 |
| no request in file | 32.0 | 25,736 |

## 8. Poisson regression: ratings per note, AI vs. other (rate ratio; 1.00 = no gap)
| model | AI rate ratio | 95% CI |
|---|---|---|
| AI only (unadjusted) | 0.46 | 0.45 to 0.47 |
| + latency | 0.42 | 0.41 to 0.43 |
| + latency, first note, other notes, media, month | 0.46 | 0.45 to 0.47 |

A ratio of 0.60 means AI notes get 40% fewer ratings. If it moves toward 1.00 as factors are added, those factors explain part of the gap. Unobserved post visibility (views, followers) is not in the data.