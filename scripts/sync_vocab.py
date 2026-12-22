"""Preview Learnup's English system vocabulary sync. Use --apply to commit.

Requires psycopg 3 and python-dotenv. Set DATABASE_URL in the environment or
.env, or use libpq's PG* settings and ~/.pgpass. Existing word IDs, audio,
lesson links, user entries, and additional database-only senses are preserved.
"""

import argparse
from collections import Counter, defaultdict
import os
from pathlib import Path
import sys

if __package__:
    from .translate_vocab import LEVELS, load_completed, load_vocabulary
else:
    from translate_vocab import LEVELS, load_completed, load_vocabulary


ROOT = Path(__file__).resolve().parents[1]
# Keep these persisted IDs in sync with Learnup.Domain's VocabType.
TYPES = {
    "noun": 1, "verb": 2, "adjective": 3, "adverb": 4,
    "pronoun": 5, "determiner": 6, "article": 7, "preposition": 8,
    "conjunction": 9, "interjection": 10, "auxiliary verb": 11,
    "modal verb": 12, "numeral": 13, "particle": 14, "phrasal verb": 15,
    "phrase": 16, "proper noun": 17,
}


def read_entries():
    vocabulary = load_vocabulary(ROOT / "vocabs/a1-c1.csv")
    entries = load_completed(ROOT / "vocabs/a1-c1-translated.csv", vocabulary)
    if len(entries) != len(vocabulary):
        raise ValueError("Incomplete translated vocabulary.")
    result = {}
    for (word, level), entry in entries.items():
        if word in result:
            raise ValueError(f"Multiple levels for {word!r}.")
        senses = []
        for sense in entry["senses"]:
            pos = sense["part_of_speech"]
            senses.append((sense["translation_fa"], sense["definition_en"], sense["example_en"],
                           sense["example_fa"], TYPES[pos]))
        summary = "، ".join(dict.fromkeys(t.strip() for s in senses for t in s[0].split("،") if t.strip()))
        result[word] = (LEVELS.index(level) + 1, summary, senses)
    return result


def plan(db, entries):
    # Only match by folded spelling where unambiguous. 'it' and 'IT' are distinct.
    spellings = Counter(w.casefold() for w in entries)
    words = defaultdict(list)
    for row in db.execute('''
        SELECT "Word", "Id", "Level", "Translation", "Status" FROM "Vocab"
        WHERE "LanguageId" = 1 AND "Source" = 0
    '''):
        words[row[0].casefold()].append(row)
    senses = defaultdict(list)
    for vocab_id, sense_id, *fields in db.execute('''
        SELECT s."VocabId", s."Id", s."Translation", s."Description", s."Example",
               s."ExampleTranslation", s."Type"
        FROM "VocabSense" s JOIN "Vocab" v ON s."VocabId" = v."Id"
        WHERE v."LanguageId" = 1 AND v."Source" = 0 ORDER BY s."Id"
    '''):
        senses[vocab_id].append((sense_id, tuple(fields)))

    new_words, updated_words, new_senses, updated_senses = [], [], [], []
    extras = 0
    for word, (level, translation, expected) in entries.items():
        key = word.casefold()
        candidates = words[key]
        if spellings[key] > 1:
            candidates = [r for r in candidates if r[0] == word]
        if len(candidates) > 1:
            raise ValueError(f"Multiple system records for {word!r}.")
        if not candidates:
            new_words.append((word, level, translation))
            continue
        _, vocab_id, old_level, old_translation, status = candidates[0]
        if (old_level, old_translation, status & 1) != (level, translation, 1):
            updated_words.append((level, translation, vocab_id))
        # VocabSense has no source sense number. Keep matching examples on their
        # original IDs even if a new sense has been inserted ahead of them.
        available = dict(senses[vocab_id])
        unmatched = []
        for fields in expected:
            match = next((i for i, old in available.items() if old == fields), None)
            if match is not None:
                del available[match]
            else:
                unmatched.append(fields)
        for fields in unmatched:
            match = next((i for i, old in available.items() if old[2] == fields[2]), None)
            if match is None:
                match = next(iter(available), None)
            if match is None:
                new_senses.append((*fields, vocab_id))
            else:
                del available[match]
                updated_senses.append((*fields, match))
        extras += len(available)
    return new_words, updated_words, new_senses, updated_senses, extras


def sync(db, entries, apply):
    db.execute("SET LOCAL lock_timeout = '5s'")
    if apply:
        db.execute('LOCK TABLE "Vocab", "VocabSense" IN SHARE ROW EXCLUSIVE MODE')
    new, updates, additions, changes, extras = plan(db, entries)
    print(f"Words: {len(new)} new, {len(updates)} changed. "
          f"Senses: {len(additions) + sum(len(entries[w][2]) for w, _, _ in new)} new, "
          f"{len(changes)} changed, {extras} extra preserved.")
    if not apply:
        return
    with db.cursor() as cur:
        if new:
            cur.executemany('''
                INSERT INTO "Vocab" ("Word", "Level", "Translation", "LanguageId", "Source", "Status")
                VALUES (%s, %s, %s, 1, 0, 1)
            ''', new)
            # Resolve the server-generated IDs for new words before inserting senses.
            missing, updates, additions, changes, _ = plan(db, entries)
            if missing:
                raise ValueError("Could not resolve inserted vocabulary.")
        cur.executemany('''
            UPDATE "Vocab" SET "Level"=%s, "Translation"=%s, "Status"="Status" | 1
            WHERE "Id"=%s AND "LanguageId"=1 AND "Source"=0
        ''', updates)
        cur.executemany('''
            UPDATE "VocabSense" SET "Translation"=%s, "Description"=%s, "Example"=%s,
                "ExampleTranslation"=%s, "Type"=%s WHERE "Id"=%s
        ''', changes)
        cur.executemany('''
            INSERT INTO "VocabSense" ("Translation","Description","Example","ExampleTranslation","Type","VocabId")
            VALUES (%s,%s,%s,%s,%s,%s)
        ''', additions)
    if any(plan(db, entries)[:4]):
        raise ValueError("Verification failed. Rolling back.")


def main():
    import psycopg
    from dotenv import load_dotenv

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Commit verified changes.")
    args = parser.parse_args()
    try:
        load_dotenv(ROOT / ".env")
        entries = read_entries()
        with psycopg.connect(os.getenv("DATABASE_URL", ""), connect_timeout=10) as db:
            db.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
            db.read_only = not args.apply
            print(f"Database {db.info.dbname} on {db.info.host}")
            sync(db, entries, args.apply)
    except (OSError, ValueError, psycopg.Error) as exc:
        sys.exit(f"Vocabulary sync failed: {exc}")
    print("Verified and committed." if args.apply else "Preview only. No changes written.")


if __name__ == "__main__":
    main()
