# Lesson audio with ElevenLabs

Use ElevenLabs exclusively. If unavailable, keep existing recordings and report the error. Run commands from the project root.

## Set up

Reuse `.venv-audio` or create it with Python 3.12. Install missing dependencies, including psycopg for publishing.

```sh
python3.12 -m venv .venv-audio
.venv-audio/bin/python -m pip install -r scripts/requirements-audio.txt
```

Keep credentials outside the repository. Set `ELEVENLABS_API_KEY` or store the key on one line in `~/.elevenlabs-api-key`.

## Generate a lesson

Check [speaker assignments](characters.md). Lessons with `Core Vocabs:` require a final `Speakers:` line naming two distinct characters. Legacy lessons without either line default to A=Sam and B=Sara.

```sh
.venv-audio/bin/python scripts/generate_audio.py --level a1 --lessons 1-5 --dry-run
```

Preview file selection and voices for free. Remove `--dry-run` to generate. The [generator](../scripts/generate_audio.py) accepts single IDs, ranges and combinations like `1,3-5`. It recognizes `1.txt` and `01_title.txt`, rejects duplicate IDs and skips unchanged lessons.

**Each new take can cost credits.** One [ElevenLabs request](https://elevenlabs.io/docs/api-reference/text-to-dialogue/convert-with-timestamps) sends only English dialogue, voice IDs and synthesis settings.

Keep the Git-ignored `audio/.elevenlabs/` cache for approved audio, timing and hand-timed pauses. English lines, voices, model and sample rate identify a take. Each `--output` directory has its own cache.

- `--reprocess` rebuilds offline. A missing take stops the run without an API request.
- `--force` orders a new paid take and replaces the cached one.

## Review the recording

In `audio/<level>/<lesson>/`, play `conversation.mp3` and numbered turns (`01.mp3`, `02.mp3`, …). Check names, questions, contractions and word endings. In `metadata.json`, the `turns` array records speaker, voice ID, English text, filename and start/end milliseconds in the full recording.

Speed is 90% with pitch preserved. At quiet boundaries, target 460 ms between sentences, 920 ms between speakers and 1,040 ms after a question to the other speaker. Keep connected phrases intact when no clean pause exists.

## Publish existing recordings to LearnUp

Lessons must already exist. Use the deployment and pinned host keys in `~/.ssh/learnup-test/` and the `learnup_remote` login in `~/.pgpass`. Use the same ID syntax as generation.

```sh
./deploy-audio a1 1-5 --dry-run
./deploy-audio a1 1-5
```

The preview validates files and metadata, matches voice IDs to the local cast and compares ordered English turns and speakers with PostgreSQL.

Publishing uses existing MP3s without credits. The [receiver](../scripts/receive_audio.py) compares SHA-256 checksums, requests only missing or changed files, verifies uploads before replacement and installs `metadata.json` last. Only full and numbered MP3s and metadata transfer. Once installed checksums match, deployment sets `VoiceId` to the folder (e.g. `audio/a1/1`) and marks the conversation voiced. Retry safely after interruptions. No restart is needed.

### Test server configuration

- In `/etc/learnup/compose.yaml`, keep the API mounts `/srv/learnup/audio:/files/audio:ro` and writable `/opt/learnup/files:/files`. The host audio directory belongs to `learnup-api`.
- Keep the root-owned receiver executable at `/usr/local/lib/learnup/receive-audio`. Preserve the forced SSH dispatcher `/usr/local/lib/learnup/receive` for the exact command `audio` on the API account only.
- Check `/rest/Mobile/Files/audio/a1/1/metadata.json` through the LearnUp tunnel. The player uses its turn boundaries for full-track playback and skipping. Tapping a line plays its numbered clip.
