# bcpd

Finds copied code in JavaScript and TypeScript. It is written in Blood, follows the matching rules of [jscpd](https://github.com/kucherenko/jscpd) (MIT, by Andrey Kucherenko) and reports the same clones, faster.

    blood build bcpd.main -o bcpd
    ./bcpd path/to/project

    Clone found (typescript), 8 lines, 55 tokens
      tests/utils.unmocked.test.ts:36:58 to line 43
      tests/utils.unmocked.test.ts:67:56 to line 74
    ...
    9.20% copied: 4 clones in 424 lines, 0 ms

| Option | Meaning |
|---|---|
| `-k N`, `-l N` | fewest tokens (50) and lines (5) that count as a copy |
| `-f LIST` | only some of `javascript,jsx,tsx,typescript` |
| `--json FILE` | the clones as JSON, in the shape of jscpd's report |
| `-t PERCENT` | exit with 1 when more than this share of the lines is copied, for CI |
| `-s` | print the last line only |
| `--max-size MB` | skip bigger files (1) |
| `--no-gitignore` | also look in files that .gitignore leaves out |
| `--timings` | print how long each step took |

## Same results as jscpd

Checked on 2026-12-26 against jscpd 5.4.4 by comparing the JSON reports: files, lines, columns, token counts, code and order of every clone.

| Code | Files | Lines | Clones in jscpd | Clones in bcpd | Identical |
|---|---|---|---|---|---|
| React (599f5cd) | 3,475 | 754,333 | 6,993 | 6,993 | 6,993 |
| VS Code `src` (bec937b6) | 11,586 | 4,778,544 | 27,871 | 27,871 | 27,871 |
| Next.js | 14,085 | 1,252,378 | 12,182 | 12,182 | 12,182 |
| Cal.com | 4,293 | 549,049 | 4,902 | 4,902 | 4,902 |
| Excalidraw | 816 | 277,053 | 1,274 | 1,274 | 1,274 |

Six more runs with other `-k` and `-l` values, from 8 tokens and 1 line up, were identical too.

The one difference: a few files that jscpd's own parser rejects get slightly other token counts (17 of 3.3 million in React, 1 of 5.9 million in Next.js). No clone changed.

## Speed

Measured on 2026-12-26. Median wall time of 10 runs each, the tools taking turns after one warm-up round. 4 cores, Intel Xeon, shared cloud machine, files already in the disk cache. Blood 0.0.23, jscpd 5.4.4, jscpd-rs 0.1.12. The native programs were started directly, without their npm launchers.

| Code | bcpd | jscpd-rs | jscpd | vs jscpd-rs | vs jscpd |
|---|---|---|---|---|---|
| VS Code `src`, 4.8M lines | 0.584 s | 4.816 s | 6.794 s | 8.2x | 11.6x |
| React, 0.75M lines | 0.092 s | 0.422 s | 0.585 s | 4.6x | 6.4x |
| Next.js, 1.25M lines | 0.272 s | 0.881 s | 1.501 s | 3.2x | 5.5x |

Peak memory:

| Code | bcpd | jscpd-rs | jscpd |
|---|---|---|---|
| VS Code `src` | 1.2 GB | 4.4 GB | 6.2 GB |
| React | 146 MB | 441 MB | 585 MB |
| Next.js | 242 MB | 888 MB | 1,024 MB |

Good to know:

- jscpd-rs splits code into tokens in its own way and finds other clones: 22,049 in VS Code and 6,511 in React, where jscpd and bcpd both find 27,871 and 6,993. So that race is over the same files, not the same result.
- By default jscpd-rs skips files over 1,000 lines or 100 KB. The table turns those limits off (`--max-lines 1000000 --max-size 10mb`). With them on it reads less code and takes 2.116 s on VS Code, 0.213 s on React and 0.721 s on Next.js. bcpd reading everything is still faster.
- fallow, another fast tool, has not been timed.

To repeat: `python3 tools/race.py NAME FOLDER 10 BCPD JSCPD JSCPD_RS`, with the paths of the three programs.

## Why it is fast

All cores read and tokenize files at once. Almost every 50-token window in a codebase occurs once, so two small shared filters throw those out first, and only the rest goes through the exact matching, which compares tokens and not just hashes.

## Limits

JavaScript and TypeScript only, one folder at a time. jscpd also covers many other languages, baselines, configuration files and near-miss clones. Percentages include tests and fixtures, as in jscpd.

Tests: `blood test`.

## License

[MIT](LICENSE). The matching rules follow jscpd, whose notice is in [THIRD-PARTY-NOTICES](THIRD-PARTY-NOTICES).
