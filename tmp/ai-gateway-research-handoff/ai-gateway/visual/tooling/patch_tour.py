"""Adds the tour player, its styles and start buttons to index.html (idempotent)."""
import sys

p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf8").read()
css = open("tour.css", encoding="utf8").read()
player = open("player.html", encoding="utf8").read()

if "tour-data" in s:
    print("already patched")
    sys.exit(0)

assert "</style>" in s
s = s.replace("</style>", css + "</style>", 1)

old = '<button class="themebtn" id="themebtn" type="button" aria-label="Toggle colour theme">Theme</button>'
assert old in s
s = s.replace(
    old,
    '<button class="themebtn tourbtn" type="button" data-tour-start aria-label="Play the narrated guided tour">▶ Guided tour</button>\n  ' + old,
    1,
)

old = '<div class="quote">The backup model has to sit on a different provider'
assert old in s
i = s.index(old)
j = s.index("</div>", i) + len("</div>")
s = (
    s[:j]
    + '\n    <div class="row"><button class="btn primary" data-tour-start>▶ Play the narrated tour</button><button class="btn" data-go="choose">Pick a gateway</button></div>'
    + s[j:]
)

assert s.rstrip().endswith("</script>")
s = s.rstrip() + "\n" + player
open(p, "w", encoding="utf8").write(s)
print("ok", len(s))
