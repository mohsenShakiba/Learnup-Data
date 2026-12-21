# Lesson audio with ElevenLabs

Run the [generator](../scripts/generate_audio.py) from the project root. Use
ElevenLabs exclusively for course audio. If the API is unavailable, keep any
existing recording and report the error.

## Set up

If the project already has `.venv-audio`, use that environment. Otherwise,
create it with Python 3.12 and install the audio processing tools.

```sh
python3.12 -m venv .venv-audio
.venv-audio/bin/python -m pip install -r scripts/requirements-audio.txt
```

Set `ELEVENLABS_API_KEY` in the environment or put the key on one line in
`~/.elevenlabs-api-key`. Keep credentials outside the repository.

## Generate a lesson

```sh
.venv-audio/bin/python scripts/generate_audio.py --level a1 --lessons 1-5
```

Use `--lessons 1` for a single lesson or `--lessons 1,4` for selected lessons.
The script accepts both `1.txt` and `01_meeting_someone_new.txt` and stops
if two files share an ID. Add `--dry-run` to check file selection without
generating audio. The script skips unchanged lessons.

Each generation sends only the English dialogue, voice IDs and synthesis
settings to the [ElevenLabs dialogue API](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps).
Each new take uses one request and can consume paid credits. To change the cast,
edit `CAST` and `VOICES` in the script. Keep Sam's voice consistent across
lessons 1 and 4.

The original audio and timing data are cached in `audio/.elevenlabs/` and
excluded from Git. The cache is keyed by the English lines, voices, model,
and sample rate. The approved lesson 1 take includes its hand-timed pauses.
Keep the cache to reproduce those recordings. A different `--output`
directory has its own cache.

- Use `--reprocess` to rebuild from the cache offline. A missing take stops
  the run before any API request.
- Use `--force` to request a new paid take and replace the cached one.

## Review the recording

Each lesson has its own folder, such as `audio/a1/1/`. Play `conversation.mp3`
for the whole dialogue or `01.mp3`, `02.mp3`, and so on for individual turns.
The `turns` array in `metadata.json` stores each speaker, voice ID, English
text, clip filename, and start and end times in milliseconds in the full
recording. The generator uses 90% speaking speed with pitch preserved.
It looks for quiet intervals near sentence and speaker boundaries. It aims
for about 460 ms between sentences within a turn, 920 ms between speakers,
and 1,040 ms after a question directed to the other speaker. It leaves
connected phrases intact when there is no clean place to pause.

Listen for clear names, questions, contractions, and complete word endings.
