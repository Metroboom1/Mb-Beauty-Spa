import re
s = open("app.py").read()
if "patch16" in s:
    print("ALREADY DONE")
else:
    s = s.replace('app = Flask(__name__)', 'app = Flask(__name__)\n# patch16', 1)
    # Profile: show @username instead of phone
    new_profile = '''@app.route("/profile")
def profile():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest"); username = request.cookies.get("username","")
    photo = request.cookies.get("photo","")
    pic = f"<img src='{photo}' style='width:80px;height:80px;border-radius:50%;object-fit:cover'>" if photo else f"<div class='avatar' style='width:80px;height:80px;font-size:32px'>{name[:1].upper()}</div>"
    posts = load("posts.json"); mine = [p for p in posts if p.get("name")==name]
    grid = "".join([f"<img src='{p['img']}' style='width:32%;border-radius:6px;margin:2px'>" for p in mine if p.get("img")]) or "<p>No posts yet.</p>"
    uname = f"<p style='color:#666'>@{username}</p>" if username else ""
    return page(f"<div class='card' style='text-align:center'>{pic}<h3>{name}</h3>{uname}<form method='POST' action='/profile/photo' enctype='multipart/form-data'><input type='file' name='photo' accept='image/*'><button>Upload Profile Photo</button></form><a href='/logout'><button>Logout</button></a></div><div class='card'><h3>My Posts ({len(mine)})</h3>{grid}</div>")
'''
    s2 = re.sub(r'@app\.route\("/profile"\)\ndef profile\(\):.*?(?=@app\.route\()', new_profile, s, count=1, flags=re.S)
    assert s2 != s, "PROFILE NOT FOUND - no changes made"
    s = s2
    # Search: show @username instead of phone
    s = s.replace("<div class='preview'>{u['phone']}</div>", "<div class='preview'>@{u.get('username','user')}</div>")
    # Friends list: show @username instead of phone (if present)
    s = s.replace("{u['phone']}", "@{u.get('username','user')}")
    # Admin users: show @username (phone hidden from public view)
    s = s.replace("<p>{u['phone']}</p>", "<p>@{u.get('username','user')}</p>")
    open("app.py","w").write(s)
    print("PATCHED OK")
