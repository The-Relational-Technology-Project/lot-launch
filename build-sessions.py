"""Builds sessions.json: the LoT Co-Lab session transcripts linked from Shareable's toolkit page.

Usage: python3 build-sessions.py /tmp/lot-page.html supabase/functions/lot-plan/sessions.json
Needs curl and pdftotext (poppler). The transcripts are Shareable's, used with
their permission, and are never quoted by the workbook, only summarized.
"""
import re, html, json, subprocess, sys

src, out = sys.argv[1], sys.argv[2]
WORDS = 220
page = open(src, encoding='utf-8', errors='ignore').read()
at = page.find('h-lot-co-lab-videos-self-paced-online-course')
seg = page[at:at + 60000]
title, found = '', []
for h, href, text in re.findall(r'<h[2-5][^>]*>(.*?)</h[2-5]>|<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', seg, flags=re.S):
    if h:
        title = html.unescape(re.sub('<[^>]+>', '', h)).strip()
        continue
    href = html.unescape(href)
    m = re.search(r'/d/([\w-]+)', href)
    if 'ranscript' in text and m:
        found.append({'title': title, 'id': m.group(1), 'doc': 'docs.google.com/document' in href, 'url': href.split('?')[0]})

def fetch(f):
    url = f"https://docs.google.com/document/d/{f['id']}/export?format=txt" if f['doc'] else f"https://drive.google.com/uc?export=download&id={f['id']}"
    raw = subprocess.run(['curl', '-sSL', '--fail', url], capture_output=True, check=True).stdout
    if raw[:4] == b'%PDF':
        return subprocess.run(['pdftotext', '-', '-'], input=raw, capture_output=True, check=True).stdout.decode('utf-8', 'ignore')
    return raw.decode('utf-8-sig', 'ignore')

# The page links a few transcripts twice, under two sessions. Each is kept once,
# under the session whose name its opening lines mention (else the first).
by_doc = {}
for f in found:
    by_doc.setdefault(f['id'], []).append(f)
chunks, seen = [], set()
for group in by_doc.values():
    text = fetch(group[0])
    # Two links on the page open different files with the same words
    if text in seen: continue
    seen.add(text)
    opening = text[:400].lower()
    name = lambda f: re.sub(r'^\d+\.\s*', '', f['title']).lower()
    pick = next((f for f in group if name(f).split(',')[0] in opening), group[0])
    words = text.split()
    for i in range(0, len(words), WORDS):
        part = words[i:i + WORDS]
        if len(part) < 40: continue
        chunks.append({'id': f'ses-{len(chunks):04d}', 'session': pick['title'], 'url': pick['url'], 'text': ' '.join(part), 'words': len(part)})
    print(f"{pick['title']}: {len(words)} words", file=sys.stderr)
json.dump({'title': 'LoT Co-Lab session transcripts', 'publisher': 'Shareable', 'source': 'https://www.shareable.net/toolkit/library-of-things/#h-lot-co-lab-videos-self-paced-online-course', 'chunks': chunks}, open(out, 'w'), ensure_ascii=False)
print(len(by_doc), 'transcripts,', len(chunks), 'chunks', file=sys.stderr)
