"""check_release.py - 2-minute look-alike / fake-release check for a GitHub project. Reads public GitHub metadata only; downloads and runs nothing.
Usage:
  python check_release.py --case fake-case.json     # run the same checks on facts from a public report (repo already removed)
  python check_release.py OWNER/REPO                 # red flags for the repo and its latest release
  python check_release.py OWNER/REPO path/to/file    # also check a file you downloaded against GitHub's published SHA-256
Set GITHUB_TOKEN to avoid the 60-requests-an-hour anonymous limit (optional)."""
import hashlib, json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone
def api(path):
    req = urllib.request.Request('https://api.github.com/' + path, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'check-release'})
    if os.environ.get('GITHUB_TOKEN'): req.add_header('Authorization', 'Bearer ' + os.environ['GITHUB_TOKEN'])
    try: return json.load(urllib.request.urlopen(req, timeout=20))
    except urllib.error.HTTPError as e: return {'_error': e.code}
def age(ts): return (datetime.now(timezone.utc) - datetime.fromisoformat(ts.replace('Z', '+00:00'))).days
def main():
    repo = sys.argv[1]; flags, ok, warn = [], [], []
    case = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 and sys.argv[1] == '--case' else None
    if case: print('CASE FILE: ' + case['_source']); repo = case['repo']['full_name']
    r = case['repo'] if case else api('repos/' + repo)
    if '_error' in r: print('RED  repo %s: HTTP %s (removed, renamed or private). Do not download from links pointing here.' % (repo, r['_error'])); return 2
    print('Repo   %s  owner=%s (%s)  created %s  stars=%s forks=%s' % (repo, r['owner']['login'], r['owner']['type'], r['created_at'][:10], r['stargazers_count'], r['forks_count']))
    if r.get('fork'): flags.append('this repo is a FORK of %s. Get releases from the original' % r['parent']['full_name'])
    if age(r['created_at']) < 30: warn.append('repo is under 30 days old (new projects are too, so weigh the other checks)')
    o = {'created_at': case['owner_created_at']} if case else api('users/' + r['owner']['login'])
    if 'created_at' in o and (case or age(o['created_at']) < 30): flags.append('the owner account/org is under 30 days old (%s)' % o['created_at'][:10])
    if r['stargazers_count'] is not None and r['stargazers_count'] < 50: flags.append('very few stars for a popular-looking project')
    rel = case['release'] if case else api('repos/%s/releases/latest' % repo)
    if '_error' in rel: flags.append('no published release'); assets = []
    else:
        assets = rel['assets']; print('Release %s published %s, %d files' % (rel['tag_name'], rel['published_at'][:10], len(assets)))
        for a in assets:
            print('   %-38s %8s MB  by %-20s sha256 %s' % (a['name'], '%.1f' % (a['size'] / 1e6) if a['size'] else '?', a['uploader']['login'], (a.get('digest') or 'n/a').replace('sha256:', '')[:16] + '...'))
        names = [a['name'].lower() for a in assets]
        if not any(n in ('sha256sums', 'checksums.txt', 'sha256sums.txt') or n.endswith('.sha256') for n in names): flags.append('no checksum file in the release')
        else: ok.append('release publishes checksums')
        if any('sbom' in n or n.endswith('.spdx.json') for n in names): ok.append('release publishes an SBOM')
        if all(a['uploader']['login'].endswith('[bot]') for a in assets) and assets: ok.append('every file was uploaded by CI (%s), not by hand' % assets[0]['uploader']['login'])
        elif not any(a['uploader']['login'] == 'unknown' for a in assets): flags.append('files uploaded by a person, not a CI build')
        if any(n.endswith(('.7z', '.rar', '.zip')) for n in names) and not any(n.endswith(('.msi', '.dmg', '.appimage', '.deb', '.rpm', '.pkg')) for n in names):
            flags.append('Windows "app" shipped only as an archive (.7z/.rar/.zip). Common for malware copies')
        if len(assets) == 1: flags.append('only one file in the release')
    if len(sys.argv) > 2 and not case:
        f = sys.argv[2]; h = hashlib.sha256(open(f, 'rb').read()).hexdigest(); m = next((a for a in assets if a['name'] == os.path.basename(f)), None)
        if not m: flags.append('%s is not a file in this release' % os.path.basename(f))
        elif (m.get('digest') or '').replace('sha256:', '') == h: ok.append('%s matches the SHA-256 GitHub published' % os.path.basename(f))
        else: flags.append('%s does NOT match the published SHA-256. Do not run it' % os.path.basename(f))
    for x in ok: print('OK   ' + x)
    for x in warn: print('WARN ' + x)
    for x in flags: print('RED  ' + x)
    print('Verdict: ' + ('looks like the real project' if not flags else '%d red flag(s). Stop and check before you download or run anything' % len(flags)))
    return 1 if flags else 0
if __name__ == '__main__': sys.exit(main())
