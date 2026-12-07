code = open("app.py").read()

old = "<button style='background:#e41e3f'>Delete</button>"
new = "<button style='width:auto;min-width:90px;max-width:150px;display:block;float:right;background:#e41e3f;color:#ffffff;border:none;border-radius:20px;padding:6px 16px;cursor:pointer;'>Delete</button><div style='clear:both'></div>"

count = code.count(old)
code = code.replace(old, new)
print(f"Replaced {count} Delete button(s)")

open("app.py", "w").write(code)
print("Delete button style applied!")
