# VictorBots packs

Public, MIT-licensed bot packs for [VictorBots](https://github.com/Victorious93/VictorBots).

A pack is **plain data**: bot names, descriptions, instructions and optional images, routine templates and writing-style profiles. A pack cannot include API keys, provider endpoints, executable code, or anything that runs on a phone or a PC. Installing a pack does not grant tools or change the owner's policy. VictorBots shows the source repository and commit, and asks for confirmation, before anything is added. Installed bots start in Approval mode, and any routine created from a template stays off until you switch it on.

The pack format is specified in VictorBots: [`docs/PACK_FORMAT.md`](https://github.com/Victorious93/VictorBots/blob/docs/pack-format/docs/PACK_FORMAT.md), with schemas in [`docs/pack.schema.json`](https://github.com/Victorious93/VictorBots/blob/docs/pack-format/docs/pack.schema.json) and [`docs/index.schema.json`](https://github.com/Victorious93/VictorBots/blob/docs/pack-format/docs/index.schema.json). (Those links point at the format draft branch until it is on `main`.)

## Layout

```
index.json                         # catalogue for this commit
packs/<pack-id>/pack.json          # one manifest per pack
LICENSE                            # MIT
```

`index.json` lists every installable pack in this revision, with a SHA-256 of the exact `pack.json` bytes. VictorBots is expected to pin an install to a full Git commit SHA and to refuse a pack whose digest does not match.

## Current packs

| Id | Version | What it is |
|---|---|---|
| `qa-auditor-starter` | 1.0.0 | The built-in VictorBots QA Auditor starter bot, shipped as a sample pack. |

## Contributing

Open a pull request that adds `packs/<id>/pack.json` and a matching entry in `index.json`. Do not include secrets, endpoints, executable files, or archives. The SPDX `license` field on the pack must be present; packs in this repository use MIT.

Licence: MIT. See [LICENSE](LICENSE).
