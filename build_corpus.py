import os, json, re, glob

src_dir = "corpus_src"
arts = []
for fp in sorted(glob.glob(os.path.join(src_dir, "*.txt"))):
    raw = open(fp, encoding="utf-8").read()
    # split header/body on ===BODY===
    if "===BODY===" in raw:
        head, body = raw.split("===BODY===", 1)
    else:
        head, body = raw, ""
    meta = {}
    for line in head.splitlines():
        m = re.match(r"^(TITLE|SUBTITLE|DATE|URL|SOURCE):\s?(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
    body = body.strip()
    fname = os.path.basename(fp)
    source = "drive" if fname.startswith("drive_") else "substack"
    words = len(body.split())
    arts.append({
        "id": fname.replace(".txt",""),
        "source": source,
        "title": meta.get("TITLE","").strip(),
        "subtitle": meta.get("SUBTITLE","").strip(),
        "date": meta.get("DATE","").strip(),
        "url": meta.get("URL","").strip(),
        "words": words,
        "text": body,
    })

# sort: substack by date desc then drive
def keyf(a):
    return (0 if a["source"]=="substack" else 1, a["date"] or "0000", )
arts_sorted = sorted(arts, key=lambda a: (a["source"], a["id"]))

json.dump(arts, open("corpus.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

total_words = sum(a["words"] for a in arts)
print(f"Articles: {len(arts)}  Total words: {total_words}")
print(f"corpus.json size: {os.path.getsize('corpus.json')} bytes")
print("\nLow/zero body (check):")
for a in arts:
    if a["words"] < 100:
        print(f"  [{a['words']}w] {a['id']}  title='{a['title']}'")
print("\nMissing title:")
for a in arts:
    if not a["title"]:
        print("  ", a["id"])
