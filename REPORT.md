# የማያልፍ የለም (Nothing Lasts Forever): report

10 Academy B2W0, AI-Content Generation: The Heritage Short. Repository: this repo; film links are in the README.

## What I set out to make, and for whom

An 84-second film about my mother's saying «የማያልፍ የለም» ("nothing lasts forever") and the year after I graduated, when I took unpaid internships, applied to dozens of jobs, often could not afford a taxi and walked across Addis Ababa, until a job I never expected came. It is narrated in Amharic with English subtitles, scored with an original krar-and-strings piece, and exported in 16:9 and 9:16 with an AI end card.

The primary audience is my family, watching on their phones in our Telegram group: they knew the hard months happened, but not all of it. The intent, written in `DESIGN.md` before anything was generated, was that they should feel those months were seen, and hear my mother's saying as what carried me through. The secondary audience is anyone on YouTube who is stuck job-hunting, who should hear that it passes.

The film is made by a pipeline, not by hand. `storyboard.json`, validated against a JSON Schema, is the only input. Five stages (narration with Gemini TTS, keyframes with FLUX.2 klein, music with ACE-Step 1.5, motion, and FFmpeg assembly) cache every artifact under a hash of exactly the inputs that affect it, and log every model call to `runs.jsonl`. `uv run heritage film` rebuilds the film. A re-run with an unchanged storyboard makes no model calls, and editing one narration line makes exactly one.

## What I learned from my audience

**User test 1 (radio cut: narration over a drone on a black screen, 82 s).** My testers were my two brothers and my partner. All three said the story was about hard times passing, so the intent landed without pictures. Two remembered the worn-shoes line, «ጫማዬ ከተስፋዬ ቀድሞ አለቀ» ("my shoes wore out before my hope did"); the third remembered having no money for a taxi or for time with friends. Nobody found it confusing or long. What changed (`DESIGN.md`, commit `8b2ea3d`):

- s06 (shoes) went from 6 to 8 s so the image holds in silence after the line, and the score drops to near silence there.
- s05's picture now passes a café where friends laugh together, so it shows what T3 remembered.
- The narration was locked: the radio cut told me timing and words were right before I spent anything on images.

**User test 2 (near-final cut with score and pictures).** The same testers called it "actually nice for a self-made custom AI content generation pipeline", and then pointed at exactly what an image model gets wrong: the wrong number of fingers on my mother's and my hands in the first and last shots, and in s07 a backpack worn on my front and my back. The backpack took one prompt fix. The hands took three rounds and finally a redesign (below). What I learned is that once pictures are in, viewers stop judging the story and start checking bodies, and they look hardest at the shots that carry the most feeling.

**Final check (the cut after the redesign).** The same testers said it was good, with no story or sound notes. My brother noticed that I had changed the first and last shots to wide angles and guessed, correctly, that it was to get away from the finger problem: someone who has seen every version can see the seam. And all of them noticed that on the job board (s03) I had two hands on the paper. I regenerated s03 with one arm holding the CVs to my chest and the other at my side, and checked it up close. The lesson: every round still finds a hand somewhere, so hands need checking in every shot before each test, not only in the shots the last test pointed at.

## The hardest problem, and how I solved it

**Getting correct bodies in the two most important shots.** The opening and closing shots, my mother pouring coffee and the same moment a year later, carry the proverb. In close-up, the hands came out with wrong finger counts.

1. Stating the anatomy explicitly and choosing among three seeds per shot (E13): two of the six candidates put my mother's chin in frame, which her consent at that point did not cover, and the kept ones were still wrong when I looked again.
2. Editing the tested images with "keep everything, only fix the hands" (`keyframe.reference_image`): the images barely changed.
3. I stopped fighting the model and changed the shot. Both bookends became wide two-person shots in the same coffee corner, where hands are small. In s01 my mother pours for me while I sit hunched; in s10, in a suit, I pour for her and we smile. That needed new consent: she approved being represented by a generic, non-likeness painted woman (ETHICS.md, 26 Nov).

The wide shots raised their own problems, each solved and logged in E14:

- **Attribute bleed:** with two character references, the model swapped clothes between us. Numbering the references in the prompt and saying what each person does not wear or hold fixed it.
- **Pose carry-over:** using s01 as the reference for s10 also copied my mother's pouring pose. Stating her new pose explicitly fixed it.
- **A third leg:** three edits failed to remove it. A different pose, kneeling beside her to pour, did.
- **Identity drift:** the suit made me look like an older businessman. Here editing worked, once the prompt named the exact traits: short cropped hair, warm brown skin, mid-twenties, no stubble.

Across all of this, one pattern held: **editing never fixed an anatomical error, and choosing a pose where the error is unlikely always did.** Identity, unlike anatomy, could be fixed by editing.

A close second: **getting the GPU stages to run at all.** The plan put music (ACE-Step 1.5) and video (Wan 2.2) on a free Kaggle T4, because ACE-Step's ~15 GB install did not fit on my disks. Kaggle's notebook had no internet: `git clone` could not resolve github.com, even after restarting the session and checking my phone verification. So I made both job scripts run on either Kaggle or Google Colab, and moved to Colab. Music then needed two more fixes: Colab uploads land in the working folder, so the runner was copied onto itself, and Colab's inline matplotlib backend crashed ACE-Step's own environment. After that, three candidates came back in 8–11 s each on Colab's T4 and I chose one by ear (E9). For Wan 2.2 on Colab I fixed three import failures in turn (a NumPy pin breaking JAX, a missing `decord`, Wan importing every pipeline), and then the job was killed with exit −9 at 10.9 GB of system RAM on a 12 GB machine, before it ever used the GPU. That was a measured stop, not a guess (E7). Every shot uses a slow Ken Burns move instead, which the pipeline had as a fallback from the start.

## A suggested practice that beat my instinct

**The radio cut before any pictures.** My instinct was to start with images, because they are the exciting part. Testing narration over a drone first cost about a dozen TTS calls and no image budget, and it told me three things I could not have guessed: the story landed without pictures, the shoes line was the emotional peak, and the timing was right. Two storyboard changes came straight from it (s06 held longer, s05's café), and because narration was locked early, every later image round could be judged against fixed timing.

**Caching by input hash** also beat my instinct to "just re-run". Across all the fix rounds I generated 29 versions of s10. Locking in the one I wanted cost no model calls, because every candidate was already cached under its own key, and `runs.jsonl` shows 362 cache hits against 125 calls.

## A suggested practice that did not

**A reference sheet before keyframes, as prescribed.** I made a three-view turnaround sheet (front, side, back) for the main character, the standard way to fix identity. Identity did stay consistent, but FLUX.2 klein also copied the sheet's layout: five shots showed me three times side by side (E3). A single front portrait fixed that, but then pulled every pose towards standing and facing the camera (E12), and the fix was to ask for poses the reference cannot supply (side view, walking, leaning, kneeling). The practice was right in spirit; the prescribed form of it hurt. A reference carries composition and pose, not just identity.

## Curiosity beyond the floor

I did not finish a ceiling item from the brief's list. The time went into understanding why things failed, and that produced findings I can measure:

- **Amharic narration pace (E2):** 1.4 Amharic words per second with Gemini TTS, so the brief's 130–220-word guide for 60–90 s becomes about 85–125 Amharic words.
- **Free-tier limits that are not documented:** Gemini Flash TTS stopped answering after about 12 calls in a day and signalled it by hanging, not with a 429 (F6). A client-side daily cap plus automatic fallback to the Lite TTS model kept the pipeline moving, and the fallback clips upgrade automatically when quota returns.
- **Wan 2.2 on free hardware (E7):** infeasible on every free tier I could reach, for host-RAM reasons rather than GPU reasons, with the exit code and peak memory to show it.
- **Editing versus re-posing (E13, E14):** a small catalogue of what image editing can and cannot fix.
- **Pipeline features beyond the floor:** cache-keyed export and import bundles that run the GPU stages on Kaggle or Google Colab (the scripts detect which) and refuse stale results; a sentence-timed overlay that finds the sentence break in the narration audio with `silencedetect` and follows it if narration is regenerated; `reference_shot` and `reference_image` modes for match cuts and targeted edits; and an offline measurement of the music ducking (E10).

## What I would build next

1. **Run Wan 2.2 on a host with about 24 GB of RAM** (Kaggle with internet, or the weights attached as offline datasets), and finish E6 and E8.
2. **A pose-first keyframe step:** generate a rough pose sketch for each shot, check anatomy there, then paint the character onto it, since pose is where every anatomy failure started.
3. **The language stress test from the ceiling list:** the same three lines in Afaan Oromo, Tigrinya and Somali, scored by native speakers, because my Amharic results suggest the pace and quota findings will not transfer unchanged.
4. **A starter command,** `heritage new <name>`, that writes a template storyboard and guide so a relative, or their coding agent, can make their own film with this pipeline.
5. **A local UI for graders** (planned in `docs/UI_PLAN.md`): a Gradio app started with `heritage ui` that shows every shot as current, stale or missing, lets you edit a shot in a form, and regenerates it with one click while the log panel shows the single new model call. It runs the same CLI commands underneath, keeps API keys in memory only, and works in cache-only mode without them. I chose to submit with the CLI and build this afterwards, because a half-built UI pushed in a rush would put the reproducibility I had already verified at risk.
