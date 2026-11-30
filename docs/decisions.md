# decisions.md

Logged = decided. Open items sit at the end of each week. The long Week 1 version is in `decisions_archive_week1.md`.

## Research questions (final)

**Topic:** why proposed Community Notes fail to become Helpful, and whether requests and AI writers change that.

**RQ1 (requests and speed).** For posts first eligible between 2026-08-13 and 2026-10-12:
- (a) How quickly does a first note follow the first request (the XL time), and does this differ by the highest request feed the post later reached (XL only, Large, or Small = in-app display)?
- (b) Among posts that reach in-app display with no note yet, what share get a first note within 24 hours (6 and 72 hours secondary), and how often is that first note AI-written?

*Descriptive; no causal claims.*

**RQ2 (failure modes).** For notes created 2024-12-13 to 2026-09-06 (extended series from 2023-02-01):
- (a) What share of notes ends in each fate: Published, Published-then-removed, Rated not helpful, Near miss, Unresolved, Under-rated?
- (b) How do these shares change month by month as scoring rules change and ratings per note fall?
- (c) Do fates differ for AI-written vs. other notes, once deleted notes are included?

**Working expectation (from the 1% sample, to be tested):** most failures are notes that were rated but not resolved, not notes that went unrated; under-rating may rise in 2026 as ratings per note fall.

**Out of scope:** causal effects of requests, language splits, requester-level analysis (not in the data).

## Findings

### RQ2: why do notes fail?

**Answer.** Most notes (about 82%) end with no verdict. Through early 2026 the main cause was notes that were rated but never reached consensus. Since about April 2026 it is increasingly notes that never get enough ratings, because rating attention has thinned while AI writers now produce about half of all notes.

1. **Most notes get no verdict.** Published 11.4% (8.8% counting deleted notes); Unresolved 58.4%, Under-rated 21.5%, Near miss 1.9%. *(Table 1)*
2. **The main reason shifted in 2026.** Under-rated rose from 20.2% to 28.8% (Mar to Aug 2026). Under the strict 10-rating rule it rose from 33.1% to 44.7% and overtook Unresolved (about 37.9%) from about April. *(Figs 1, 2)*
3. **Rating attention thinned for everyone.** Median ratings per human note fell from 35 to 15 (Sep 2025 to Aug 2026). About 85% of the rise in Under-rated is within author type; 15% comes from AI notes' growing share. *(Fig 3)*
4. **AI writers are central, but their notes get fewer ratings once AI is at scale.** They wrote about 48% of notes (Sep to Oct 2026) and about 56% of Helpful notes (Jun 2026). With deleted notes counted they are Published more often than human notes (9 to 10% vs. 5 to 7%) but get fewer ratings (median 9 vs. 15). The gap appeared only from Mar and Apr 2026 and is not explained by timing, note order, media, or request level. *(Fig 3, Table 3)*

### RQ1: do requests lead to fast notes?

**Answer.** Mostly no. Most requested posts never get a note. Where one comes, it comes within minutes to hours, mostly from AI writers. When a post reaches the in-app alert with no note, about half get one within a day: AI writers within the first hour, humans over the following day. Descriptive only.

1. **Most requested posts get no note.** Within 72 hours of the first request: XL only 10.0%, Large 36.1%, Small/in-app 66.6%. Higher request levels also mark more visible posts. *(Fig 4a, Table 2)*
2. **When a note comes, it comes fast.** Median 0.2 to 0.8 hours; about 80% of notes on XL-only and Large posts arrive in the first hour; AI wrote 56 to 72% of first notes within a day. *(Fig 4a)*
3. **At in-app display, about half still get a first note within a day.** 35.3% already had one; of the other 14,739 posts, 46.3% got one within 6 hours and 52.4% within 24 hours. AI first notes plateau near 28% within an hour; other first notes rise steadily to about 24% by 24 hours. *(Fig 4b)*
4. **Request signal ties the two questions together.** Notes on posts that reached the Small feed are Published 15.8% of the time and Under-rated 10.0%, against 9 to 11% and 27 to 37% on posts with weaker or no request signal; the failures there shift to Unresolved (64.3%). *(Table 4)*

**Limits.** Observational data with no post views; deleted AI notes (about 20%) are missing from first-note timing; AI authors identified by current enrollment state; scoring rules changed many times; the request file is post-level with about 75 days of coverage.

**Paper figures and tables.** Fig 1 monthly fates; Fig 2 Under-rated baseline vs. strict; Fig 3 author type; Fig 4 RQ1 curves (a, b); Table 1 fate definitions and shares; Table 2 RQ1 results; Table 3 AI vs. human notes. Appendix: sensitivity runs, ratings-gap strata and regression, data and rule-change dates, the Jul 2024 data break.

## Glossary

| Term | Meaning |
|---|---|
| Post | An X post, identified by `tweetId`. |
| Note | A proposed piece of context on a post, written by a volunteer or an AI; a proposal until the community approves it. |
| Rating | A contributor's vote on a note: helpful, somewhat helpful, or not helpful. |
| Top Writer | A writer with at least 4% of notes rated Helpful and writing impact (Helpful minus Not Helpful notes) of at least 10; only they see request alerts. |
| Status | Needs More Ratings (NMR, the default), Currently Rated Helpful (CRH, shown to everyone), or Currently Rated Not Helpful (CRNH). |
| Bridging | A note becomes Helpful only if raters who usually disagree both rate it helpful; since 2025-03-27 it needs at least 5 raters on each side, so about 10 ratings. |
| Lock | X freezes a note's status about two weeks after creation; we treat it as the final status. |
| Fate | Our outcome label for a note, in order of precedence: Published (final Helpful); Published-then-removed (was Helpful, is not); Rated not helpful; Near miss (met Helpful criteria but held by a stability rule, ended NMR); Unresolved (NMR, 5+ ratings); Under-rated (NMR, fewer than 5 ratings). |
| Request | A user with a verified phone number clicks "Request Community Note" on a post. |
| Display criteria (alert) | Top Writers see an alert for 24 hours when requests reach MAX(4, views / 25,000), or 2 requests come from medium-score requestors, or 1 from a high-score requestor. |
| Eligible | A post met the display criteria; we see the time, not whether anyone saw the alert. |
| Requestor helpfulness score | A requestor's record of requests that led to Helpful notes; a better score lets fewer requests trigger an alert. |
| Feeds (XL / Large / Small) | Nested lists of posts offered to AI writers through the API: XL needs about one request, Large more, Small matches in-app display. The larger XXL feed is not in our file. |
| AI note writer | Automated writer admitted since 2025-09-02, identified by `apiEarnedIn`; wrote about 48% of notes in Sep and Oct 2026. |
| Deleted-like note | In status history but not in the notes table, probably deleted; AI writers delete many of their own. |
| At-risk post | An eligible post with no note yet when it became eligible. |
| Main window | RQ2: notes created 2024-12-13 to 2026-09-06. RQ1: the request file covers only about Aug 13 to Oct 27, 2026. |

## Week 1: data and design

### Decisions

| ID | Decision | Notes |
|---|---|---|
| W1-1 | **Data:** public Community Notes dump, snapshot 2026-10-28 (cutoff 2026-10-26 12:49 UTC), converted to Parquet with DuckDB; raw data never goes in git. | Downloader `heruberuto/community-notes` @ e44e4b4; scoring code `twitter/communitynotes` @ 93647eb. Ratings are a folder of parts, converted one at a time. |
| W1-2 | **Conventions:** read columns by name; all `...Millis` are UTC; values ≤ 0 are missing; no daily cron (one snapshot is cumulative since 2021); no language splits (no language column), no Zenodo. | Post creation time = `(tweetId >> 22) + 1288834974657`, checked by hand against X; drop the 276 notes and 113 request rows with invalid IDs. |
| W1-3 | **RQ2 population:** notes in both `notes` and status history, classified misleading. Main window: created 2024-12-13 to 2026-09-06. Extended series: 2023-02-01 to 2026-10-11, clearly labeled. | NOT_MISLEADING notes almost never become Helpful (2 of 603,428). Window starts after stabilization began for Expansion notes (2024-12-12) and ends before the 2026-09-21 Not Helpful rule. |
| W1-4 | **Final status** = `lockedStatus`, else `currentStatus`. Unlocked notes (5.75%) are kept using `currentStatus`, with sensitivity runs excluding them and excluding the Jul to Sep 2024 cohorts. | X locks status two weeks after creation (median 14.0 days). Unlocked notes follow the model that decided them, not deletion. |
| W1-5 | **Fates**, in order of precedence: Published; Published-then-removed; Rated not helpful; Near miss; Unresolved (NMR, 5+ ratings); Under-rated (NMR, under 5 ratings). | Near miss = held by the stability rule, final NMR, created from 2024-08-01. Never-scored (254,804) and deleted-like (463,203) notes are counted separately. |
| W1-6 | **Ratings:** count all ratings up to lock time; always show the split <5, 5 to 9, 10+. Sensitivity: Under-rated means <10 ratings for notes created from 2025-03-27. | Status needs 5 ratings; Helpful effectively needs 10 since 2025-03-27 (5 raters on each side). No duplicate ratings found; rating time confirmed. |
| W1-7 | **Media and collaborative notes** stay in the main analysis; report fates by each flag; for RQ1, rerun without media notes. | A media note appears on every post with that image. |
| W1-8 | **AI authors** = `enrollmentState = apiEarnedIn` (current state). Stratify RQ2 by author type from Sep 2025. Every author-type comparison is also shown on S2 = all status-history notes in the window, deleted included, no classification filter. | AI authors wrote about 48% of notes in Sep and Oct 2026; about 20% of their notes are deleted since Apr 2026, vs. 3 to 6% for others. |
| W1-9 | **RQ1 is descriptive.** The request file is post-level eligibility times (no requester IDs or counts), kept only for about 75 days, so use posts first eligible 2026-08-13 to 2026-10-12. | XL time is about the first request; feeds nest XL, Large, then Small, and Small equals in-app eligibility (checked). No causal model, no Cox replication. |
| W1-10 | **RQ1 outcome:** share of posts with no note at eligibility that get a first note within 24 hours of in-app eligibility (6 and 72 hours secondary), with Kaplan-Meier curves; split AI-authored vs. other first notes. | Eligibility means the display criteria were met, not that the request was shown. Display rules are in `note-requests.md`. |

### Open items

- Optional: 223 posts have a Large time before their XL time, and 347 have a Small time but no in-app time; unexplained and small.

## Week 2: fate table and trends

### Decisions

| ID | Decision | Notes |
|---|---|---|
| W2-1 | **Fate table:** one row per status-history note, with flags for the main window, extended window, deleted-like, author type and class. Every analysis filters this one table (main population, S2, extended). | Built by `10_build_fate_table.py` into `data/derived/` (never committed). Verified: final-status totals match the earlier full-table check exactly. |
| W2-2 | **Validation accepted:** the fate table reproduces the published figures closely. Through 2025-06-25, 82.2% of notes never left NMR (Gong & Wu: 83.1%); through 2025-03-31, 11.4% were ever Helpful, and over all history 91.6% of notes are not currently Helpful (DDIA: over 90% never published). | DDIA's "published" most likely means currently Helpful, not ever Helpful. Our status-history count through 2025-06-25 is 2,111,978 vs. Gong & Wu's 2,108,340. |
| W2-3 | **Near miss is 0 before 2024-08-01 by construction** (the stability-hold field starts then), so any figure or claim that spans earlier months reports Unresolved and Near miss together; trend claims use the main window (from 2024-12-13). | Under-rated depends only on rating counts, not on scoring rules, so its trend can be read across the whole series. |
| W2-4 | **RQ1 first notes come from the notes table only.** Deleted notes have no post ID there, so posts whose only note was deleted count as having no note. | About 20% of AI notes are deleted, so speeds and the AI share of first notes are approximate; state this as a limitation. |
| W2-5 | **The Aug 2024 step is explained and is a data break, not behavior.** From notes created on 2024-07-25, notes with no rating at all drop from about 7 to 8% to about 0.3%, which accounts for nearly all of the 5 to 6 point fall in Under-rated. The extended-series figures mark 2024-07-25 as a break; the main window (from 2024-12-13) is unaffected. | Not a lock artifact: counting ratings in a fixed first 14 days gives the same shares within 0.4 points. The date matches the change-log entry on faster scoring of new notes; the mechanism is our guess (faster scoring puts new notes in rating queues). |

### Open items

- None.

## Week 3: figures, sensitivity and results

### Decisions

| ID | Decision | Notes |
|---|---|---|
| W3-1 | **RQ1 is reported as cumulative curves:** the share of at-risk posts with a first note by hours since eligibility (5 minutes to 72 hours, log time axis), by highest feed reached (RQ1a) and for the in-app group split by AI vs. other first note (RQ1b). A variant ignores media notes. | No censoring is needed: every post has at least 13 days of follow-up. Built by `15_rq1_curves.py`. |
| W3-2 | **The AI ratings gap is reported as appearing with AI scale, not as a constant AI penalty.** AI notes' median ratings were at or above human notes' until Feb 2026, fell below in Mar, and dropped to 8 to 11 from Apr 2026 as AI grew from 17.5% to 39% of notes. | This weakens the 'raters avoid AI-labeled notes' explanation. Feed expansion to lower-attention posts and limited rating capacity are untested hypotheses; post views are not in the data. |
| W3-3 | **Under-rated keeps fewer than 5 ratings as the baseline, and the strict line (fewer than 10 ratings from 2025-03-27) is always shown beside it** in figures and headline claims, worded to hold under both. | 5 is the documented minimum for any status and keeps the series comparable across the Mar 2025 rule change; 10 is the practical Helpful bar. Under the strict rule Under-rated overtakes Unresolved from about Apr 2026. |
| W3-4 | **The headline findings are those in the Findings section** (one answer and three or four supporting points per RQ). The figures and tables listed there go in the paper; all other results go in an appendix. | Detail for every number is in `data/derived/*.md`. |

### Open items

- None.

## Week 4: write-up

### Decisions

| ID | Decision | Notes |
|---|---|---|
| W4-1 | **Paper format:** ACM `sigconf` in LaTeX on Overleaf, aiming for 6 to 7 pages. Skeleton, references and figures are in `paper_for_overleaf.zip`. | Figures take about 2 pages, tables 0.5 and references about 1. Text is about 950 words a page, so we target about 2,700 words of text; trim figures if it runs over. |
| W4-2 | **Title and authors:** "More Notes, Fewer Ratings: Why Community Notes Fail as AI Writers Scale"; Luke Smith, Avni Gupta, Lawrence Li (University of Chicago). | Confirmed by the team. |
| W4-3 | **The paper has three appendices:** A marker key for Figure 1 and the July 2024 break, B ratings-gap checks, C sensitivity runs. All references are complete: Pilarski 2024 pages and volume come from the Chuai et al. (CHI '26) reference list. | 6 pages with the appendices (main text ends on page 5), compiled with substitute fonts, so recheck on Overleaf. |
| W4-4 | **Formatting fix:** the four figures are redrawn at their final printed size (6 to 7 pt text, vector PDF) by `18_paper_figures.py`; Figures 3 and 4 become full-width strips and Figure 4 is one image with two panels. Float rules are relaxed so pages fill. | With the real ACM fonts the old figures were scaled to unreadable text and one float page was left mostly empty. Layout tested at 6 pages with stand-in data. |
| W4-5 | **The paper is accepted by the team** after the Overleaf recheck; the final PDF is downloaded from Overleaf. | Formatting confirmed correct (whitespace, fonts, page count). |

### Open items

- None.

## Week 5: video and submission

### Decisions

| ID | Decision | Notes |
|---|---|---|
| W5-1 | **Video plan:** 5 minutes at most (the limit was raised from 3), a narrated slideshow of 11 slides built from the paper's figures and tables, with the three of us speaking in turn, in plain conversational language. | Deck and script cover every main finding, the background, the six outcomes, the thinning-ratings analysis and the limits: `community_notes_video.pptx` and `video_script.md` (about 4:13 at 150 words a minute, 4:27 at 145). |
| W5-2 | **Paper additions after the instructor feedback:** a limitations sentence (no Cox model, language splits or requester reliability), a paragraph comparing directions with Chuai, Pilarski and Pröllochs, and Gong and Wu, and Table 4, fate shares by the request level of a note's post (`19_fates_by_request_level.py`), also stated in the abstract and introduction. | The paper is 6 pages with appendices. The video is unchanged. A `\clearpage` before `\end{document}` stops the last tables from being dropped, and the appendix text and tables were tightened so no column has blank gaps. |
| W5-3 | **The pipeline is packaged as a README folder** (`pipeline/`: scripts, paper source, decisions, requirements, run order that regenerates every figure). | No raw data included; no license chosen yet. |
| W5-4 | **The paper is final:** 6 pages in Overleaf with the real fonts, all tables and figures placed, no blank gaps. | Confirmed by the team. The PDF is downloaded from Overleaf. |

### Open items

- Check how the course wants the video submitted (file or link).
- Team reviews the script and slides, records, trims to 3 minutes.
- Final submission: paper PDF from Overleaf, video, optional `pipeline/` repository (choose a license first).
- Optional: check X's terms of use for the public data.

## C. Changes from the proposal

- RQ1 is descriptive and uses a different clock; RQ3 is dropped; language splits and Zenodo are dropped.
- The expected result (under-rating causes most failures) holds only since about April 2026 and only under the strict 10-rating rule; before that, rated-but-unresolved notes dominate.
- Three papers already study requests, none of them AI writers, and they used per-request data that no longer exists in the public file.

## D. Key facts

- Data: 3.25M notes, 3.46M in status history, 240.3M ratings, 1.51M users, 517,786 requested posts. About 8.4% of notes are currently Helpful.
- Scoring rule changes to mark on plots: 2025-03-27, 04-08, 05-28, 06-30, 11-10; 2026-06-30, 07-28, 08-03, 09-21.
- Display criteria: MAX(4, views/25,000) requests, or 2 medium-score requestors, or 1 high-score requestor; shown 24 hours; requesting needs a verified phone number.
- Validation: 82.2% of notes never left NMR by 2025-06-25 (Gong & Wu: 83.1%); 11.4% ever Helpful by 2025-03-31 (DDIA: over 90% never published, meaning currently Helpful).
- Jul 2024 data break: from notes created 2024-07-25, unrated notes fall from about 8% to 0.3%, so Under-rated drops from 23.1% to 18.0%; the main window is unaffected.
- Published-then-removed fell from 4.6% (2024) to 2.5% (2025) and 2.1% (2026) after the Oct 2024 flip-flop fix.
- Deleted-like notes are 9.7% of the main window; 2.7% of them are Helpful vs. 9.4% of the rest; about 20% of AI notes are deleted since Apr 2026.
- Notes by the request level of their post (created 2026-08-13 to 09-06, 66,322 notes): Published 9.7% (none), 9.3% (XL only), 11.1% (Large), 15.8% (Small / in-app); Under-rated 36.7, 31.3, 27.4, 10.0%; Unresolved 47.9, 54.1, 55.7, 64.3%; median ratings 8, 10, 12, 35; AI share 32, 60, 61, 56%. At every level AI notes are Published and Under-rated more often than human notes (surviving notes).
- Robustness: excluding unlocked notes or the Jul to Sep 2024 cohorts changes fate shares by 1.0 point at most.
- Full output tables are in `data/derived/*.md` (fates, monthly, author type, RQ1, ratings gap, sensitivity).

## E. Log

- 2026-10-29: Data downloaded, converted, and checked; week-1 decisions confirmed by the team.
- 2026-10-29: Request file found to be post-level; RQ1 redesigned. The August 2026 "jump" was a retention window, not a rollout.
- 2026-10-29: Findings agreed: one answer and supporting points per research question (W3-4).