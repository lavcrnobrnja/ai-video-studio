# AI Video Studio

![AI Video Studio](Claude-Video-Studio.jpeg)

A skill that teaches Claude to make a short film with you, from first idea to finished video with voices, music and sound. Fal.ai makes the pictures and moving shots, ElevenLabs makes the audio, and Claude directs, edits and checks the work.

It works in five steps, and you approve each one before the next starts: **concept, script, storyboard, voice, build**. Ideas and scripts cost nothing to change, and moving shots are the expensive part, so the film is settled before the real money is spent.

It handles narrated films, characters who talk, and films with only pictures, text and music.

## What you need

- Claude, with code execution turned on, or Claude Code
- A [Fal.ai](https://fal.ai) account and an [ElevenLabs](https://elevenlabs.io) account, both with credit. You pay them directly for what you generate.

As a guide, an 80-second film with about 27 shots cost roughly $40 for the first full cut and $59 after six rounds of changes (December 2026 prices). Claude gives you an estimate before each paid stage and asks before going over it.

## Install

**Claude (web or desktop):** download `ai-video-studio.zip` from the [latest release](../../releases/latest) and upload it as it is. Don't use GitHub's green Code button for this, because its zip has a different folder name and the upload can fail. Depending on your version of the app, that is under Plugins > Add > Upload plugin, or under Customize > Skills > + > Create skill > Upload a skill.

**Claude Code:** unzip the same file and put the `ai-video-studio` folder in `~/.claude/skills/`. You also need Python, ffmpeg and fontconfig, plus `pip install opencv-python-headless pillow soundfile pyloudnorm` in a virtual environment.

## Set up once

1. **Connect Fal and ElevenLabs.** In Claude, open Connectors, choose Add custom connector, paste each address and sign in. You don't need API keys.
   - Fal: `https://mcp.fal.ai/mcp-relay`
   - ElevenLabs: `https://api.elevenlabs.io/v1/mcp`

   In Claude Code, run these, then `/mcp` to sign in:

   ```
   claude mcp add --transport http --scope user fal https://mcp.fal.ai/mcp-relay
   claude mcp add --transport http --scope user elevenlabs https://api.elevenlabs.io/v1/mcp
   ```

2. **Let Claude download the files (not needed in Claude Code on your computer).** In Settings > Capabilities, turn on network access and allow `v3b.fal.media` and `elevenlabsusercontent.com`. On a Team or Enterprise plan, an owner does this.

## Use it

Start a chat and say what you want, for example:

> I have an idea for a video: a lighthouse keeper who is afraid of the dark. About 40 seconds, for YouTube.

You can also bring a finished script or storyboard and start from there. Give notes in plain words, such as "a little slower" or "she looks too angry".

## What's inside

- `SKILL.md`: the process, what to look for in every shot, and how to handle notes
- `references/craft.md`: models, prompting, lip sync, sound, upscaling and settings
- `scripts/film.py`: builds the storyboard, slideshow, final cut and sound mix, and checks the result
- `scripts/voice.py`: changes the pacing of a voice recording without recording it again
- `scripts/strip.py`: lays a clip out as still frames, so Claude can check the movement

Models and prices change quickly. The skill tells Claude to look for newer ones, and you can ask it to add your own lessons as you go.

## License

MIT. See `LICENSE`.
