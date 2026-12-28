# Craft notes

Practical know-how for the storyboard, voice and build steps. Contents: workspace, connectors, stills, animation, compositing, voice, dialogue and lip sync, music and effects, the project file, checks, upscaling. Models and prices are from December 2026, so look for something newer.

## Workspace

The tools need Python, ffmpeg, fontconfig (for `fc-match` and `fc-list`) and four packages: `opencv-python-headless pillow soundfile pyloudnorm`. In a Claude chat, install any that are missing with `pip install --break-system-packages`. On the user's own computer, use a virtual environment. Copy `scripts/` into the working folder and run a tool without arguments to see how it works. Check with `fc-list` that the film's font is there in the right weight, because a missing one is replaced by another. `film.py` says so when it happens.

Files made in one chat aren't visible in another. If a film will continue elsewhere, give the user the approved stills, narration, clips and `film.json` as one zip.

## Connectors

Find the tools by searching for "fal" and "elevenlabs". Tool names can differ from those below, so go by what is there.

Each user needs their own Fal and ElevenLabs accounts with credit on them, and pays for what they generate.

**If one isn't connected**, tell the user: in Claude, open Customize, then Connectors, choose Add custom connector, paste the address and sign in. In Claude Code, run `claude mcp add --transport http --scope user fal <address>` (and the same for `elevenlabs`), then `/mcp` to sign in.
- Fal: `https://mcp.fal.ai/mcp-relay`
- ElevenLabs: `https://api.elevenlabs.io/v1/mcp`. Use this address rather than the ElevenLabs entry in Claude's own directory, which may offer fewer tools.

If they paste an API key anyway, suggest the connector instead. Keep keys out of files, logs and anything delivered.

**Fal, in order:** `recommend_model` or `search_models` → `get_model_schema` → `estimate_cost` → `submit_jobs` → `wait_for_jobs`. Submitting again starts a second paid job, so check on the first one. To send a local image, call `upload_file` with `prepare_upload`, the file name and its size in bytes, then PUT the file to the address it returns and use the `file_url`.

**ElevenLabs, in order:** `creative_list_voices` to find a voice → `creative_generate_speech`, or `creative_generate_in_flow` for `music` and `sfx` → `creative_get_flow_run_status` for the result. Speech makes two takes unless you set `generations_count` to 1, and each take costs credits. Links to generated files expire, so download straight away. If a download is blocked, try the `fallback_download_url` when there is one.

**Test the round trip early.** Before promising a film, make one cheap still, download it, and upload it back. In a Claude chat, the workspace can only reach web domains the user allows. Fal files are on `v3b.fal.media` and ElevenLabs files on `elevenlabsusercontent.com`. If either is blocked, ask the user to allow it under Settings, Capabilities, network access (on a Team or Enterprise plan, an owner does this). Uploads that stay blocked can go through Fal's `request_upload` panel, where the user picks the file. If a connector lacks something, such as word timings or music, try the other: Fal also hosts ElevenLabs speech, music, sound effects and transcription (`fal-ai/elevenlabs/speech-to-text` returns word times).

Save every output with its prompt and model, so a shot can be remade the same way.

## Stills

What worked: `google/nano-banana-3` and its `/edit` version at 2K, about $0.07 to $0.15 each.

- Write one paragraph for the look (camera, light, colour, mood) and one per character or object. Paste them word for word into every prompt.
- Build each shot from the reference images, not from text alone.
- For a correction, edit the existing still: "Keep this exact picture. Change only…". It holds everything else in place. Start again only when the angle or idea is wrong.
- For a closer shot in a scene, give the model an enlarged crop of the wide shot as the layout and list everyone from left to right. People seen only from behind get a new face when they turn, so give it their reference too.
- Counting is unreliable. For groups, stagger them so each one is separately visible, then zoom in and count.
- Ask for signs, screens and paper without text, and add real text in the edit.
- Name the camera position, eye height, lens and which way people face. Vague angles give stretched buildings and drivers sitting sideways.
- Generate what others depend on first.

## Animation

What worked: Fal `kling/v4.5-preview/image-to-video`, 1080p, 3 seconds or more, about $0.25 a second. A 480p draft costs about $0.07 a second, and `kling/v4.5-preview/draft-to-video` turns the one you like into the full-quality clip, at the full price, within 14 days. As a guide, a 1:20 film with about 27 shots cost roughly $40 for the first full cut and $59 after six rounds of changes.

- In the prompt, call the start frame `@image_1` and the end frame `@image_2`.
- Give a start frame, and an end frame too whenever something has to arrive somewhere: across a room, onto a table, down to a landing. Without one, movement tends to loop on the spot. The same goes for a head turn or a change of expression: get the face right in both stills first.
- When a shot moves closer on the same moment, start it from the last frame of the shot before, cropped and sharpened, so pose and eyes carry over.
- For a big change, such as centuries passing, make two clips that meet at a still in the middle.
- Describe one action per clip in plain order, say what the camera does, and say what stays still.
- Ask for a clip slightly longer than its slot, and use the best part.
- When a clip fails twice, change the still or simplify the action. A third roll of the same prompt rarely helps.
- When a movement is new, such as a gait or a flight, settle its style and speed on one clip before making the rest.
- Ignore any sound the video model makes. All sound is made separately.
- Small speed changes in the edit (about 0.8 to 1.25) look natural. Slowing further shows, so animate it again.

## Compositing

Some things are better built in the edit than generated: screens, logos, text, and one long movement with a changing background.

- For a subject travelling through several places, animate the subject once as a loop on a plain background, cut it out, and slide the backgrounds behind it. Then the movement never restarts. Track one point frame by frame where the loop closes, as small kicks hide there.
- Do joins between backgrounds completely outside the frame, and ease in and out of each move.
- For things switching on, make a "before" and "after" version of the same still and reveal one through the other.
- Draw text and logos as HTML or vector from the real files, at final size.
- For the ending, start from the last frame of the film and let the message grow out of it.

## Voice

- Record the whole script in one take. Joined takes change in tone. Short directions in brackets shape the performance on models that support them, for example [quietly, an old man telling a story by the fire, unhurried and flowing], with a new one where the mood changes.
- Get word timings from a transcription and save them as `{"words":[{"text","start","end"}]}`.
- `voice.py show words.json` lists the pauses. `voice.py retime take.wav words.json out.wav --speed .9 0-27=1 --pause 8=.6` slows the read by 10%, keeps words 0 to 27 as recorded, and sets one pause. Work from the original take each time.
- Pauses grow once there are pictures. In one narrated film, about 0.5 s between sentences and 1 s between sections sounded right alone. The finished film needed 0.7 to 1.1 s, 1.4 s before the punchline, and 1.5 to 2 s between places in a list that each had something to see.
- `eleven_v4` is a good default for both narrators and characters. It has no speed setting, so pace it with directions such as [slowly] and [pause], then fine-tune with `voice.py`. Lower stability (about 0.4) gives a livelier read.

## Dialogue and lip sync

- Direct a voice towards ordinary speech: "casual, matter-of-fact, natural speaking pitch". Words like "booming" or "commanding" make it shout. Keep directions short, as long ones can get read aloud.
- Write a longer, casual reply with the line inside it and a pause on each side, record that, and cut the line out.
- To offer voices, make one video of the same shot with each voice in turn, numbered, with the lips matched.
- Transcribe with a separate tool, such as `fal-ai/elevenlabs/speech-to-text` on Fal. The transcript the ElevenLabs connector returns with its own take can simply repeat the script.
- For lip sync, `fal-ai/sync-lipsync/v3` worked at about $8 a minute. Send a square crop of the face, with the line placed in silence as long as the shot, and paste the result back. If the mouth was already moving in the clip, paste the whole lower face, chin included, or the two movements fight.
- Cut to a closer shot when someone speaks. Zooming in on them while they talk looked odd.

## Music and effects

- Describe music by era, instruments, tempo and mood, and make the options differ in kind, such as big band, small jazz trio or orchestra.
- Let the music react to the story: thin out for a quiet beat, stop just before a punchline, come back after it.
- Record effects one at a time, close and dry. Two or three well-chosen sounds in a shot are enough.
- `film.py mix` sets levels: about -14 LUFS overall, with music lowered under the voice. For the music options, run it once per track with everything else the same.

## The project file

`film.json` drives the storyboard, slideshow and final film. Paths are relative to it, times are in seconds.

```json
{"length": 42.0, "size": [1920, 1080], "fps": 24, "font": "Poppins:semibold",
 "voice": {"file": "voice.wav", "words": "voice.words.json", "at": 0.4},
 "shots": [
  {"id": 1, "at": 0, "src": "clips/01.mp4", "in": 0.3, "speed": 1.0,
   "still": "stills/01.png", "line": "Narration under this frame", "note": "What moves"}],
 "subtitles": [{"text": "It's 2026,", "words": 3}, {"text": "and here we go.", "x": 0}],
 "music": [{"file": "music.mp3", "at": 0, "end": 38.5, "fade_out": 0.8, "db": 0}],
 "music_levels": [[0, 0], [20, -5], [24, 0]],
 "sounds": [{"file": "sfx/door.mp3", "at": 12.4, "db": -26},
            {"file": "sfx/wind.mp3", "at": 0, "len": 8, "loop": true, "db": -34}]}
```

- When several people speak, `voice` is a list with one entry per line: `[{"file": "a.wav", "at": 6.1}, {"file": "b.wav", "at": 10.3, "db": -2}]`. All are brought to the same loudness, `db` makes one louder or softer, and `words` is only needed for subtitles. Without speech, leave `voice` out.
- A shot runs until the next one starts. `src` can be a still, so the same file makes the slideshow first and the film later.
- Text on screen without a voice needs its own times: `{"text": "Three years later", "at": 4.0, "end": 6.5}`. Such lines can be mixed with spoken ones.
- Subtitle timing comes from the spoken words. Set `words` when the written and spoken forms differ ("2026" is spoken as two words, "twenty twenty-six"). `x` moves a line sideways, off a face or the action.
- `vf` on a shot adds any ffmpeg filter, such as a grade or crop. For vertical video, set `size` to `[1080, 1920]` and make the stills that shape.
- Scenes with more complex compositing are rendered as their own clip and used as a `src`.
- Only changed shots are encoded again. For a sound-only change, run `mix` and `join`.

## Checks

- `strip.py out.jpg clip.mp4 -n 16` shows a clip as frames. Six frames miss things; use 12 to 24, and `--crop` to zoom in on hands, faces, counts and frame edges.
- `film.py cuts film.json out.mp4 cuts` shows four frames for every cut, two before and two after. Compare each person across the middle: who is there, where, which face, head and eyes, and whether they are still moving.
- For a flicker or jump, look at every frame around it. `film.py check` lists sudden changes away from cuts, along with black, frozen and loudness problems. Some of what it lists will be intentional.
- Transcribe the final mix and compare it with the script. It shows whether every word can be heard.
- Look at the subtitles over the busiest shots.

## Upscaling to 4K

- Upscale the approved cut without its text: run `film.py cut` on a copy of `film.json` with `subtitles` taken out. Then make a second project file with `size` `[3840, 2160]`, the upscaled film as its only shot, and the same `voice` and `subtitles`, and run `cut` and `join` with the sound mix you already have. Draw logos again at 4K from the real files.
- What worked: Topaz Starlight Precise 2.6 (`topaz/upscale/video/generative`), softness 3, factor 2, about $0.26 a second at 24 or 30 fps and up to 20 minutes. Set `model` yourself, as the default is a different one. Blend it 75/25 with a plain enlargement of the same cut so faces stay closer to the original: `ffmpeg -i upscaled.mp4 -i cut.mp4 -filter_complex "[0:v]format=yuv420p[a];[1:v]scale=3840:2160:flags=lanczos,format=yuv420p[b];[a][b]blend=all_mode=normal:all_opacity=0.75" -c:v libx264 -crf 14 film-4k.mp4`.
- It invents small details, and has turned hair into a cap, so compare every shot with the original afterwards.
