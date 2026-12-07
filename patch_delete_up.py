lines = open("app.py").readlines()

for idx, line in enumerate(lines):
    # 1) Add delete_btn = "" next to own = ""
    if line.strip() == 'own = ""':
        indent = line[:len(line) - len(line.lstrip())]
        lines.insert(idx + 1, indent + 'delete_btn = ""\n')
        break

for idx, line in enumerate(lines):
    # 2) Split the own f-string line into Edit (own) + Delete (delete_btn)
    if "own = f\"" in line and "value='edit'" in line and "value='delete'" in line:
        indent = line[:len(line) - len(line.lstrip())]
        marker = "<form method='POST'><input type='hidden' name='action' value='delete'>"
        parts = line.split(marker, 1)
        edit_part = parts[0].rstrip()
        if not edit_part.endswith('"'):
            edit_part = edit_part + '"'
        delete_part = marker + parts[1].strip()
        delete_part = delete_part.replace("<div style='clear:both'></div>", "")
        lines[idx] = edit_part + "\n" + indent + 'delete_btn = f"' + delete_part + "\n"
        print("Split Edit and Delete forms")
        break

code = "".join(lines)

# 3) In the cards line: remove clear after Like, insert Delete on same row
old = "</button><div style='clear:both'></div></form>{comments}"
new = "</button></form>{delete_btn}<div style='clear:both'></div>{comments}"
count = code.count(old)
code = code.replace(old, new)
print(f"Moved Delete next to Like: {count} replacement(s)")

open("app.py", "w").write(code)
print("Done!")
