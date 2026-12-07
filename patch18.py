s = open("app.py").read()
if "patch18" in s:
    print("ALREADY DONE")
else:
    s = s.replace('app = Flask(__name__)', 'app = Flask(__name__)\n# patch18', 1)
    # 1) new posts (both places) save username + profile photo
    old = '"name":name,'
    assert old in s, "UPLOAD NOT FOUND - no changes made"
    s = s.replace(old, '"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),')
    # 2) home: user lookup map
    old = 'cards = ""'
    assert old in s, "CARDS NOT FOUND - no changes made"
    s = s.replace(old, 'cards = ""\n    umap = {u["name"]: u for u in load("users.json")}', 1)
    # 3) home: avatar + @username header on each post card
    old = '''cards += f"<div class='card'><b>{p['name']}</b>'''
    assert old in s, "CARD NOT FOUND - no changes made"
    new = '''au = umap.get(p["name"], {}); uph = p.get("photo") or au.get("photo",""); av = f"<img src='{uph}' style='width:36px;height:36px;border-radius:50%;object-fit:cover'>" if uph else f"<div class='avatar'>{p['name'][:1].upper()}</div>"; un = p.get("username") or au.get("username",""); ushow = f"<div style='color:#888;font-size:12px'>@{un}</div>" if un else ""
        cards += f"<div class='card'><div class='row'>{av}<div><b>{p['name']}</b>{ushow}</div></div>'''
    s = s.replace(old, new, 1)
    # 4) profile photo also saved into users.json
    old = 'r.set_cookie("photo", url)'
    if old in s:
        s = s.replace(old, old + '\n        _us = load("users.json")\n        for _u in _us:\n            if _u["name"] == request.cookies.get("name",""): _u["photo"] = url\n        save("users.json", _us)', 1)
    open("app.py","w").write(s)
    print("PATCHED OK")
