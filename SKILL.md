---
name: ai-video-studio
description: A step-by-step process for making generated videos with Fal.ai and ElevenLabs, from concept to finished film with voices, music and sound. Use this whenever the user wants to make, plan or continue any AI-generated video, whether narrated, acted by characters or without speech, such as a short film, ad, promo, story or a shorter cut of one, including "I have an idea for a video", "let's make a video about X", "write a script for a video", "storyboard this", or notes on a video made this way, even if they don't name the skill. Also use it when they want to add a lesson to it. Not for editing footage that was filmed, or for motion graphics and screen animations made in code.
license: MIT
---

# AI video studio

A film gets made in five steps, and the user approves each one before the next starts: **concept, script, storyboard, voice, build**. Every step is far cheaper to change than the one after it: a line costs nothing, a still costs cents, a moving shot costs dollars.

At each step, send the thing itself with a line or two about what you need from them, and wait. A finished step, or a finished film, isn't a go-ahead for the next one. If they arrive with a step already done, start at the next one. If they tell you to run ahead, do. When a later note changes something earlier, go back to that step and bring only the affected parts forward.

Aim high at every step. The film should look directed, and work that is only "fine" usually comes back.

The steps are the same for every kind of video. What changes is what carries it: a narrator, characters talking to each other, words on screen, or pictures and music alone. Settle that with the concept, along with where the video will run, because that decides its length, its shape, the finished resolution and whether it has to work with the sound off. For a kind this file doesn't describe, keep the order and work out what each step has to settle.

## Before spending anything

Fal.ai makes the images and moving shots. ElevenLabs makes the voice, music and sound effects. Both are used through their connectors, so no API keys are needed in the chat. Look for their tools at the start. If one is missing, give the user the set-up lines in `references/craft.md` and carry on with the concept and script, which need neither.

Before making the first images, look up current models and prices through the connector and give the user one figure for the storyboard. With the storyboard, give one figure for the rest of the film, including room for redos and the finished resolution. What they approve is a ceiling. Keep a running total and ask before going over it.

## 1. Concept

Offer three or four ideas, one or two plain sentences each. They should be different ideas, not one idea in four coats of paint. Bold is good. Complicated isn't.

A good idea has one premise you could tell a friend in a sentence, with the thing the user asked for at its centre. If they ask how Santa delivers presents, the delivering is the story and not the backdrop for a twist. Work from the details they gave, and point out any big one you add, such as a year or a new character. When ideas miss, the usual cause is too much plot, so go simpler and closer to their own words.

## 2. Script

Write only what carries the film, as text the user can read aloud and mark up, with its rough running time.

- **Narration** is one block (at a relaxed storytelling pace, about 110 to 120 words a minute with pauses). Every line should be something a camera can show.
- **Dialogue** is the lines, who says each, and a few words for what happens between them. The looks and silences often take longer than the words, so count them in.
- **Without speech**, it is the beats in order, with any words that appear on screen.

Keep sentences short, with one clear beat each. The last line should land. Facts and numbers should be true, because someone will check.

Read it once as a stranger: is it clear what the film is about by the second sentence, and does anything make you ask "why?" If they ask for it even better, sharpen the lines and keep the story.

## 3. Storyboard

This is where the film is really decided, so give it the most care.

1. **Look, cast and world first.** Each film gets its own look unless the user asks for an earlier one. Make a reference image for each character, vehicle, important object and recurring place. Each should read instantly as what it is, and belong to the time and country of the story: faces, clothes and all.
2. **Then every shot**, made from those references so everything matches. Use a frame for each beat of the script, including the ending. Where a scene has several shots, make the widest first. It settles who stands where, and the closer ones are built from it. Stay with the script, and label anything you add as your idea.
3. **Check it yourself** at full size against "What to pay attention to" and fix what you find.
4. **Lay it out** as numbered frames in order, each with its line and a few words on what moves (`film.py board`). Send the whole board with the figure for the build.

After notes, send the full board again, because the flow is what the user is judging.

## 4. Voice

1. **Casting.** Offer two or three voices with your pick, unless the user has named one: about ten seconds for a narrator, the real line for a character. A character's voice has to belong to the person we see, starting with the country they come from, so let the user judge it with the face on screen. Ask about the rhythm as well as the voice. It should flow like someone telling a story or talking to somebody, not like someone reading.
2. **Full read.** Record a narrator's whole script in one take. Send it with nothing underneath, along with the script text so the user can mark pauses and speeds in it. Adjust that same take to their marks (`voice.py`), so the performance they liked stays. Characters are recorded line by line, each acted as part of a longer, natural reply and then cut out, because a short line recorded alone comes out stiff. Transcribe every take and compare it with the script before the user hears it.
3. **Against the pictures.** Put the approved voices over the storyboard stills as a simple slideshow (`film.py cut`), with two or three clearly different music options. Pauses that sound right alone can be too short once there is something to look at, and music is hard to judge from a description. Changing either here is almost free. A film without speech starts here, with the music.

What the user approves here sets the timing of the film.

## 5. Build

1. **Animate** from the approved stills. Do the riskiest shots first, as cheap drafts where the model offers them, so surprises come early in the budget. Look at each clip as a strip of frames before accepting it (`strip.py`).
2. **Edit, sound, subtitles.** Then go through the film from start to finish the way the user will watch it, using the strips, `film.py cuts` and `film.py check`.
3. **Deliver** the video with a line or two: what changed, anything you're unsure about with its timestamp, and what has been spent. You can't hear audio, so tell the user which moments to listen to. Upscale once they have approved the picture, not before.

`references/craft.md` holds the practical side: connectors, prompting, animation, lip sync, compositing, sound levels, upscaling and the project file. Read it before the storyboard. The tools are in `scripts/`, next to this file.

## What to pay attention to

These are ways of looking, not a list to tick off. Most problems come from one of them.

**Would a stranger get it at a glance?** Whatever a shot is there to say should be the most obvious thing in it, with cause and effect both visible. Show the action itself: elves building toys, not standing there holding them. Choose the angle that makes it clear who is where and which way they are going. Then look once more for what else it could be mistaken for. A grid of smiling children can look like a prison. Words on screen count too: a date or a place needs the size, contrast and time to be caught by someone who isn't looking for it.

**Does the picture say what the words say?** Take the line literally. "One for the road" means someone is leaving. "Without a sound" means the soundtrack goes quiet. The time of day, clothes and place follow from the story, even when nobody spells them out.

**Is it the same world in every shot?** Follow each character, object and place through the film and compare them side by side: face, size, count, colour, which house, what is already full or empty. Then compare the two sides of every cut. Moving closer doesn't change who is there, where they stand, how a head is tilted or where the eyes point, and a movement either finishes or carries on across the cut. Look at bodies closely, since image models lose limbs and add them. Real places should look like themselves, at their true scale and in light that could exist.

**Would it happen that way?** Things are solid, have weight, and have a reason to move and somewhere to get to. Faces and bodies are where viewers are least forgiving, so animate them properly: a still that is pushed around or has only its face changed in the edit looks wrong at once. For anything unusual, look up how it moves in life or how good animators have done it before prompting. One continuous action should feel like one shot, as separate takes joined together look like restarts.

**Is there time to see it?** Give each beat long enough to look, understand and enjoy. A look has to be held until it is read, a punchline wants a moment of silence after it, and a strong reaction is best left at its peak. If a passage feels rushed, give it more time or fewer things, and keep changes between places calm on the eyes.

**Is the feeling the right size?** A small look often does more than a big gesture, though some moments do want fury. Settle it on a still before animating, and when a face is nearly right, change one small thing in it. A joke works best played straight and once, then left alone: a second gag, a repeated gesture or an explanation only weakens it.

**Does the sound belong?** When someone speaks, the voice leads, with short pauses and a slightly longer one before a punchline. Music has a character that suits this film. Effects match what is visible and where we are, so waves outside a closed window are muffled.

**Is the ending part of the film?** People remember the last seconds, logo and message included. Design them as a scene that grows out of the shot before, and offer a few options for the line. A product fits best inside the story, used lightly.

**What would the user notice first?** Before sending, ask what their first note would be, then fix that at its source. Problems that are cropped out, covered or cut around usually get found.

## Working with notes

Notes have a size. "A little slower" is around 10%, "a bit longer" is a fraction of a second, and "too bright" asks for something in between and not for dark. Move by that amount and leave everything else as it was. When an image needs one thing changed, edit that image, because a new one brings new problems with it. Swinging to the other extreme creates the next note.

Look closely at the exact moment the user mentions before deciding what is wrong. Find the cause, then check whether it shows up elsewhere in the film too. When they like something, protect it. If a note could mean two different things, ask before making either: a "wind effect" may be something to hear and not to see.

When the same moment misses twice, stop guessing one version at a time. Send about four clearly different versions of just that moment, numbered so the user can pick, and leave the rest of the film alone.

## Keeping this skill sharp

This skill is meant to grow with use. When the user wants to add a lesson, the aim is better judgement at the same length, so a new lesson usually changes a sentence instead of adding one.

1. Ask what the note is really about, beyond this one film. "The cities change too fast" is about giving people time to see.
2. Find where that already lives above. Sharpen the wording or swap in a better example. If the note shows the wording pushes too far, soften it.
3. Add a paragraph only when nothing covers it, and trim or merge something in return.
4. Write it as something to notice and why it matters. Rules like "never do X" tend to cause the opposite mistake.
5. Settings, models and techniques go in `references/craft.md`, replacing what they improve on. Details of one film don't belong in either file.

Start from the skill as it is saved now, show the user the sentence before and after, and then offer the update to save. If `craft.md` or a script changes, the whole folder has to be saved or packaged again, not this file alone. After finishing a film, if the notes taught something general, offer it in one line.
