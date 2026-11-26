# AI-Content Generation: The Heritage Short

> Build a multi-model pipeline that turns a family story into a 60–90 second film.

Source: tenx challenge document #133 (`ai-content-generation-the-heritage-short-mwt2nk3r`), Module 67. Transcribed from the current version of each section.

**Deadline: both submissions are due by Thursday, 26 November, at 23:59 East Africa Time.**

## Contents

1. [The scenario](#the-scenario)
2. [Why this challenge](#why-this-challenge)
3. [A win-win, whatever the outcome](#a-win-win-whatever-the-outcome)
4. [What you will build](#what-you-will-build)
5. [The stack, at zero cost](#the-stack-at-zero-cost)
6. [The path](#the-path)
7. [Raising the ceiling](#raising-the-ceiling)
8. [Consent, labelling and licences](#consent-labelling-and-licences)
9. [What you submit, and the interview](#what-you-submit-and-the-interview)
10. [How your work is assessed](#how-your-work-is-assessed)
11. [Appendix A: Glossary](#appendix-a-glossary)
12. [Appendix B: Tips and tricks](#appendix-b-tips-and-tricks)
13. [Appendix C: How professionals do it, step by step](#appendix-c-how-professionals-do-it-step-by-step)

---

## The scenario

Over the next three days you will make a 60–90 second short film about a person, a place or a story that matters to you and your family, narrated in your own language, with an original score. You will not make it by hand. You will build a small studio in code: a pipeline that turns a written storyboard into keyframes, moving shots, music, narration and a finished edit, with a coding agent writing most of the code under your direction.

**Deadline: both submissions are due by Thursday, 26 November, at 23:59 East Africa Time.**

Think of it this way. A family member tells you a story you have heard many times: how your grandmother walked to the market in Dessie, how your father learned to repair radios, the proverb your mother repeats when things go wrong. Today one developer with the right tools can turn that story into a film your family will watch twice and forward to everyone they know. Two years ago that took a crew. A year ago it took paid access to a handful of frontier models. Now it takes a developer who can orchestrate many models, measure what they do, and keep going when they fail.

The film is what your family and followers will see. The pipeline is what we will look at. A stranger should be able to clone your repository, run one command, and regenerate your film from its storyboard.

---

## Why this challenge

We think the most important shift in our field is that the value of work has moved from delivery to the precise theory you hold in your head. Generating one image or one clip is now trivial. What remains hard, and valuable, is everything around the call: deciding what the work is for, breaking it into stages with clear contracts, keeping a character consistent across twelve shots, knowing what each model costs and how long it takes, and recovering when a quota runs out at the worst moment. That is the work of a forward-deployed engineer, and this week is a first taste of it.

The tools changed a great deal over the past year, which is itself part of the lesson. A year ago a challenge like this could rely on one provider's video and music models through a free key. Since then:

- Sora's app and API were shut down, and Google retired the Veo 3.1 previews from the Gemini API in favour of the new Gemini Omni Flash video family.
- The frontier image, video and music models (Nano Banana, Omni Flash, Lyria 3.5) moved behind paid billing, which most of you cannot attach from here.
- Open-weight models closed much of the gap. Wan 2.2 makes video on a free GPU, and ACE-Step 1.5 makes full songs with lyrics in under 4 GB of memory.
- Speech went the other way: Gemini 3.8 Flash TTS is free on the API and speaks more than 130 languages, Amharic included.
- Free coding agents changed hands. Gemini CLI stopped serving free personal accounts; Antigravity CLI and OpenCode now fill that role.

The skill that survives these changes is orchestration with judgement. Any single model will be replaced within months. A developer who can compose a pipeline from free hosted APIs, open weights on borrowed GPUs and programmatic editing, and who measures and documents every choice, will adapt to whatever comes next. Expect some of what we write here to be out of date by the time you read it. When a tool has moved, find what replaced it and tell us in your failure journal.

---

## A win-win, whatever the outcome

We have more strong applicants than places, and some of you will not join the programme this round because of capacity, not ability. We designed this challenge so that the three days are worth it either way.

If you join, you start with a working pipeline and the habits of logging, measuring and iterating that every later week builds on. If you do not, you leave with a film your family will treasure, a public repository that shows a working multi-model pipeline, measured evidence of how today's open and frontier models behave, and a story to tell in any interview about what you built and what broke. None of that depends on our decision.

What we are looking for is not the most beautiful film. We are looking for curiosity (do you go further than we suggested?), grit (do you keep going when the GPU queue, the quota or the model fails you?), and open-mindedness (do you try the practices we suggest, and test them honestly, rather than falling back on what you already know?).

---

## What you will build

You will build two things: a film and the pipeline that makes it. The film is a 60–90 second short, exported in vertical (9:16) and horizontal (16:9), with narration in a language of your choice, English subtitles, an original score ducked under the voice, and a visible end card that says it was made with AI. The pipeline is a repository in which one file, `storyboard.json`, is the contract between every stage, and each stage is a script that reads it and writes its output.

The pipeline has five stages around that one contract: keyframes, moving shots, music, narration and assembly. Each stage reads the storyboard and writes its output, so you can change one shot and regenerate only that shot. If any of the film or music words are new to you, Appendix A explains them, Appendix B collects practical tips, and Appendix C shows how professionals work.

The work tests three competencies. Two assignments grade them: the first reads your repository and your report, and the second is our manual review of your film, walkthrough video and public post.

- **Software development.** A pipeline with clear stage boundaries, a validated schema, retries and caching so a re-run only regenerates what changed, secrets kept out of the repository, and a log line for every model call (model, parameters, seed, latency, cost) in `runs.jsonl`.
- **Design thinking.** Decide who the film is for and what they should feel or understand at the end before you generate anything. A cheap prototype (a narration-only cut) shown to at least three people from your intended audience is the quickest way to learn what works, and what they say can change the storyboard. You then test the near-final cut with your audience again. It helps if every shot has a reason you can state. Both tests and what they changed go in `DESIGN.md`. If you would like a second pair of eyes or ears, colleagues on Slack are a good audience for an early cut.
- **Communication.** A README and a written report that a stranger can follow, a short walkthrough video in which you explain the pipeline and regenerate one shot live, a public post that tells the story behind the film, and an interview in which you talk through your choices.

The repository should end up close to this shape. Feel free to improve on it.

```
README.md            one-command run of the whole pipeline, what it does, what it costs
storyboard.json      the contract: shots, durations, prompts, references, narration, music cues
schema/              JSON Schema for the storyboard, validated before every run
pipeline/            one script per stage: script, keyframes, shots, music, narration, assemble
runs.jsonl           one line per model call
outputs/             generated images, audio and video, kept so the run can be inspected
DESIGN.md            audience, intent, the user tests and what changed because of them
ARCHITECTURE.md      stages, contracts, caching, failure handling
EXPERIMENTS.md       hypothesis → change → result entries (about ten is a good target)
FAILURES.md          what broke, what you tried, what fixed it
COSTS.md             measured latency and GPU minutes per stage, list-price equivalent
ETHICS.md            consent record, licences of every model and output, labelling plan
```

The repository is read as code, text, logs and documents. We do not open the audio, video or image files in it when we grade the codebase, so the evidence for every claim is best kept in writing: in the logs, in `DESIGN.md`, `EXPERIMENTS.md`, `FAILURES.md` and your other files. The film itself is judged in the second assignment, through the links you submit there.

Your report is a separate document, submitted alongside the repository link. The section "What you submit, and the interview" says what it contains.

---

## The stack, at zero cost

Everything below can be used from Ethiopia with no payment card. Free tiers change often, so it is worth checking each limit when you start and noting what you actually found in `COSTS.md`.

| Stage | Model | Where it runs | Free access |
| --- | --- | --- | --- |
| Coding agent | Gemini 3.8 Flash and the free Claude models | Antigravity CLI (`agy`), or OpenCode with its free models | Weekly quota; read each free model's data terms |
| Script, storyboard, translation | Gemini 3.8 Flash, Flash-Lite for bulk calls | Gemini API, key from Google AI Studio | Free tier, Ethiopia supported |
| Narration | Gemini 3.8 Flash TTS | Gemini API | Free tier, 130+ languages incl. Amharic |
| Keyframes | FLUX.2 klein or FLUX.1 schnell | Cloudflare Workers AI | Daily free allowance, roughly 50–170 images |
| Moving shots | Wan 2.2 TI2V-5B (image-to-video); HunyuanVideo 1.5 as an alternative | Kaggle notebook (2× T4), Colab as backup | About 30 GPU hours a week on Kaggle, phone verification |
| Music and song | ACE-Step 1.5 | Kaggle or Colab | Open weights, outputs usable commercially |
| Assembly | FFmpeg, Remotion if you want animated titles | Your machine | Free |
| Showcase | A static page or a Gradio Space | Hugging Face | Free |

Claude Code and Codex are what many professionals use day to day. They are paid, and the free agents above are enough for this challenge. If we open a frontier lane for this cohort, we will share capped access to Omni Flash, Nano Banana and Lyria 3.5 through an organisation key, so you can compare them with the open models.

The binding constraint is GPU time and queueing, not money. A five-second 720p Wan 2.2 clip takes several minutes on a strong consumer GPU, and longer on a T4. Drafting at 480p, batching your jobs and measuring will make your quota go further. Appendix A describes each of these models and how it differs from a text model.

---

## The path

The work runs in three phases, each ending in a checkpoint you can play. If you fall behind, the checkpoint points to the next concrete thing to finish. Nobody needs to end with nothing: if video generation fails you, animating your keyframes with a slow pan-and-zoom in FFmpeg works, and a narrated, scored, subtitled sequence of stills is still a film. Your cohort's Slack channel is a good place to ask a colleague for a review or a second opinion at any checkpoint.

### Phase 1: the story and the radio cut

1. Set up a Gemini API key, a Cloudflare account, a phone-verified Kaggle account, and Antigravity CLI or OpenCode. A smoke test that calls each provider once and logs its latency to `runs.jsonl` tells you early what works.
2. Choose your story and your audience. Talking to the person whose story it is will make the film better. If a real person's face, likeness or voice will appear, their consent is recorded in `ETHICS.md` before anything of them is generated.
3. Write the audience and intent in `DESIGN.md`: who will watch this, where, and what they should feel or understand when it ends.
4. Write a JSON Schema for the storyboard, then have your agent draft `storyboard.json` against it: eight to twelve shots, durations, image and motion prompts, narration lines, music cues. Validate it in code.
5. Generate the narration with Gemini TTS and assemble a radio cut: narration over placeholder music on a black screen. Play it to at least three people from your audience, in person or on Slack, to find out what lands. Write down in `DESIGN.md` what they said and what you will change.

**Checkpoint:** the radio cut plays end to end, and `DESIGN.md` records the first user test.

### Phase 2: pictures and music

1. Generate a character and style reference sheet first, then the keyframe for every shot, conditioned on it. Iterate until your main character is recognisably the same person across shots.
2. Run Wan 2.2 image-to-video on Kaggle for as many shots as your quota allows. Caching the stage's outputs by a hash of its inputs means a re-run regenerates only the shots you changed.
3. Generate a few ACE-Step candidates for the score (three is a good number), choose one and write down why.
4. Log every call. Record each experiment as hypothesis, change and result in `EXPERIMENTS.md`, and each failure in `FAILURES.md`.

**Checkpoint:** a rough cut with a picture for every shot and the chosen score.

### Phase 3: the edit, the release, the explanation

1. Cut to the music, duck the score under the narration, burn in subtitles, normalise loudness, add the end card, and export both aspect ratios, all in code and from the storyboard.
2. Show the near-final cut to at least three people from your audience, and record in `DESIGN.md` what they said and what changed. This is your second user test.
3. Write the README, `ARCHITECTURE.md` and `COSTS.md`, and make sure `make film` (or your equivalent) runs the whole pipeline from a clean clone. Then write your report, as a PDF or Word document or at a link.
4. Post the film with the platform's AI label switched on, and write the post yourself: the story, why it matters to you, and one thing you learned building it.
5. Record a walkthrough of at most five minutes: the architecture, one hard decision, and one shot regenerated live. For the live part, change one keyframe prompt or one narration line in `storyboard.json`, rerun the pipeline, and show that only that shot regenerates. You do not need to rerun Wan 2.2 on camera. You may pause the recording while the job runs, and showing the logs with a single new model call counts as evidence.

**Checkpoint:** the film is public, the repository runs the pipeline end to end, the walkthrough is recorded and the report is written. Then submit both assignments by Thursday, 26 November, at 23:59 East Africa Time.

A few practices are ones we have found pay off: a JSON contract between stages, a reference sheet before keyframes, logging every call, and letting the agent write the stage scripts while you design and review. You are free to do it differently. The report asks you to describe one case where a practice we suggested beat your instinct and one where it did not, so it is worth noting these as you go.

---

## Raising the ceiling

The path above has a floor that everyone can reach. It has no ceiling. If you finish early, or if a question grabs you, go further. A few directions we would find interesting, though your own will often be better:

- **More languages.** Make the film in Afaan Oromo, Tigrinya or Somali as well. We could not confirm that every model handles them well; find out, and document exactly where they fail.
- **A song instead of a score.** Write lyrics in your language, generate a song with ACE-Step, and cut a lyric video with timed captions. Test how well it pronounces your language.
- **A real benchmark.** Generate the same shot with an open model and a frontier model, record cost and latency, and run a blind preference test with at least five people.
- **A tool for others.** Package your pipeline as a CLI or an MCP server, so that someone else (or their coding agent) can make their own film from a storyboard.
- **A tool for your family.** A small web app in which a relative who does not code can tell their own story and get a film back.
- **Better consistency.** Train a small LoRA on your character sheet and measure whether consistency improves.
- **The audience itself.** After you post, measure the response and tell us what you learned about what people share.

We will judge this part on insight, not volume. One well-measured experiment that changed your mind is worth more than five features bolted on. Describe what you did, and what it taught you, in your report.

---

## Consent, labelling and licences

The film is about real people, so a few things matter here. You record how you handled each one in `ETHICS.md`. Consent is the one that affects grading, as described under assessment.

- **Consent for likeness and voice.** Gemini TTS can replicate a voice. If a real person's voice or face appears, we ask for their recorded, informed consent for this use, and that the words in their mouth are ones they agreed to.
- **Labelling.** YouTube, TikTok and Meta ask you to disclose realistic AI content, so switching the disclosure on when you post is the straightforward route. The AI end card is part of the film's deliverables. Leaving watermarks and provenance metadata (SynthID, C2PA) intact keeps the file honest about where it came from.
- **Licences.** It helps to note the licence of every model and output as you choose them. Wan 2.2 is Apache 2.0, ACE-Step 1.5 outputs may be used commercially, and other models carry their own terms.
- **Style.** Describing the qualities you want (warm, grainy, hand-painted) usually works better than naming a living artist, and avoids borrowing someone's identity.
- **Private data.** Several free endpoints may use what you send them to train their models, so you may want to keep private family details out of those.

---

## What you submit, and the interview

You submit in two assignments, each with its own submission form. **Both are due by Thursday, 26 November, at 23:59 East Africa Time.**

**Assignment 1 is "B2W0: AI-Content Generation - Codebase and Report".** It is graded against the codebase and report criteria below, and every submission is followed by an AI interview. It takes two things:

- The link to your public GitHub repository, with the files above and one documented command that runs the pipeline end to end.
- Your report, uploaded as a PDF or Word document or given as a link. In it: what you set out to make and for whom, what you learned from your audience, the hardest problem and how you solved it, the suggested practice that helped and the one that did not, any ceiling work you did, and what you would build next.

The grading of assignment 1 reads code, text, logs and documents. Audio, video and image files may sit in your repository as part of the pipeline, but we do not open them there.

**Assignment 2 is "B2W0: AI-Content Generation - Film, Walkthrough and Post (manual grade)".** Our team grades it by hand. Submit the link to your vertical (9:16) MP4 as the main submission, then add these links as attachments on tenx:

- Your horizontal (16:9) MP4.
- Your walkthrough video, at most five minutes.
- Your public post, or a screenshot of it if you chose not to post.

Please make sure each link opens without a login, or share it with us. There is no separate interview for assignment 2; the interview on assignment 1 covers the whole project, film included.

After you submit assignment 1, an AI interviewer will talk with you about your work. Expect to be asked why your pipeline is shaped the way it is, to walk through an entry in your experiment log, to describe a failure and what you did about it, and to say what your audience told you and what changed because of it. The interview is where we learn whether the repository reflects your own understanding, so it is worth preparing by rereading your own logs and notes.

---

## How your work is assessed

Your work is assessed in two parts, one per assignment, each out of 100. Assignment 1 is graded by reading your repository's code, text, logs and documents together with your report, and the interview checks that the work is yours and that you understand it. It does not open audio, video or images. We cannot grade video automatically, so our team grades the film, the walkthrough and the post by hand in assignment 2. We weigh process as heavily as the film: the logs are where curiosity, grit and open-mindedness become visible.

### Assignment 1: codebase and report

| Criterion | Points | What earns full marks |
| --- | --- | --- |
| Software engineering and reproducibility | 20 | Clear stage boundaries around a validated `storyboard.json`; caching so re-runs regenerate only what changed; retries; no secrets committed; `runs.jsonl` complete; one documented command runs the pipeline end to end from a clean clone, as the README, code and logs show |
| Documentation | 10 | A README a stranger can follow; `ARCHITECTURE.md` that explains contracts, caching and failure handling |
| Design thinking and audience | 10 | Audience and intent stated before generating; written notes of two user tests, the radio cut and the near-final cut, each with at least three people from your audience; the storyboard visibly changed by what they said; every shot has a stated reason |
| Experimentation and iteration | 10 | At least ten logged experiments with hypotheses; comparisons backed by evidence in text or logs; reasons for each choice |
| Troubleshooting and persistence | 10 | `FAILURES.md` shows real blockers (quota, memory, consistency, language), what you tried, and how you resolved or worked around them |
| Measurement | 5 | Measured latency and GPU minutes per stage, a list-price cost equivalent, and a frontier comparison where you had access |
| Consent, labelling and licences | 5 | Consent recorded for every real person shown or voiced; licences checked; labelling plan clear |
| Report: reflection and learning from your audience | 10 | A specific, candid account tied to evidence in the repository: what your audience said, what changed because of it, and the hardest problem and how you solved it |
| Report: suggested practices tested honestly | 10 | One practice that beat your instinct and one that did not, each with evidence |
| Report: curiosity beyond the floor | 10 | Ceiling work that produced insight, as your written account and repository show: an extra language tested, a benchmark, a tool others can use, an idea of your own |

### Assignment 2: film, walkthrough and post (graded by our team)

| Criterion | Points | What earns full marks |
| --- | --- | --- |
| The film | 50 | 60–90 s in both aspect ratios; clear narration, score ducked, accurate subtitles; consistent characters and style; the AI end card; a story that lands for the audience you chose |
| Walkthrough video | 30 | At most five minutes; the architecture and one hard decision explained clearly; one keyframe prompt or narration line changed in `storyboard.json`, the pipeline rerun, and only that shot regenerated, shown on screen (pausing while the job runs and showing the logs are fine) |
| Public post | 20 | Public and written by you: the story, why it matters to you and one thing you learned; the platform's AI label switched on |

**One gate applies:** if a real person appears or is voiced without a consent record in `ETHICS.md`, the film scores zero, however good it is.

---

## Appendix A: Glossary

Plain-language definitions of terms from film, music, sound, design and generative AI that you will meet in this challenge. Skim it once and come back when a word is unfamiliar. If something is missing, the cohort's Slack channel is a good place to ask a colleague.

### How media models differ from text models

A text model writes one token at a time, each token chosen from what came before, and it remembers the conversation so far. Most image, video and music models work differently. They start from random noise and refine it over a number of steps, guided by your prompt, until a whole image, clip or track appears at once. The output is continuous (pixels, audio samples) rather than a sequence of words.

A few consequences follow, and they explain much of what you will see in practice:

- The same prompt gives a different result for each seed, so generating several candidates and choosing one is normal practice.
- The model has no memory of your previous clip. Consistency comes from what you give it each time: a reference image, a fixed seed, the same style description.
- More steps usually means better quality and more waiting. Distilled models are trained to reach a good result in a few steps, which is why some of the models below are fast.
- The cost is GPU time and memory, so the limits you meet are quota, queue time and out-of-memory errors, not tokens.
- Small details such as hands, text inside an image and the identity of a face are common weak spots, and they are easier to fix in the plan (a better keyframe, a simpler prompt) than in the clip.

### Story and production

| Term | Meaning |
| --- | --- |
| Logline | One sentence that sums up the story. |
| Treatment | A short prose description of the whole film, written before the script. |
| Script | The written text of the film. Here it is mostly narration lines plus a description of each shot. |
| Storyboard | A sequence of pictures or descriptions, one per shot, that plans what the audience will see. Your `storyboard.json` is a machine-readable storyboard. |
| Shot | One continuous piece of footage between two cuts. |
| Scene | A group of shots in one place and time. |
| Beat | A small unit of story in which something changes: a decision, a surprise, a feeling. |
| Motif | An image, sound or idea that returns during the film and gains meaning each time. |
| Pacing | How fast the story moves, set by shot length, cutting and music. |
| Continuity | Keeping things consistent across shots: the same character, costume, light and place. |
| Pre-production | Planning before anything is made: story, script, storyboard, look, schedule. |
| Production | Making the raw material: filming, or here generating images and clips. |
| Post-production | Everything after: editing, sound, music, colour, subtitles, export. |
| Animatic | A storyboard turned into a timed video, with rough sound. Its job is to test pacing before the expensive work. Your radio cut is the audio-only ancestor of an animatic. |
| Radio cut | Our name for narration over placeholder music on a black screen, used to test the story and its timing before any pictures exist. |
| Rough cut, fine cut, picture lock, final cut | Successive versions of an edit, from first assembly to the version no longer changed. |
| B-roll | Supporting footage that covers the narration, such as places, hands, objects. |
| Reference sheet, character sheet | A set of images that fixes how a character or style looks (front, side, expression), used as input for every later shot. |
| Style block | A fixed piece of prompt text describing the look (palette, light, medium) that is added to every prompt. |
| Mood board | A collection of images and colours that capture the feeling you want. |
| Golden reference | The one approved image that later shots are checked against. |

### Camera and picture

| Term | Meaning |
| --- | --- |
| Frame | One still image of a video, or the rectangle the audience sees. |
| Aspect ratio | Width to height. 16:9 is horizontal (TV, YouTube), 9:16 is vertical (phone feeds). |
| Resolution | Pixel size of the picture, written as 480p, 720p, 1080p. Draft low, finish high. |
| Frame rate (fps) | Frames per second. Cinema uses 24, which is also what Wan 2.2 produces. |
| Extreme wide / long shot | The subject is tiny in a large place. Often used to establish where we are. |
| Wide / long shot | The whole person and a good part of the surroundings. |
| Medium shot | A person from about the waist up, with some surroundings. |
| Medium close-up | From about the chest up, mostly the person. |
| Close-up | A face, or a single object, fills the frame. It carries emotion or a detail that matters. |
| Extreme close-up | A part of a face (eyes) or a tiny detail. |
| Establishing shot | A first shot that tells the audience where and when the scene happens. |
| Insert, cut-in | A close shot of an object in the scene (a hand, a radio dial). |
| Cutaway | A shot of something else that relieves or comments on the main action. |
| Over-the-shoulder, POV | A view from behind one person, or through someone's eyes. |
| Eye-level, high-angle, low-angle | Where the camera sits relative to the subject. High looks down and can make a subject small, low looks up and can make it large. |
| Pan, tilt | The camera turns left or right, or up or down, without moving position. |
| Dolly, push-in, track | The camera physically moves toward, away from or alongside the subject. |
| Zoom | The lens changes focal length. It looks different from a dolly because the perspective does not change. |
| Orbit | The camera circles the subject. |
| Locked-off, static | The camera does not move. |
| Handheld | A slightly shaky camera that feels immediate and human. |
| Depth of field, bokeh | How much of the picture is in focus, and the soft blur of the out-of-focus parts. |
| Composition | How things are arranged in the frame: rule of thirds, headroom, leading lines, symmetry, negative space. |
| Key light, backlight, rim light | The main light, light from behind, and the thin bright edge it draws around a subject. |
| Hard and soft light | Sharp-edged shadows versus gentle gradual ones. |
| Golden hour | The warm, low light shortly after sunrise or before sunset. |
| Low-key, high-key | Mostly dark and contrasty versus bright and even. |
| Colour temperature | Warm (orange) to cool (blue) light. |
| Colour grading, LUT | Adjusting colour and contrast in the edit to set a mood. A LUT is a saved grade you can apply to every shot. |
| Ken Burns effect | A slow pan and zoom across a still image so it feels alive. Easy in FFmpeg with the zoompan filter. |
| Parallax | Layers at different distances move at different speeds, which gives a flat image depth. |

### Editing and delivery

| Term | Meaning |
| --- | --- |
| Cut | The moment one shot is replaced by the next. |
| Jump cut | A cut within the same scene that visibly jumps in time or position. |
| Match cut | A cut that links two shots through a similar shape, movement or idea. |
| Crossfade, dissolve | One shot gradually blends into the next. |
| Fade to black | The picture fades out to black. Often used for endings. |
| Montage | A run of short shots that together compress time or build a feeling. |
| J-cut, L-cut | Audio from the next shot starts before the picture changes (J), or audio from the previous shot continues after the picture changes (L). |
| Timeline | The arrangement of picture and sound tracks over time. |
| Timecode | A time address in a video, written hours:minutes:seconds:frames. |
| Keyframe | This word has two meanings. In animation it marks a key moment or pose. In this challenge it is the generated still image that a shot starts from. |
| Subtitles, captions | Text of the narration on screen. Burned-in (open) subtitles are part of the picture. A subtitle file such as SRT is separate and can be switched on or off. |
| Safe area | The part of the frame where text is not covered by a platform's buttons or cut off by cropping. It matters most in vertical video. |
| End card | A final still that carries a message. Here it says the film was made with AI. |
| Codec, container | The codec compresses the video (H.264 is common). The container (MP4) holds picture, sound and subtitles together. |
| Bitrate | How much data per second a file uses. Higher usually means better quality and a bigger file. |
| Render, export | Producing the final video file from the edit. |
| Proxy, draft | A low-resolution version used while working because it is fast. |

### Sound and music

| Term | Meaning |
| --- | --- |
| Soundtrack | Everything the audience hears. |
| Score | Original music written for the film. It usually has no words, so it supports the story without competing with the narrator. |
| Song | Music with lyrics, which can stand on its own. |
| Source music | Music that exists inside the story, such as a radio playing. |
| Cue | One piece of music for one moment of the film. |
| Spotting | Deciding where music starts and stops, and what each cue should do. Professionals do this with the director and write down timecodes. |
| Temp track | Placeholder music used while editing so the cut has a feeling to aim at. |
| Theme, leitmotif | A short musical idea tied to a character or feeling and brought back. |
| Underscore | Quiet music under dialogue or narration. |
| Tempo, BPM | Speed of the music in beats per minute. |
| Key, time signature | The set of notes the piece is built on, and how beats are grouped (4/4 is the most common). |
| Melody, harmony, rhythm | The tune, the chords that support it, and the pattern of beats. |
| Timbre, instrumentation | The colour of a sound, and which instruments play. |
| Dynamics | Loud and soft within the music. |
| Stem | A separate audio file for one group of sounds (voice, music, effects), so each can be balanced on its own. |
| Dialogue, narration, voice-over | Speech. Narration is a voice that tells the story and is not part of a scene. |
| Sound effects (SFX) | Added sounds such as a door, a step, a gust of wind. |
| Foley | Everyday sound effects performed live to match the picture, such as footsteps and cloth. |
| Ambience, backgrounds | The continuous sound of a place: market noise, rain, a quiet room. |
| Room tone | The sound of an empty space. It fills gaps so silence does not feel dead. |
| Mix | Balancing all sound layers into one track. |
| Level, gain, dB | How loud a signal is, and the decibel scale used to measure it. |
| Headroom, clipping | The space left before the signal gets too loud. Past it the sound distorts, which is clipping. |
| Peak, true peak | The loudest instant. True peak estimates the real loudest point after conversion, and about minus 1 dB is a common ceiling. |
| Loudness, LUFS | How loud something seems to a listener, measured in LUFS. YouTube and Spotify use about minus 14 LUFS as their reference. |
| Normalisation | Adjusting a file to a target level, by peak or by loudness. |
| Ducking | Automatically lowering the music while the narrator speaks and raising it again in the pauses. |
| Sidechain compression | The technique behind ducking: the voice controls a compressor on the music. In FFmpeg it is the sidechaincompress filter. |
| Compressor, limiter | Tools that reduce loud peaks so levels are even, and that stop the signal from exceeding a ceiling. |
| EQ | Equalisation: boosting or cutting parts of the frequency range to give each sound its own space. |
| Fade, crossfade | Gradual rise or fall of volume, or one sound blending into another. |
| Sample rate | Audio samples per second. 44.1 or 48 kHz is normal. |
| Mono, stereo | One channel, or two (left and right). |
| Mastering | Final polishing and level setting of a finished mix. |
| Prosody | The rhythm, stress and melody of speech. Good narration gets it right. |
| TTS | Text to speech: a model that turns written text into spoken audio. |
| Voice cloning | Making a model speak in a specific person's voice. It needs that person's recorded consent. |

### Design thinking and testing

| Term | Meaning |
| --- | --- |
| Design thinking | A way of working that starts from the people you design for. Its five stages are empathise, define, ideate, prototype and test. They repeat and overlap rather than run once in order. |
| Empathise | Learn about your audience by listening to and watching them. |
| Define | State the need or problem in a sentence, such as: how might we help my cousins in the diaspora feel close to their grandmother's village? |
| Ideate | Produce many possible approaches before choosing one. |
| Prototype | Build the cheapest thing that can be reacted to. Your radio cut is a prototype. |
| Test | Put the prototype in front of people and learn from what they do and say. |
| Audience, persona | The people you make the film for. A persona is a made-up but realistic person who stands for them. |
| Intent | What you want the audience to feel or understand at the end. |
| Brief | A short written statement of audience, intent and constraints. |
| Low-fidelity, high-fidelity | A rough prototype versus a polished one. Start low, because feedback is cheaper. |
| User test, feedback session | Showing your work to a few people and noting what they say and where they react. |
| Think-aloud | Asking a viewer to say what they think as they watch. |
| Insight | A conclusion from feedback that changes your plan. |
| Iteration | One more loop of change and test. |
| Blind preference test | Showing two versions without saying which is which, and asking which people prefer. |
| Constraint, trade-off | A limit (quota, time, language support) and the choice it forces between quality, speed and cost. |

### Generative model terms

| Term | Meaning |
| --- | --- |
| Diffusion model | A model that creates something by removing noise step by step, guided by the prompt. |
| Step, inference step | One round of noise removal. Fewer steps is faster, more steps is usually better. |
| Seed | The number that fixes the starting noise. The same seed with the same inputs gives the same result, which makes experiments comparable. |
| Guidance (CFG) | How strongly the output is pushed to follow the prompt. Too high can look harsh or artificial, too low drifts away from the prompt. |
| Latent space, latent | A compressed numerical representation of an image, video or sound in which the model works. It is much cheaper than working on raw pixels. |
| VAE | The component that compresses a picture or video into a latent and expands it back. A stronger compression lets a larger clip fit in memory. |
| Text encoder | The part that turns your prompt into numbers the model can follow. |
| Transformer, DiT | The kind of neural network that does the work. A DiT is a diffusion transformer. |
| Flow matching, rectified flow | A related training method in which the model learns a smooth path from noise to the result. FLUX models use it. |
| Mixture of experts (MoE) | A model made of several specialist parts of which only some are used at each step, so it can be large without being slow. Wan 2.2's larger models use it. |
| Distillation | Training a faster or smaller model to imitate a bigger one. A distilled image model may need four steps instead of fifty. |
| Parameters (5B, 14B) | The size of the model, in billions of learned numbers. Bigger usually means better and heavier. |
| VRAM | The GPU's memory. It decides which models fit. |
| Precision, quantisation (fp16, bf16, fp8) | Storing the model's numbers with fewer bits so it fits in less memory, at a small cost in quality. |
| Offloading | Moving parts of a model between GPU and ordinary memory to fit on a small GPU, at the cost of speed. |
| Weights, checkpoint | The saved numbers that are the trained model. |
| Open-weight | The weights can be downloaded and run by you. Open-weight is not always the same as fully open-source, so read the licence. |
| Licence (Apache 2.0, MIT, non-commercial) | The terms for use. Apache 2.0 and MIT are permissive. Non-commercial licences limit paid use. |
| Inference, training, fine-tuning | Using a trained model, creating one, or adapting one to your own data. |
| LoRA | A small add-on trained on a few examples that teaches a model a particular character or style without retraining it all. |
| Text-to-image, text-to-video, image-to-video | Generating a picture or clip from text, or animating a given image under the guidance of text. TI2V models do both. |
| Conditioning, reference image | Extra input that steers the output, such as an image the result should follow. |
| First-frame and last-frame control | Some video models can be given the picture a clip should start from, and sometimes the one it should end on. |
| Inpainting, repainting | Regenerating only a chosen part of an image, or a chosen stretch of a song. |
| Upscaling, frame interpolation | Increasing resolution after generation, or adding in-between frames for smoother motion. |
| Negative prompt | A description of what to avoid. Some models use it, and some do not. |
| Prompt adherence | How faithfully the output follows the prompt. |
| Temporal consistency | Whether things stay the same from frame to frame. Failures show up as flicker, morphing or warping. |
| Identity drift | A character slowly or suddenly turning into a different person across shots or within a clip. |
| Artifact | A visible or audible error that a model produces, such as extra fingers or garbled text. |
| Batch | Several results produced in one run, usually with different seeds. |
| Latency, throughput | How long one result takes, and how many you get per hour. |
| Quota, rate limit, free tier | The amount a provider lets you use, how fast it lets you call, and the part of a service that costs nothing. |
| Watermark, SynthID, C2PA | Marks and metadata that show a file was made by AI. Leaving them in place keeps the file honest about its origin. |

### The models and tools in this challenge

**Gemini 3.8 Flash and Flash-Lite** are Google's language models. They are ordinary text models, and you use them for the script, the storyboard and translation. Flash-Lite is the lighter option for many small calls.

**Gemini TTS** turns text into speech. Unlike a text model it returns audio. You can steer it with a plain-language style instruction (for example calm, warm, slow) and pick a named voice, and it supports single and multiple speakers and a long list of languages. Check the current language list for yours, and listen to the output in your own language before relying on it, since quality differs between languages.

**FLUX.2 klein and FLUX.1 schnell** are image models from Black Forest Labs. The word klein is German for small. The distilled klein models make an image in four steps, in roughly one to two seconds on a recent consumer GPU, and they can also edit an image using reference images. The 4B version is released under Apache 2.0, while the larger 9B version has a non-commercial licence. FLUX.1 schnell is an earlier model in the same family, also distilled to need very few steps. On Cloudflare Workers AI you call them through an API, and you get a daily free allowance.

**Wan 2.2** is an open video model family. The TI2V-5B version takes a prompt and optionally a starting image and makes a short clip at 720p and 24 frames per second. Its video compression is strong enough for it to run on one consumer GPU such as an RTX 4090. The larger A14B versions use a mixture of experts. For you the practical workflow is a keyframe plus a prompt about motion and camera, giving a clip of a few seconds. On a Kaggle T4 it is much slower than on a 4090, so drafting at lower resolution and batching saves time.

**HunyuanVideo 1.5** is another open video model, useful as an alternative if Wan does not suit a shot.

**ACE-Step 1.5** is an open music model. You describe the music in a caption (style, mood, instruments, texture) and can add lyrics, a duration, a tempo and a key, and it returns a full track, instrumental or with vocals. It has two parts. An optional language-model planner works out the structure and refines your caption, and a diffusion transformer then turns that plan into audio. It has been distilled to use only a handful of steps, so a track takes seconds on a consumer GPU rather than minutes. It handles lyrics in more than 50 languages, can generate up to eight candidates in one batch, and can also edit existing music, for example repainting a section. It is released under the MIT licence and trained on licensed, royalty-free and synthetic data. Because every seed gives a different piece, it works best used like a composer's sketchbook: generate a few, listen, choose one.

**FFmpeg** is the command-line tool that does almost everything with audio and video: cutting, joining, resizing, burning in subtitles, mixing, ducking, loudness normalisation and the Ken Burns zoom. It is not AI. The same inputs give the same output, which is exactly why it suits the assembly stage of a pipeline.

**Remotion** lets you describe a video as React components and render it to MP4, which is handy for animated titles and the end card.

**Kaggle and Colab** are hosted notebooks with free GPUs. They have weekly quotas and sessions that time out, so scripts that save their outputs as they go are worth the effort. **Cloudflare Workers AI** is a hosted service where you call models by API, and **Hugging Face** hosts model weights and small web demos (Spaces). **Antigravity CLI and OpenCode** are coding agents that write code from your instructions in a terminal.

---

## Appendix B: Tips and tricks

Practical advice from what professional filmmakers, composers and AI video practitioners write about. None of it is required. Take what helps, and if you are unsure about something, Slack is a good place to ask a colleague to look at your work. Sources for most of this are in Appendix C.

### Before you generate anything

- Writing the story in three to five sentences first, with one picture per beat, saves a lot of generation. When the story is unclear, generating more material produces more inconsistent material.
- It helps to settle three things on one page: who watches, where they watch (a phone, usually vertical), and the one feeling you want at the end.
- Film people say that every minute spent planning saves several in editing. A planned storyboard is cheap to change, a generated shot is not.
- Timing the narration first is a good habit. Professionals cut picture to the voice track, so the radio cut tells you how long each shot needs to be. As a rough guide, spoken narration runs at about two to two and a half words per second, so 60 to 90 seconds means roughly 130 to 220 words. Your own language and voice will differ, so measure with your TTS output.
- A cheap prototype is the best investment. A radio cut can be tested in minutes, and a friend's reaction to it is worth more than another round of image prompts.

### Storyboard and shots

- Eight to twelve shots over 60 to 90 seconds means about six to eight seconds a shot. Image-to-video clips are usually around five seconds, so some shots will hold on a still or use a slow pan.
- One idea and one movement per shot works better than several. If you cannot say in a sentence why a shot exists, the film may not need it.
- Varying shot size helps the viewer: a wide shot to show where we are, medium shots for what happens, close-ups for feeling.
- Fewer characters means fewer consistency problems. A story about one person and one place is easier than a crowd.
- Putting the reason for each shot in the storyboard is useful for you, for reviewers and for the interview.

### Keyframes and consistency

- Locking the look first is what practitioners recommend: a character sheet, a style block and one approved reference image, then every shot generated against them.
- Generating several options for each character and place, then picking one, is cheap for images and pays off later. One documented 70-second production generated four options per reference and kept two characters consistent across every scene this way, without training anything.
- Image-to-video is much more consistent than text-to-video, because the composition, light and subject are already fixed in the image.
- Keeping the style block and character description attached to every prompt avoids drift, which mostly comes from re-describing things differently each time.
- Text inside generated images (signs, titles) often comes out garbled. It is easier to add words in code, as subtitles or titles.
- Faces and hands deserve a quick check on every keyframe before spending GPU time animating it.
- A fixed seed lets you compare two prompts fairly. A varied seed is for exploring.

### Moving shots

- When the image already shows the subject and the place, the video prompt only needs the motion and the camera. For example: the woman slowly turns her head, the camera pushes in gently, soft wind in the grass.
- A formula used for Wan prompts is subject, action, environment, camera, light, style, motion and quality. For image-to-video you can drop most of it and keep motion and camera.
- Contradictory camera instructions can break a clip. Asking for a fixed camera is a clear way to keep it still.
- Slow and gentle motion looks better than fast, complex action, and short clips stay more consistent than long ones. A longer scene can be several short clips cut together.
- If a clip is about 80 percent right, trimming it or editing around the flaw is often better than starting again, since regeneration can throw away the good parts.
- Artifacts such as flicker, morphing and drifting faces usually improve with a simpler prompt, a better keyframe or less motion.
- Many clips have a weak first or last half second. Trimming them in the edit is free.
- The slow pan-and-zoom over a still (Ken Burns) is a respectable shot, and a fallback when a clip fails. Slow, varied movement between consecutive shots keeps it from feeling repetitive.
- Drafting at 480p, batching jobs and letting them run while you do something else makes the best use of a weekly GPU quota. Logging latency and GPU minutes as you go gives you COSTS.md almost for free.

### Narration

- Writing for the ear means short sentences, concrete images and no tongue-twisters. Reading the script aloud to yourself finds most problems.
- Generating narration line by line, one file per shot, makes re-takes cheap and timing easy to adjust.
- Names and places are where TTS goes wrong most often. A native speaker listening once, a relative or a colleague on Slack, catches pronunciation errors you cannot hear.
- A short style instruction (calm, warm, unhurried) usually improves a voice more than switching voices.
- If a model handles your language badly, that is useful evidence. A note in FAILURES.md about where it failed is exactly what the troubleshooting criterion looks for.
- Subtitles are easier to read with at most two lines and about 40 characters per line, and when they stay inside the safe area of the vertical frame.

### Music

- Composers start by watching the film and deciding where music begins, builds and ends. A tiny cue list with timecodes, written before you generate, does the same job.
- Under narration, music with a gentle texture and no strong lead melody leaves room for the voice. A theme that returns near the end gives the film a shape.
- With ACE-Step, the caption matters most. Combining style, mood, instruments, texture and era works better than one word, and writing less gives more surprise while writing more gives more control.
- Tempo and key belong in the metadata fields, not in the caption. Asking for a slow ballad at a fast tempo is a common contradiction.
- Writing instrumental, or using the instrumental tag, keeps vocals out of a score.
- Thirty to sixty seconds is the most stable length. For a longer film you can generate in sections and join them.
- Generating a batch of candidates, listening at low volume under the narration, and noting why you chose one is how professionals audition ideas too.

### Mixing and export

- Professionals build a mix around the dialogue: the voice is the spine, the music sits under it and effects punctuate. Here the voice is the narration.
- A film soundtrack has four layers: dialogue, effects, ambience and music. A very quiet ambience or a few small effects can make AI pictures feel much more real, and you can leave them out entirely.
- Sounds from different tools come out at different levels. Bringing each to a similar loudness before mixing means your balance decisions are creative ones rather than repairs.
- For ducking in FFmpeg, the sidechaincompress filter lowers the music when the voice is present. A slow, natural setting to start from is a threshold of 0.02, a ratio of 6, an attack of 300 ms and a release of 1500 ms. Tune by ear.
- Normalising the final export to about minus 14 LUFS with a true peak near minus 1 dB suits YouTube and most social platforms. Making it louder gives no benefit, because platforms turn loud files down. FFmpeg's loudnorm filter does this, and a two-pass run is more accurate.
- Balance the layers first, then set the final loudness.
- Listening on a phone speaker and on headphones before export is the quickest sanity check.
- Composing the keyframes so the subject sits in the middle of the frame makes the vertical and horizontal versions much easier to produce from the same material.
- An MP4 with H.264 video and AAC audio plays almost everywhere. A constant frame rate and a two to three second end card keep things tidy.

### Working habits

- An approval step between stages helps: story, then radio cut, then stills, then clips, then edit. Moving on only when the previous stage feels right avoids regenerating expensive material.
- Putting prompts and seeds in the storyboard, rather than hidden in code, makes a run reproducible and easy to explain.
- Setting a limit of, say, three attempts per shot before using a fallback keeps you moving.
- Committing small and often, keeping secrets out of the repository, and writing a short note whenever something breaks makes the documentation files nearly write themselves.
- Showing a rough cut early is cheap to do and gives colleagues something concrete to react to. Slack is a good place to ask for a review, a native-speaker listen or a second opinion on a shot.

### Common mistakes and what to do instead

| Mistake | What tends to work better |
| --- | --- |
| Generating clips before the story and the narration timing are settled | Settle the story and the radio cut first, and let the narration set shot lengths. |
| Making the character sheet after the shots | Fix the character and style first, and generate every keyframe against them. |
| Re-describing the subject in an image-to-video prompt | Describe only the motion and the camera, since the image already holds the subject. |
| Long clips with a lot of action | Short clips with one gentle movement, cut together. |
| Words inside generated images | Add titles and text in code. |
| Music that is too busy or loud under the voice | Choose a quiet texture and duck it under the narration. |
| Mixing sources at very different levels | Bring each source to a similar loudness first, then mix. |
| Exporting louder than the platform target | Aim at about minus 14 LUFS and keep true peaks below minus 1 dB. |
| Changing several things between two runs | Change one thing, keep the seed fixed, and note the result in EXPERIMENTS.md. |
| Not recording seeds and parameters | Log every call, so any shot can be reproduced or explained. |
| Spending the GPU quota on high-resolution drafts | Draft low, batch, and finish only the chosen shots. |
| Testing only with yourself | Show the cut to people who are like your audience. |
| Leaving consent and licences until the end | Record consent before generating anything of a real person, and note licences as you pick models. |

---

## Appendix C: How professionals do it, step by step

This appendix describes how film, animation and film music are made in professional work, stage by stage and layer by layer, and where each step shows up in your pipeline. It is a map, not a standard you have to match. The reading list at the end points to the sources.

### The stages of a film

Most sources divide a film into five stages: development, pre-production, production, post-production and distribution.

| Stage | What happens | In your pipeline |
| --- | --- | --- |
| Development | The idea is shaped: the story, a first script, who it is for. | Choosing the story and audience, and writing the intent in DESIGN.md. |
| Pre-production | Everything is planned before the expensive work: script locked, storyboard, look, schedule, consent. | The schema, storyboard.json, the reference sheet, ETHICS.md. |
| Production | The raw material is made: filming, or for animation, creating the pictures. | Keyframes and moving shots. |
| Post-production | Editing, sound design, music, colour, subtitles, mix and export. | Narration, score, assembly, ducking, loudness, end card, exports. |
| Distribution | The film is released and promoted. | The public post and the walkthrough. |

A saying in film schools is that every minute spent in pre-production saves about three in post-production. It is the reason professionals draw a storyboard before they shoot, and the reason your pipeline begins with a plan.

### How an animated film is built, layer by layer

Animation studios work from rough to fine and test the story at each level before spending on the next one.

1. Story and script. The idea is written down and tested on paper.
2. Storyboard. Each shot is drawn as a still. Story problems are found here, when they are cheap to fix.
3. Animatic, also called a story reel. The storyboard stills are placed on a timeline with rough dialogue and music to test pacing. It is the last cheap check before the real work, and finished scenes replace the stills one by one as they are completed.
4. Layout. The camera position, the framing and the staging of each shot are fixed.
5. Production. Backgrounds, characters and effects are made, usually as separate layers so each can be changed alone. Typical layers are background, midground, character, foreground and effects such as dust or light.
6. Lighting and rendering, then compositing, where the layers are combined and given a common look.
7. Sound and music, then colour grading, and finally delivery in the formats needed.

Your pipeline follows the same order in miniature: the storyboard is the plan, the radio cut is an audio animatic, keyframes are a flattened layer, moving shots are production, and FFmpeg assembly is compositing and delivery.

### How a soundtrack is built, layer by layer

Professional post-production sound has four main layers: dialogue, sound effects, backgrounds or ambience, and music. Foley, the live-performed everyday sounds, belongs to the effects layer.

1. Dialogue (and narration) is edited and cleaned first, because the audience must always understand it.
2. Ambience goes in next. It gives each place a continuous sound and hides edits.
3. Effects and Foley are added where they help, with small sounds often doing more than big ones.
4. Music goes in last. It shapes the feeling, and it is lowered or removed where the voice needs space.
5. The re-recording mixer balances the layers, usually working in groups called stems (dialogue, effects, music). Equalisation gives each sound its own space and sidechain compression ducks music and effects under dialogue.
6. A loudness target for the destination is applied at the very end, and the mix is checked on small speakers as well as headphones.

Your version is the same recipe with fewer layers: narration, score, optional ambience, a ducking filter and a loudness pass.

### How a film score is made

1. The composer watches the film. First impressions of rhythm, tone and feeling matter.
2. A spotting session follows, with the director, composer and often the film editor. They go scene by scene and decide where each music cue starts and stops and what it should do emotionally. The result is a list of cues with timecodes, sometimes called spotting notes or a music summary.
3. The editor often cut the film to a temp track, music borrowed from elsewhere. It gives everyone a target feeling, though composers know it can trap a film into imitating something existing.
4. The composer sketches themes, often tied to characters or ideas, then builds each cue against the picture.
5. The director responds, the composer revises, and the final cues are recorded or produced and delivered as stems.
6. The music is mixed into the film with the dialogue and effects.

With a model like ACE-Step the roles shift. A short spotting note in your own words becomes the caption, the batch of candidates is the sketchbook, and your ear is the director.

### Design thinking, applied to a film

Design thinking has five stages: empathise, define, ideate, prototype and test. They are not a straight line, and teams loop back often.

| Stage | For your film |
| --- | --- |
| Empathise | Talk to the person whose story it is, and to the people who will watch. |
| Define | Write a sentence about who the film is for and what they should feel. |
| Ideate | Sketch several ways to tell the story before choosing one. |
| Prototype | The radio cut, then a rough cut with stills. |
| Test | Show it to people like your audience, write down what they said, change the storyboard. |

### From professional step to pipeline stage

| Professional step | Pipeline stage | Where it shows in the repository |
| --- | --- | --- |
| Treatment and script | Story and narration | DESIGN.md, narration lines in storyboard.json |
| Storyboard | Shot plan | storyboard.json and its schema |
| Look development, character sheet | Reference sheet | Reference images and the style block |
| Animatic, story reel | Radio cut, rough cut | DESIGN.md test notes |
| Production | Keyframes and moving shots | pipeline/ stages and runs.jsonl |
| Spotting | Music cues | Music cues in storyboard.json |
| Scoring | Score candidates and choice | EXPERIMENTS.md entry |
| Sound mix | Ducking and loudness | Assembly stage |
| Compositing, grade, titles | Assembly | Assembly stage |
| Delivery | Both aspect ratios and the end card | outputs/ and the second assignment |

### Reading list

The pieces below are the sources for these appendices. They are worth a look when you want depth, and each is short enough to read in one sitting.

**Film process and storyboards**

- StudioBinder, how to make a short film, the pre-production process: https://studiobinder.com/blog/how-to-make-short-film-pre-production-process
- LA Film School, the five stages of indie film production: https://www.lafilm.edu/blog/5-stages-of-indie-film-production/
- StudioBinder, what is an animatic: https://www.studiobinder.com/blog/what-is-an-animatic-definition/
- CG Spectrum, a guide to the animation pipeline: https://cgspectrum.com/blog/guide-to-animation-pipeline
- B&H, camera shot types explained: https://www.bhphotovideo.com/explora/video/tips-and-solutions/filmmaking-101-camera-shot-types
- MasterClass, a glossary of film terms: https://www.masterclass.com/articles/film-terms-guide

**Sound, music and mixing**

- USC, what post-production sound is: https://animation.usc.edu/student-portal/sound-resources/post-sound
- BFI sound design and mixing handbook (PDF): https://eprints.bournemouth.ac.uk/36627/1/BFI%20Sound%20Design%20%26%20Mixing%20Handbook.pdf
- Film Independent, how a composer creates a score: https://www.filmindependent.org/blog/know-score-composing-process-work/
- B&H, composing for film, before you score: https://www.bhphotovideo.com/explora/node/96206
- MusicRadar, writing music to picture: https://www.musicradar.com/news/soundtracking-secrets-writing-to-picture
- Hackernoon, mastering AI-generated film audio for YouTube: https://hackernoon.com/how-to-master-ai-generated-film-audio-for-youtube
- EBU R128 loudness recommendation (technical): https://tech.ebu.ch/docs/tech/tech3343.pdf

**FFmpeg**

- FFmpeg cookbook, audio ducking with sidechaincompress: https://ffmpeg-cookbook.pages.dev/en/articles/audio-ducking/
- Ken Burns effect with FFmpeg: https://el-tramo.be/blog/ken-burns-ffmpeg/
- FFmpeg filter documentation: https://www.ffmpeg.org/ffmpeg-all.html

**Design thinking**

- Interaction Design Foundation, the five stages of design thinking: https://ixdf.org/literature/article/5-stages-in-the-design-thinking-process

**The models**

- ACE-Step 1.5 technical report: https://arxiv.org/abs/2602.00744
- ACE-Step 1.5 code and guide: https://github.com/ACE-Step/ACE-Step-1.5
- Wan 2.2 code: https://github.com/Wan-Video/Wan2.2
- Wan 2.2 TI2V-5B model card: https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B
- Wan video prompt guide (Alibaba Cloud): https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt
- FLUX.2 klein announcement: https://bfl.ai/blog/flux2-klein-towards-interactive-visual-intelligence
- Gemini API, text-to-speech: https://ai.google.dev/gemini-api/docs/speech-generation

**AI video practice**

- Runway, tips for realistic AI videos: https://runwayml.com/resources/tips-make-realistic-ai-videos
- Invideo, consistent shots across a short film: https://invideo.io/faq/how-do-you-create-consistent-ai-video-shots-for-a-short/
