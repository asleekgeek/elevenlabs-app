"""Inserts (or refreshes) the whole-field map in the Landscape tab of index.html."""
import re
import sys

p = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(p, encoding="utf8").read()
js = open("field.js", encoding="utf8").read().rstrip() + "\n"

START, END = "/* FIELD-START */\n", "/* FIELD-END */\n"
block = START + js + END
if START in s:
    s = s[: s.index(START)] + block + s[s.index(END) + len(END):]
else:
    anchor = "function vLandscape(){"
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)

    css = (
        "\n.field{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;align-items:start}"
        "\n@media (max-width:820px){.field{grid-template-columns:minmax(0,1fr)}}"
        "\n.field ul{list-style:none;margin:0;padding:0}"
        "\n.field li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}"
        "\n.field li:first-child{border-top:0}"
        "\n.field .why{grid-column:1/-1;font-size:.84rem;color:var(--muted)}\n"
    )
    s = s.replace("</style>", css + "</style>", 1)

    # Place the map between the comparison table section and the timeline section.
    i = s.index("function vLandscape(){")
    j = s.index('<section class="grid g2">', i)
    s = s[:j] + "${vField()}\n" + s[j:]

    # The "Also ruled out" card is superseded by the map.
    k = s.index('<div class="card stack"><h4>Also ruled out</h4>', i)
    e = s.index("</div>", s.index("</ul>", k)) + len("</div>")
    s = s[:k].rstrip() + s[e:]

open(p, "w", encoding="utf8").write(s)
print("ok", len(s))
