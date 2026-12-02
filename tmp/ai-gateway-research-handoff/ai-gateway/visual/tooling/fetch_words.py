import json, sys, subprocess
src = sys.argv[1]
d = json.load(open(src))
print("all_completed", d["all_completed"], "has_failures", d["has_failures"], "transcripts", len(d["transcripts"]))
m = {"jd4qbrAWfCzGB5cGlgNq":"02-verdict","Wg7WaTip7YXwmi6zo66g":"03-google","wWDFPziUNrh1HEWqmQRa":"04-capacity",
     "bPbZklP1dS9pg9kEXoI2":"05-landscape","AJRzj4IKMJEnpfJhfllZ":"06-choose","ISKla5D1Xe0kucWpPxac":"07-architecture",
     "GvhFgpvDVHIS9JjfGlYV":"08-failover","wypDR2h5zhL6IKLACSBK":"09-selfhosted","NORqMrLdBS5uarL4YMGx":"10-roadmap",
     "SvTcstbKlVxuaggEkSgH":"11-questions"}
for t in d["transcripts"]:
    sid = t["source"]["url"].split("/content_generation/")[1].split("/")[0]
    stem = m[sid]
    out = f"words/{stem}.json"
    r = subprocess.run(["curl","-sS","-f","--retry","3","-o",out,t["words_download_url"]])
    full = json.load(open(out))["words"] if r.returncode == 0 else None
    print(stem, "word_count", t.get("word_count"), "inline", len(t["words"]), "downloaded", len(full) if full else "FAIL", "dur", t.get("spoken_duration_secs"))
