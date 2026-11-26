# Experiments

Each entry: hypothesis → change → result, with the `runs.jsonl` evidence. One variable changes at a time, and the seed stays fixed unless the experiment is about seeds.

| # | Hypothesis | Status |
| --- | --- | --- |
| 1 | A warm, lower voice (Charon) suits reflective first-person narration better than Kore, Sulafat or Achird | done: Charon chosen |
| 2 | Amharic narration runs slower per word than English, so it needs fewer words per shot | done: 1.4 Amharic words/s |
| 3 | A turnaround sheet as reference keeps the author consistent (see E3) | done: identity yes, layout leaked; single portrait fixed it |
| 4 | Painterly gouache hides identity drift better than a manuscript-inspired style | not run: the image budget went to anatomy and consent fixes (E13, E14) |
| 5 | A fixed seed makes prompt comparisons fair; a varied seed changes composition more than the prompt does | done: confirmed (see E5) |
| 6 | Wan 2.2 at 480p is fast enough to draft and close enough in motion to 720p | not run: TI2V-5B only offers 720p, and no clip could be generated (E7) |
| 7 | Wan 2.2 TI2V-5B cannot run on an 8 GB laptop GPU but can on a free 16 GB T4 | done: neither; killed at 10.9 GB host RAM |
| 8 | Motion-only image-to-video prompts keep the subject more stable than full descriptions | not run: no clip could be generated (E7) |
| 9 | Among three ACE-Step candidates, the sparsest one sits best under the narration | done: seed 22 chosen |
| 10 | Default ducking (threshold 0.02, ratio 6) leaves the music too loud in Amharic pauses | done: refuted, 11.3 dB dip under speech, full recovery in pauses (see E10) |
| 11 | Editing an earlier keyframe gives a true match cut (see E11) | done; later dropped when s03 became the job board |
| 12 | Words can override the reference pose (see E12) | done: only a clearly different pose works |
| 13 | Generating several seeds and choosing beats re-prompting for hands (see E13) | done: did not fix hands; led to the redesign in F11 |
| 14 | Two characters in one shot keep their own attributes if references are numbered (see E14) | done: kept s01 seed 511, s10 seed 531 |

---

## E1. Narrator voice

- **Hypothesis:** a warm, lower voice suits a first-person story about a hard year better than brighter voices.
- **Change:** shot s01 («…የማያልፍ የለም») synthesised with the same style instruction ("warm, unhurried and reflective…") in four Gemini TTS voices; nothing else changed. `heritage narration -s s01 --audition Charon,Kore,Sulafat,Achird`.
- **Result:** lengths were Charon 6.08 s, Achird 6.20 s, Kore 6.23 s, Sulafat 6.47 s, so pace barely differed. I chose **Charon** by ear as closest to how I would tell it. Evidence: four `gemini-3.8-flash-tts` lines at 11:08 UTC in `runs.jsonl` (4.9–6.2 s latency each); files in `outputs/auditions/`.
- **Reuse:** the chosen audition has the same cache key as the s01 narration, so it was copied into the narration cache instead of being regenerated (one TTS call saved).

## E2. Narration pace in Amharic

- **Hypothesis:** Amharic narration runs slower per word than the brief's English guide of 2–2.5 words/s, so the word budget for 60–90 s is smaller than 130–220 words.
- **Change:** none; measured the 10 narration files produced with Charon and the same style instruction.
- **Result:** 92 Amharic words in 65.5 s of speech, **1.4 words/s** (range 1.03 for the short s06 line to 1.83 for s04). The English subtitles for the same lines use 129 words, so each Amharic word carries about 1.4 English words of meaning: Amharic packs more into each word, which is why the rate per word is lower. With 0.3 s lead and 0.6 s padding per shot, the planned film is 82.0 s plus a 3 s end card, inside 60–90 s.
- **Consequence:** the brief's 130–220 word guide does not transfer to Amharic. Roughly 85–125 Amharic words fits 60–90 s with this voice.

## E3. What kind of character reference keeps the author consistent

- **Hypothesis:** a three-view turnaround sheet (front, side, back) gives FLUX.2 klein the most information about the author, so passing it as a reference image keeps the face, shirt and backpack consistent across shots.
- **Change (run 1):** one turnaround sheet per character, passed as `input_image_0` to every keyframe that includes the character; seeds fixed per shot.
- **Result (run 1):** identity was consistent (same face, shirt, belt and backpack in every shot), but the model also copied the sheet's **layout**: s02, s03, s04, s05 and s07 showed the author three times side by side. The mother's sheet showed her chin and mouth, which her consent does not cover.
- **Change (run 2):** the author's reference became a single full-body front portrait; the mother's became hands framed from the chest down; every shot prompt gained "show each person exactly once; the reference sets appearance only, not layout"; `multiple views, character turnaround` added to the negative.
- **Result (run 2):** one author per shot and no face for the mother in all 10 keyframes, with identity still consistent. New side effect: the front-standing reference pulled poses towards standing and facing the camera (s05, s07, s09). Explicit pose words ("side view, mid-stride, not looking at the camera", "from behind") fixed s05 and s07.
- **Evidence:** `runs.jsonl` stage `characters`/`keyframes`, 25 Nov; `build/contact_sheet.jpg` vs `build/contact_sheet_v2.jpg` (local review only).
- **Takeaway:** a reference image carries composition as well as identity. Use the simplest reference that shows the identity, and state pose and layout in words.

## E11. A match cut by editing an earlier keyframe

- **Hypothesis:** passing the s03 keyframe (job-search desk) as the first reference to FLUX.2 klein and asking for a changed room makes s09 (office desk) a true mirror of s03, which prompting alone could not do.
- **Change:** added `keyframe.reference_shot` to the schema; s09 uses `"reference_shot": "s03"`. Three prompt iterations, seed 113 then 114.
- **Result:**
  - "keep pose, change the room": pose and framing identical, expression changed, but the room did not change.
  - "now in a different place: a bright modern glass-walled office…": room changed, but the image turned photorealistic, losing the gouache style.
  - "a gouache watercolour illustration in exactly the same painted style as the first reference… now in a bright modern office…": same pose, same style, new white desk, plant and skyline, relieved smile. Kept.
- **Takeaway:** in image editing, the model trades off staying close to the reference against following the new description. Naming the style first, explicitly, kept it from drifting when the scene description was strong.

## E12. Fighting the reference pose (s03, job board)

- **Context:** after my own review I replaced s03 (job-search desk) with a crowd at a job vacancy board, made the s06 shoes torn rather than merely worn, gave s09 a real office desk instead of the s03 mirror from E11, and timed the s08 "እንኳን ደስ አለዎት!" overlay to appear on «ያልጠበኩት ስራ».
- **Hypothesis:** describing the expression and framing in words ("worried face", "waist up", "holding a folder of CVs") is enough, even with the front-standing portrait as reference.
- **Result:** four s03 attempts.
  1. Job seekers came out as schoolchildren. Fixed by "adult job seekers in their twenties and thirties".
  2. The author was lost in the crowd.
  3. "Stands in the foreground… worried face" (seeds 103, 123): the author came back as the reference portrait exactly, standing and facing the camera with a neutral face and no folder, ignoring "waist up" and the expression.
  4. A pose the reference cannot supply ("side view, leans one shoulder against the board, head bowed", seed 133) gave the worried face, the CV stack and the crowd. Kept; it has some garbled lettering on the boards.
- **Takeaway:** with FLUX.2 klein the reference image wins on pose whenever the prompt's pose is close to it ("stands"). Asking for a clearly different pose is what frees the expression and props. This matches E3 (s05, s07).
- **s06:** "worn" gave scuffed shoes; "sole torn loose and flapping, a large hole worn through the side" (seed 116) gave visibly broken shoes.
- **s08 overlay:** `overlay_after_sentence: 1` finds the longest internal pause in the narration file with FFmpeg `silencedetect`, not the first one. s08 has a 0.5 s breath after «ጠዋት» and a 1.4 s sentence break, and taking the first pause would have shown the text a sentence early. The overlay now starts 4.83 s into the shot, when «ያልጠበኩት ስራ» begins, and follows the narration if it is regenerated.

## E9. Choosing the score

- **Hypothesis:** of three ACE-Step candidates with the same caption, BPM and key, the one with the steadiest, darkest texture sits best under Amharic narration, because a busy or bright score competes with the voice.
- **Change:** one caption ("gentle Ethiopian krar melody over a soft warm string pad, tizita mood…", 72 BPM, C minor, 90 s, instrumental), seeds 11, 22 and 33, the LM planner on (`thinking: true`, PyTorch backend). Each candidate was mixed under the full narration with the film's ducking and loudness settings (`heritage music-audition`) and judged by ear in that mix, not on its own.
- **Measurements** (raw score, before mixing):

  | Seed | Generation time (T4) | Loudness | Loudness range | Spectral centroid |
  | --- | --- | --- | --- | --- |
  | 11 | 11.1 s | −13.8 LUFS | 8.2 LU | 1,553 Hz |
  | 22 | 8.2 s | −14.1 LUFS | **7.4 LU** | 1,206 Hz |
  | 33 | 8.2 s | −14.2 LUFS | 9.4 LU | **1,150 Hz** |

- **Result:** I chose **seed 22**, the steadiest candidate (lowest loudness range) and the second darkest. Seed 11, the brightest, was the one I was most likely to reject, which fits the hypothesis; seed 33 was darker but moved more. `music.chosen_seed` is now 22, and the end card credits ACE-Step 1.5 automatically.
- **Cost:** about 8–11 s of T4 time per 90 s track once installed; the one-off setup (clone, `uv sync`, about 10 GB of model downloads) dominated the session. Evidence: three `music` lines in `runs.jsonl`. They were imported before the result file recorded the platform, so they say `source: kaggle` although the run was on Colab; later imports record the platform.

## Loudness check after adding the score

The first render with the real score measured −14.7 LUFS but a true peak of −0.8 dBFS, above the −1 dB ceiling: single-pass `loudnorm` does not hold the true peak exactly, and AAC encoding adds overshoot. A limiter after normalisation (`alimiter=limit=0.84`) brought both exports to −14.8 LUFS and −1.4 dBFS true peak.

## E7. Can Wan 2.2 TI2V-5B run on free hardware?

- **Hypothesis:** the 5B image-to-video model cannot run on my 8 GB laptop GPU, but can run on a free 16 GB T4 with the README's low-memory flags (`--offload_model True --convert_model_dtype --t5_cpu`).
- **Local (RTX 4060 Laptop, 8 GB):** not attempted after reading the model card, which asks for at least 24 GB of VRAM even with offloading (FAILURES F2).
- **Kaggle (T4 ×2):** the notebook had no internet, so Wan could not be installed or downloaded (FAILURES F9).
- **Colab (T4, 16 GB VRAM, 12 GB system RAM, no swap):** shots s05 and s06, 1280×704, 81 frames (3.4 s), seeds 5 and 6.
  - Setup worked: clone, requirements without flash-attn, about 34 GB of weights (11.4 GB T5 text encoder, about 20 GB DiT shards, 2.8 GB VAE) downloaded in about 17 minutes.
  - Three import failures were fixed on the way (FAILURES F10).
  - Then both jobs died silently after 39 s and 62 s. A diagnostic run of s06 returned **exit −9 (SIGKILL)** with **peak RAM 10.9 GB** of 12 GB total and no swap. Colab meanwhile warned that the GPU runtime was not using its GPU.
- **Result:** the hypothesis is wrong for this tier. GPU memory never mattered: the process was killed by the operating system while loading weights into system RAM, before anything reached the GPU. `--t5_cpu` keeps the T5 encoder in host RAM, and the 11.4 GB encoder alone nearly fills a 12 GB machine.
- **What would work:** a host with at least about 24 GB of RAM, such as Kaggle's 30 GB machines with internet, Colab's paid high-RAM runtime, or the weights attached to Kaggle as offline datasets. None was available in the time left.
- **Decision:** s05 and s06 keep `backend: wan` in the storyboard so the intent and cache keys stay, and assembly falls back to a slow Ken Burns move over their keyframes, which the testers already saw. Every shot in the film is therefore a still with camera motion.
- **Evidence:** the diagnostic output (`exit -9`, `peak RAM of the Wan process: 10.9 GB`, `free -h` total 12 Gi, swap 0) was copied from the Colab session on 25 Nov; the job script now records exit codes in `results.json` for future runs.

## E13. Fixing hands and a duplicated backpack from user test 2

- **Context:** user test 2 testers saw the wrong number of fingers on my mother's and my hands in s01 and s10, and in s07 a backpack worn on both my front and my back.
- **Hypothesis:** stating hand anatomy explicitly and then choosing among three seeds fixes hands more reliably than re-prompting one seed until it looks right.
- **Change:** added "anatomically correct hands: every hand has exactly five fingers…" to the s01 and s10 prompts, and "one single black backpack on his back only, nothing on his chest" to s07. I kept these out of the shared negative prompt on purpose: the negative is part of every keyframe's cache key, so changing it would have regenerated all ten approved keyframes. Generated s01 with seeds 101, 201 and 301, s10 with 101, 210 and 310, and s07 with 107.
- **Result:**
  - s01 seed 301 and s10 seed 210 put my mother's lips and chin at the top of the frame, breaking her consent boundary, so they were rejected regardless of the hands.
  - s10 seed 101 gave my mother's ringed hand to my blue sleeve, a new anatomy error.
  - Kept: s01 seed 101 (hands read correctly at full size), s10 seed 310 (her two hands in her own sleeves, my hand entering from the right with the cup) and s07 seed 107 (one backpack, on the back).
- **Takeaway:** one seed in three broke consent and one introduced a different anatomy error, so picking from several candidates, with a human checking each against the consent boundary, mattered more than the prompt change. Locking the chosen seeds afterwards made no model calls: every candidate was already cached under its own key (ten cache hits in `runs.jsonl`).

## E14. Two characters in one wide shot: attribute bleed and pose carry-over

- **Context:** F11 replaced the hand close-ups with wide two-person bookends. s01 passes both character portraits as references (`input_image_0` author, `input_image_1` mother); s10 passes the chosen s01 image first (`reference_shot: s01`), then both portraits.
- **s01, round 1** (seeds 501–503, people described by role only): every candidate mixed the two characters' attributes. The mother wore my blue shirt in A and C and my backpack in B, and I wore her netela in C. **Round 2** (511–513): each person was tied to their reference by number ("the older woman from the second reference image… no backpack"; "the young man from the first reference image… his backpack lies on the floor"). Clothes stayed with the right person in two of three. Kept seed 511.
- **s10, round 1** (521–523): the room, table, window and camera angle carried over from s01 exactly, as intended, but so did the mother's pouring pose: she still held a jebena in all three, two had two jebenas, and one kept the backpack. **Round 2** (531–533): her hands were stated explicitly ("both hands resting in her lap around one cup… holds nothing else"), there is "exactly one jebena, held by him", and "two jebenas, woman pouring, backpack" went into a per-shot negative (new `keyframe.negative`, so the shared negative and the other eight cache keys stayed untouched). Kept seed 531, where she sits where I sat in s01 and I stand where she sat: a full role reversal.
- **Takeaway:** with several reference images, the model treats attributes and poses as a shared pool. Numbering the references in the prompt and saying what each person does *not* have or hold is what kept them apart. Using an earlier shot as a reference carries pose as well as setting, so pose changes must be stated, not implied.
- **Follow-up (26 Nov), a third leg in s10:** I spotted a third trouser leg on the son in seed 531, stretching back towards the stool. Three edit-only attempts on that exact image (`reference_image`, "remove the extra leg, keep everything else", seeds 541–543) all failed: one changed the trousers to beige and kept the leg, one kept it, one merged it into the stool. Changing the pose was what worked. "He sits on the other stool" (551–553) put the backpack back beside the mother in all three; **"he kneels on one knee on the mat beside her"** (561–563) gave clean anatomy in two of three, with no backpack, and kneeling to serve coffee is also a respectful gesture in an Ethiopian coffee ceremony. Kept seed 561: she holds her cup and smiles, and he kneels, pours and smiles back.
- **Takeaway:** across E13 and this follow-up, image editing never removed an anatomical error (fingers, an extra leg). Choosing a pose where the error is unlikely did, twice.
- **Follow-up (26 Nov), identity drift in s10:** with the navy suit, the son in seed 561 looked older than in every other shot: slicked-back hair, lighter skin, a more mature face. The edit mode now passes the shot's character portraits after the image being edited, so the edit can see the target face. A generic "make him match the second reference" edit (seeds 571–573) barely moved, and one added stubble. Naming the specific differences, "short cropped hair, not slicked back; warm brown skin as dark as in the second reference; slim, youthful mid-twenties face, no stubble", with those traits in the per-shot negative (581–583), brought two of three back on model. Kept seed 582, which keeps his gaze on his mother; 583 matched the portrait slightly better but faced the camera.
- **Takeaway:** clothing pulls identity (a suit made him a generic older businessman), and an edit only corrects identity when the prompt lists the concrete traits that drifted. Unlike anatomy, identity *could* be fixed by editing.


## E5. Fixed seed vs varied seed

- **Hypothesis:** with FLUX.2 klein, changing the seed moves composition more than changing the prompt does, so prompt comparisons are only fair at a fixed seed.
- **Evidence (from the candidate rounds, no extra calls):**
  - Fixed seed, changed prompt: s03 at seed 103 kept the same desk, window and camera position across prompt edits; only the expression and props changed.
  - Fixed prompt, varied seed: the s01 wide-shot prompt at seeds 501, 502 and 503 put the mother on the left in two images and the right in one, changed who wore which clothes, and changed whether she poured or held a cup. The hand-fix prompt at 101, 201 and 301 changed whether the mother's chin entered the frame (E13).
- **Result:** confirmed. Every prompt comparison in E3 and E11–E14 changed one thing at a fixed seed, and seeds were varied only when I wanted candidates to choose from.

## E10. Does the default ducking leave the music too loud in the pauses?

- **Hypothesis:** with the starting setting from the brief (sidechain threshold 0.02, ratio 6:1, attack 300 ms, release 1500 ms, music at −6 dB), the slow release keeps the score too low in Amharic pauses, or it does not duck enough under speech.
- **Change:** rendered the ducked score alone (no voice) for three settings and measured its RMS level separately in the narration windows and in the pauses, using each shot's narration timing from the timeline (script run locally with numpy, 26 Nov).

  | Setting | Music under speech | Music in pauses | Dip |
  | --- | --- | --- | --- |
  | No ducking | −20.3 dBFS | −22.9 dBFS | −2.6 dB |
  | Default (0.02, 6:1, 300/1500 ms) | −31.6 dBFS | −23.8 dBFS | 7.7 dB |
  | Stronger (0.01, 12:1, 150/1000 ms) | −34.9 dBFS | −23.9 dBFS | 11.1 dB |

- **Result:** refuted. The default setting lowers the score by 11.3 dB under speech relative to no ducking, and in the pauses it returns to within 1 dB of the unducked level, so the 1.5 s release does not hold it down. The stronger setting ducks a further 3.3 dB under speech without changing the pauses. No tester mentioned the music competing with the voice in user test 2, so I kept the default.
- **Follow-up (26 Nov), the job board (s03):** in the final check all testers saw two hands on the CV stack in s03. Following this entry's lesson, I fixed it by stating the pose ("his left arm holds the CVs tight against his chest and his right arm hangs loosely at his side; neither hand touches the board; exactly two arms and two hands") with "extra hands, hand on the notice" in a per-shot negative, at seeds 133–135. One candidate grew a third hand below the stack, one held the stack with both hands again, and **seed 134** had one hand on the stack and one at his side. Kept.
