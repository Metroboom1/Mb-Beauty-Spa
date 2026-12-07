code = open("app.py").read()

# 1) Add a tiny helper that returns the style (white or red)
helper = '''
def like_btn_style(p):
    me = request.cookies.get("username", "") or ""
    liked = me in (p.get("liked_by") or []) if me else False
    bg = "#e0245e" if liked else "#ffffff"
    fg = "#ffffff" if liked else "#111111"
    bc = "#e0245e" if liked else "#cccccc"
    return f"width:auto;min-width:90px;max-width:150px;display:block;float:left;background:{bg};color:{fg};border:1px solid {bc};border-radius:20px;padding:6px 16px;cursor:pointer;"

'''
if "def like_btn_style" not in code:
    code = code.replace("@app.route", helper + "@app.route", 1)

# 2) Replace ONLY the Like button on line 188
old = "<button>Like ({p.get('likes',0)})</button>"
new = "<button style='{like_btn_style(p)}'>Like ({p.get('likes',0)})</button><div style='clear:both'></div>"

count = code.count(old)
code = code.replace(old, new)
print(f"Replaced {count} Like button(s)")

open("app.py", "w").write(code)
print("Direct Like button style applied!")
