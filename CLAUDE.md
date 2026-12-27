# CLAUDE.md — victorbots-packs

Public, MIT-licensed bot packs for [VictorBots](https://github.com/Victorious93/VictorBots). A pack is **plain data only**: bot names, descriptions, instructions, optional PNG avatars, routine templates and writing styles. The [README](README.md) holds the full rules; this file is the short version for agents.

## Layout

- `index.json`: the catalogue, with the SHA-256 of each exact `pack.json` and of each avatar.
- `packs/<id>/pack.json`: one manifest per pack. The folder name must equal the pack `id`.
- `packs/<id>/*.png`: optional avatars named by the manifest.
- `scripts/validate.py`: the CI validator (Python standard library only), with tests in `scripts/test_validate.py`.
- `scripts/gen_avatars.py`: regenerates the official neon avatars deterministically (needs Pillow).

The pack format and schemas live in VictorBots (`docs/PACK_FORMAT.md`, `docs/pack.schema.json`, `docs/index.schema.json`). Change the format there first, then here.

## Hard rules

- No API keys, tokens, passwords, private keys, provider endpoints, model or policy settings, tools, commands or links to programs. A pack folder holds only `pack.json` and the PNGs it names.
- At most 8 bots per pack. Avatars: PNG, at most 256 KB and 512×512.
- `license` is an SPDX identifier; packs here use MIT.
- Every bot is a text-only helper that never claims something ran. Write pack text fresh; copy nothing from elsewhere.
- When a pack changes, bump its `version` in both `pack.json` and `index.json` (PR #2 used a patch bump for new avatars).

## Before a PR

```sh
python3 scripts/validate.py --update-digests   # after editing any pack.json or PNG
python3 scripts/validate.py
python3 -m unittest discover -s scripts
```

The **Validate packs** workflow runs the same checks on every PR.

*Victorious Framework*

## Standing documentation rule

Whenever you add a feature, add new code, or merge a PR that changes behavior in this repo, you MUST:

1. Update this repo's README to mirror the change, so a reader knows what the project does now.
2. Record the change for the Fleet Guide handbook (the offline fleet to-do manual maintained by the Fleet Guide bot), so the handbook stays current.

Shared fleet standard: [victorious-fleet CLAUDE.md](https://github.com/Victorious93/victorious-fleet/blob/main/CLAUDE.md) and [fleet-manifest ROADMAP.md](https://github.com/Victorious93/fleet-manifest/blob/main/ROADMAP.md).
