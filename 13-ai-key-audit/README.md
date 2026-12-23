# 13. Who holds the keys to your AI?

`audit.py` looks in the usual config files of AI tools (Claude Code, Claude Desktop, Cursor, VS Code, Windsurf) for MCP server connections and lists which ones hold a key, token or password, and whether it is kept in plain text. It prints the setting **names**, never their values.

`sample-home/` is a made-up home folder with two config files. Every "secret" in it is a fake value such as `sample-not-a-real-key`.

## Run

```bash
bash run.sh                 # checks sample-home
python3 audit.py            # checks your own home folder (read-only, prints names only)
```

Needs only Python 3 (no packages).

## Expected result on `sample-home`

5 connections. 4 hold a key (`database`, `old-test`, `monitoring`, `tickets`); 3 keep it in plain text. `tickets` reads its token from an environment variable (`${TICKET_TOKEN}`), so it is not plain text. No run log was saved in December; this is the output of `audit.py sample-home` run again on December 22, 2026 while preparing this repo.
