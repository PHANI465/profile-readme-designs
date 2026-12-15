# Filling in your profile

Everything on your profile comes from one file: [`profile.json`](../profile.json). Replace the placeholders, commit, and GitHub rebuilds your profile in about a minute.

## Pick a design

Set `"design"` to `chat`, `transit`, `trace`, `frontpage`, `starchart` or `pixel`. You can switch at any time.

## The fields

| Field | Used for |
| --- | --- |
| `name`, `nickname`, `role`, `location`, `status` | The top of every design. `status` is a short phrase such as "Open to data roles". |
| `pitch`, `now` | One sentence each: what you build, and what you're doing at the moment. |
| `about`, `closing` | Plain text on the page itself. Markdown works here. |
| `links` | Up to five buttons. The first one is highlighted and is also where the top picture leads. |
| `chat` | Two to four questions and answers for the Chat design. `source` is what backs the answer up. |
| `projects` | Up to six. `repo`, `start`, `end` and `tools` feed the Agent trace design. |
| `skills` | Exactly three groups. Common tools get their icon automatically, others show as text. |
| `credentials` | Up to five. `shape` is `cup`, `cap`, `gold`, `silver` or `cubes`. `mark` is the short text on the medal. |
| `transit` | Up to four lines with two or three stops. Use the same project names as in `projects` so the card colours match. |
| `frontpage` | Headline, story and briefs for the Front page design. |
| `pixel` | Skin, hair and jacket colours for your character. |

You only need to fill in `chat`, `transit`, `frontpage` or `pixel` if you use that design. Leave the others as they are.

## Pictures for your project cards

Each project has a `chart`. Choose the one that fits what you can prove:

| Type | Example |
| --- | --- |
| `dots` | `{ "type": "dots", "done": 80, "total": 100 }` up to 600 |
| `checks` | `{ "type": "checks", "rows": [["Accuracy", "0.94", "min 0.90"]] }` up to six rows |
| `bars` | `{ "type": "bars", "rows": [["before", 100, "100 ms"]] }` up to four rows |
| `steps` | `{ "type": "steps", "steps": ["input", "check", "output"] }` up to four |
| `tags` | `{ "type": "tags", "off": ["removed"], "on": ["kept"] }` |
| `hub` | `{ "type": "hub", "center": "core", "nodes": ["A", "B"] }` up to six nodes |

Please use real numbers. `fact` says what the picture shows, and `detail` says how you measured it.

## Build it on your own computer

You need Python 3.9 or newer and nothing else.

```bash
python3 scripts/build.py
```

## If something goes wrong

- **Nothing happened after a commit.** Open the Actions tab. If GitHub asks, enable workflows, then run "Build profile" by hand.
- **The build failed.** Open the failed run. The message names the missing field, or the line in `profile.json` with a typo.
- **The activity chart says "Sample data".** The first successful run replaces it with your public contributions.
- **The page looks old.** GitHub caches images for a few minutes.
