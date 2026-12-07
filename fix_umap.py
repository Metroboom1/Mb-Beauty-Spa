s = open("app.py").read()
old = 'au = umap.get(p["name"], {})'
if old in s:
    s = s.replace(old, 'au = {u["name"]: u for u in load("users.json")}.get(p["name"], {})', 1)
    open("app.py","w").write(s)
    print("FIXED")
else:
    print("NOT FOUND")
