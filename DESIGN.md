# Design

Written before generating anything (25 Nov 2026).

## Audience

1. **Primary:** my family, watching on their phones in our Telegram group. They know the hard months happened but not all of it.
2. **Secondary:** anyone on YouTube who is stuck job-hunting.

## Intent

When it ends, my family should feel those months were seen, and hear my mother's «የማያልፍ የለም» as what carried me through. A stranger should hear that it passes.

## Why this story

The saying is my mother's, repeated whenever things went wrong. I only understood it after almost a year of unpaid internships and walking across Addis because I couldn't afford a taxi, when a job finally came. One person, a few places and one saying keep the film small enough to make consistent.

## Shot reasons

Each shot's reason is stored in `storyboard.json` (`shots[].reason`) so it travels with the shot.

## User test 1: radio cut

_Narration over placeholder music on a black screen, sent on Telegram._

Questions: What is the story about? Which moment stayed with you? What was confusing or too long?

Sent 25 Nov 2026: `build/radio_cut.mp4` (82 s, commit `ec56429`).

The three testers are my two brothers and my partner, all from the primary audience (family on Telegram). The same three people did user test 2 and the final check. Rows are kept pseudonymous (T1–T3), so the table does not say which tester is which.

| Tester | Relationship | About | Stayed with them | Confusing / too long |
| --- | --- | --- | --- | --- |
| T1 | Family (brother or partner) | That hard times pass | The worn shoes line, «ጫማዬ ከተስፋዬ ቀድሞ አለቀ» (s06) | Nothing; straightforward and well timed |
| T2 | Family (brother or partner) | That hard times pass | The worn shoes line (s06) | Nothing; straightforward and well timed |
| T3 | Family (brother or partner) | That hard times pass | Having no money for a taxi, walking across Addis and not being able to go out with friends (s05) | Nothing; straightforward and well timed |

### What we learned

- **The intent lands.** All three named the proverb's meaning as the point of the story without being asked about it, so the proverb bookends (s01, s10) stay as they are.
- **The emotional peak is the walking sequence**, not the job offer. Two of three picked s06 and the third picked s05, so the film should slow down there rather than hurry to the turn.
- **Pacing and narration are fine.** Nobody found anything confusing or long, so the narration lines and their lengths are locked for the picture stage.

### Changes to the storyboard

| Insight | Change in `storyboard.json` |
| --- | --- |
| s06 (shoes) is the moment people remember | `s06.duration_hint` 6 → 8 s, so the image holds in silence after the line instead of cutting away |
| s06 deserves the music's attention | New music cue at s06: drop to sparse krar, near silence |
| T3 remembered missing time with friends (s05), which the picture did not show | `s05.keyframe.prompt` now passes a café where young friends laugh together at a table, so the picture carries the line |
| Clips are scarce (Wan needs more VRAM than we have) | s05 and s06 are first in the Wan queue; other Wan shots fall back to Ken Burns first |

## User test 2: near-final cut

Questions: the same three, plus "Would you forward it?"

Sent 25 Nov 2026: `build/heritage_short_9x16.mp4` (84 s, real narration, ACE-Step seed 22 score, all ten keyframes with Ken Burns motion, subtitles, overlay and end card; commit `e7d44be`). The same testers as user test 1. Their replies came back as one group conversation, so they are recorded together rather than per tester.

| What they said | Shot | Change |
| --- | --- | --- |
| "This is actually nice for a self-made custom AI content generation pipeline"; they congratulated me | whole film | None needed: the story and pacing that worked in the radio cut still work with pictures and score |
| My mother and I have the wrong number of fingers in the first and last scenes | s01, s10 | Three rounds of hand fixes failed (E13, FAILURES F11), so both bookends became wide two-person shots in the same coffee corner: in s01 she pours for me while I am down; in s10 I, in a suit, pour for her and we both smile (E14). Her new depiction was approved by her on 26 Nov (ETHICS.md) |
| In the walking-home shot the backpack is both on my front and my back, as if I wore two | s07 | Prompt now says one single backpack, worn on the back only; regenerated and checked |

### What we learned

- **The film lands as a whole.** Nobody raised the story, pacing, music or narration, the things the radio cut tested.
- **With pictures in, viewers check anatomy and continuity.** Both notes are known weak spots of image models: hands, and an object duplicated from the reference image. People notice them because the shots that carry them (the coffee bookends, the walk home) are the ones they watch most closely.

## Final check: the cut after user test 2

Sent 26 Nov 2026 on Telegram to the same testers: the cut with the redesigned wide bookends (commit `3da1316`).

| What they said | Shot | Change |
| --- | --- | --- |
| It was good; no story, pacing or sound notes | whole film | None |
| My brother noticed that I had changed the first and last shots to wide angles, and guessed it was to avoid the finger problem | s01, s10 | None: the redesign was deliberate (FAILURES F11). It shows that an attentive viewer can see a workaround, even when it reads well |
| All of them noticed that on the job board I have two hands on the paper | s03 | Regenerated with one arm holding the CV stack against my chest and the other hanging at my side, neither touching the board (seed 134). Checked up close: two hands, one on the paper |

### What we learned

- **People who watched every version see the seams.** My brother read the change of framing as a workaround, which it was. Viewers who see only the final film get the redesign as a stylistic choice.
- **Every round still finds a hand.** After the bookends were fixed, the next most visible shot with hands, the job board, became the one everyone pointed at. Hands should be checked in every shot before each user test, not only in the shots a test points at.
