# 16 · Spot a fake GitHub release in 2 minutes

On December 17, 2026 a copy of Freefall (the open-source answer to OpenAI's Skydive) appeared at `freefall-desktop/freefall`, in an organization created the same day, with the same README. Its one download, `freefall-x64.7z`, held an 86 MB Windows program with no Freefall code that checks for sandboxes and analysis VMs before it does anything. It was reported in [walidboulanouar/freefall#2629](https://github.com/walidboulanouar/freefall/issues/2629) on December 20 and was gone by December 21. 86 people downloaded it.

Matching video: "The Fake Freefall Repo: Spot a Malware Clone in 2 Minutes" (December 27, 2026). Nothing in this lab downloads or runs anything from the copy.

## The 4 checks
1. **Who owns it?** The builder's own account with a history, or an organization created this week?
2. **What's in the release?** An installer for each system, a checksum file, an SBOM? Or one archive?
3. **Who uploaded the files?** The project's CI build (`github-actions[bot]`) or a person?
4. **Are the hashes published?** If not, you can't check what you got. If they are, check before you run:
   - Windows: `Get-FileHash .\file -Algorithm SHA256`
   - macOS / Linux: `shasum -a 256 file` (or `sha256sum -c SHA256SUMS --ignore-missing`)

A new repo is not a red flag by itself: the real Freefall was only 8 days old too.

## The script
```
python check_release.py OWNER/REPO                 # red flags for the repo and its latest release
python check_release.py OWNER/REPO path/to/file    # also compare a file you downloaded with GitHub's published SHA-256
python check_release.py --case fake-case.json      # the same checks on the facts from the public report (repo already removed)
```
Python 3 standard library only. It reads public GitHub API data and downloads nothing. Set `GITHUB_TOKEN` to avoid the anonymous rate limit (optional).

## Result recorded (December 23, 2026)
- `walidboulanouar/freefall` (live API): "looks like the real project", one caution (repo under 30 days old). See `out-real.txt`.
- The copy (case file from the public report): 4 red flags: owner org under 30 days old, no checksum file, the Windows app shipped only as an archive, only one file. See `out-fake.txt`.

If you ran a copy like this, the Freefall maintainer's advice: take that computer off the network and, from a clean device, change the passwords and API keys it could reach. Official Freefall downloads are only the release assets at github.com/walidboulanouar/freefall and freefall.run.
