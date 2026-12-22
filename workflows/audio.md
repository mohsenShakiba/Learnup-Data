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
if two files share an ID. Add `--dry-run` to check file selection and A/B
assignments without generating audio. The script skips unchanged lessons.

Follow [Characters and voices](characters.md) before recording. The generator
reads the final `Speakers:` line in each lesson, such as `Speakers: A=Mia, B=Sam`
in [A1/4](../lessons/a1/4.txt). Lessons with `Core Vocabs:` require two distinct
characters. Older lessons without either line retain the Sam and Sara voices.

Each generation sends only the English dialogue, voice IDs and synthesis
settings to the [ElevenLabs dialogue API](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps).
Each new take uses one request and can consume paid credits.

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

## Publish existing recordings to Learnup

Run these commands from the Language project. The audio environment needs the
dependencies in `scripts/requirements-audio.txt`, including psycopg. The command
uses the existing Learnup API deployment key and pinned host key in
`~/.ssh/learnup-test/` and the `learnup_remote` login in `~/.pgpass`.

```sh
.venv-audio/bin/python -m pip install -r scripts/requirements-audio.txt
./deploy-audio a1 1-5 --dry-run
./deploy-audio a1 1-5
```

The dry run checks the recording’s voice IDs against the local cast, verifies
the files and metadata, and checks the ordered English turns and speakers in
PostgreSQL. Use `1` for a single lesson or
`1,3-5` for a selection. Each lesson must already exist in the course.
Publishing uses existing MP3s and consumes no ElevenLabs credits.

The receiver compares SHA-256 checksums and requests only changed or missing
files. It verifies the upload before replacing files and publishes
`metadata.json` last. Only the full MP3, the numbered MP3s and the metadata
are included. The generator cache stays local. Once the receiver confirms the
installed checksums, the command sets the conversation's `VoiceId` to its
folder (for example `audio/a1/1`) and sets the voiced flag. Repeating the
command after an interruption is safe. Audio updates need no application restart.

### Test server configuration

The API service in `/etc/learnup/compose.yaml` mounts
`/srv/learnup/audio:/files/audio:ro` alongside the existing writable
`/opt/learnup/files:/files` mount. The host audio directory belongs to
`learnup-api`. The root-owned executable `/usr/local/lib/learnup/receive-audio`
is a copy of [the receiver](../scripts/receive_audio.py). The existing forced
SSH command `/usr/local/lib/learnup/receive` dispatches the exact command
`audio` to this executable for the API account only. Keep that dispatch when
updating the server's release scripts.

The player reads `metadata.json` for turn boundaries in milliseconds.
Play and skip use `conversation.mp3`. Tapping a line plays its numbered clip.
A deployed file can be checked through the Learnup tunnel at
`/rest/Mobile/Files/audio/a1/1/metadata.json`.
