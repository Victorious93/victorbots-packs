<div align="center">

<img src="docs/assets/banner.png" alt="VictorBots Packs — Part of the Victorious Framework fleet" width="1280" />

# VictorBots Packs

**Public, MIT-licensed bot packs for VictorBots. Plain data, no code.**

Packs are plain data. They cannot run code or hold keys.

<p>
  <img src="https://img.shields.io/badge/License-MIT-FF2BD6?style=flat-square&labelColor=0B0F1A" alt="License: MIT" />
  <a href="https://github.com/Victorious93/victorbots-packs/actions/workflows/validate.yml"><img src="https://img.shields.io/github/actions/workflow/status/Victorious93/victorbots-packs/validate.yml?branch=main&style=flat-square&label=CI&labelColor=0B0F1A&color=00E5FF" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Packs-14%20official-00E5FF?style=flat-square&labelColor=0B0F1A" alt="Packs: 14 official" />
  <a href="https://victorious-framework.pages.dev"><img src="https://img.shields.io/badge/Fleet-Victorious_Framework-FF2BD6?style=flat-square&labelColor=0B0F1A" alt="Victorious Framework fleet" /></a>
</p>

</div>

## What it is

The pack store for [VictorBots](https://github.com/Victorious93/VictorBots). A pack is **plain data**: bot names, descriptions, instructions and optional images, routine templates and writing-style profiles. A pack cannot include API keys, provider endpoints, executable code, or anything that runs on a phone or a PC. Installing a pack does not grant tools or change the owner's policy. VictorBots shows the source repository and commit, and asks for confirmation, before anything is installed.

The pack format is specified in VictorBots: [`docs/PACK_FORMAT.md`](https://github.com/Victorious93/VictorBots/blob/main/docs/PACK_FORMAT.md), with schemas in [`docs/pack.schema.json`](https://github.com/Victorious93/VictorBots/blob/main/docs/pack.schema.json) and [`docs/index.schema.json`](https://github.com/Victorious93/VictorBots/blob/main/docs/index.schema.json).

## Layout

```
index.json                         # catalogue for this commit
packs/<pack-id>/pack.json          # one manifest per pack
packs/<pack-id>/*.png              # optional avatars named by the manifest
scripts/validate.py                # CI validator (Python standard library only)
LICENSE                            # MIT
```

`index.json` lists every installable pack in this revision, with a SHA-256 of the exact `pack.json` bytes. VictorBots is expected to pin an install to a full Git commit SHA and to refuse a pack whose digest does not match.

## Current packs

| Id | Version | What it is |
|---|---|---|
| `qa-auditor-starter` | 1.0.1 | The built-in VictorBots QA Auditor starter bot, shipped as a sample pack. |
| `fleet-droidcommand-coach` | 1.0.1 | Phrases clear, safe requests for DroidCommand AI; its Allow screen decides. |
| `fleet-victorfiles-organizer` | 1.0.1 | Plans folder clean-ups and archives that you carry out in VictorFiles. |
| `fleet-victorlinux-admin` | 1.0.1 | Explains VictorLinux PC admin steps; you read and run every command. |
| `fleet-shizukuv-explainer` | 1.0.1 | Explains what ADB-level access through ShizukuV can and cannot do, and the risks. |
| `fleet-release-notes` | 1.0.1 | Drafts release notes and checklists from a commit list you paste. Includes a weekly template, off until you apply it. |
| `fleet-readme-polisher` | 1.0.1 | Tidies a README you paste into a clear, complete structure. |
| `fleet-android-crash-triage` | 1.0.1 | Sorts a pasted crash log into evidence, hypotheses and next checks. |
| `fleet-pack-author` | 1.0.1 | Helps you write a valid `pack.json` for a new pack. |
| `privacy-security-review` | 1.0.0 | Defensive reviewers: Threat Model Reviewer, Permission Auditor (pasted Android manifests and permission lists) and Incident Checklist Drafter. Review and planning only; no exploit writing. |
| `study-deep-research` | 1.0.0 | Learning helpers: Socratic Tutor, Paper & Document Distiller and Flashcard & Quiz Builder. |
| `daily-planning-triage` | 1.0.0 | Planning helpers: Morning Brief Organizer, Decision Matrix Helper and Meeting Follow-up Extractor. Includes an optional weekday morning template, off until you apply and turn it on. |
| `writing-editorial-desk` | 1.0.0 | Editors for drafts you paste: Technical Editor, Plain-English Rewriter and Structure & Tone Editor. |
| `self-hosting-ops` | 1.0.0 | Text helpers for home servers: Service Troubleshooter (systemd and containers), Backup & Restore Planner and Shell Script Reviewer. |

Every bot here is a text-only helper. None of them can act on a phone or a PC, and none claims that something ran. All pack text was written for this repository; none is copied from elsewhere.

## Rules

* At most 8 bots per pack.
* Avatars are optional: PNG only, at most 256 KB and 512×512 pixels, listed in `index.json` with their SHA-256.
* Routine templates and writing styles are allowed. They do nothing until you apply them, and a routine made from a template starts off.
* `license` must be an SPDX open-source license identifier. VictorBots shows it on the install screen. Packs in this repository use MIT.
* No API keys, tokens, passwords, private keys, provider endpoints, model or policy settings, tools or commands, and no links to programs or archives.
* A pack folder holds only `pack.json` and the PNG avatars it names.
* Uninstalling a pack removes its unchanged bots. Bots you edited, and all chats, stay.

VictorBots can install packs from any public GitHub repository, pinned to a commit, and warns before installing from one that is not this store.

## Contributing

1. Add `packs/<id>/pack.json` (the folder name equals the pack `id`) and any avatar PNGs.
2. Add an entry to `index.json` with the same `id`, `name`, `version`, `description`, `author`, `license` and `minAppVersion`.
3. Fill in the digests: `python3 scripts/validate.py --update-digests`.
4. Check everything: `python3 scripts/validate.py` and `python3 -m unittest discover -s scripts`.
5. Open a pull request. The **Validate packs** check must pass, and a maintainer reviews the full text before merging.

VictorBots' *Publish as PR* button exports a `pack.json` and opens GitHub in your browser to do steps 1 and 5. You still add the index entry and digests (steps 2–3), or a maintainer does it in review.

Licence: MIT. See [LICENSE](LICENSE).

## Related

- [VictorBots](https://github.com/Victorious93/VictorBots) is the app that installs these packs.
- [Victorious Framework](https://victorious-framework.pages.dev): the fleet these bots are built for. Built by Victorious (Team Victorious).

## Security checks

`.github/workflows/security-scan.yml` scans for committed secrets (gitleaks, full git history) and known-vulnerable dependencies (osv-scanner, plus direct Gradle dependencies) on every pull request, on pushes to `main` and weekly. It is report-only: findings show as warnings and in the run summary, with secret values redacted, and never block a merge.
