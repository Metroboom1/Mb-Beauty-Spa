import re
s = open("app.py").read()
if "/friends" in s:
    print("ALREADY DONE")
else:
    new_nav = "<div class='nav'><a href='/home'>Home</a><a href='/friends'>Friends</a><a href='/upload'>Upload</a><a href='/inbox'>Inbox</a><a href='/profile'>Profile</a></div>"
    s2 = re.sub(r"<div class='nav'>.*?</div>", new_nav, s, count=1, flags=re.S)
    assert s2 != s, "NAV NOT FOUND - no changes made"
    s = s2
    routes = '''@app.route("/home")
def home_page():
    if not request.cookies.get("registered"): return redirect("/register")
    posts = load("posts.json")
    cards = ""
    for p in posts:
        img = f"<img src='{p['img']}' style='width:100%;border-radius:8px;margin:10px 0'>" if p.get("img") else ""
        cards += f"<div class='card'><b>{p['name']}</b>{img}<p>{p['text']}</p></div>"
    if not cards: cards = "<div class='card'>No posts yet. Tap Upload to post!</div>"
    return page(f"<h3 style='margin:12px'>Home</h3>{cards}<div class='card'><a href='/services'><button>Services & Prices</button></a><a href='/book'><button>Book Appointment</button></a></div>")
@app.route("/friends")
def friends():
    if not request.cookies.get("registered"): return redirect("/register")
    users = load("users.json"); name = request.cookies.get("name","")
    rows = "".join([f"<a href='/chat'><div class='chatrow'><div class='avatar'>{u['name'][:1].upper()}</div><div><b>{u['name']}</b><div class='preview'>{u['phone']}</div></div></div></a>" for u in users if u["name"] != name]) or "<div class='card'>No friends yet.</div>"
    return page(f"<h3 style='margin:12px'>Friends</h3>{rows}")
@app.route("/upload", methods=["GET","POST"])
def upload():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest")
    if request.method == "POST":
        txt = request.form.get("text","").strip(); img = ""
        f = request.files.get("photo")
        if f and f.filename:
            fn = f.filename.replace(" ","_"); f.save("static/uploads/"+fn); img = "/static/uploads/"+fn
        if txt or img:
            posts = load("posts.json"); posts.insert(0, {"name":name,"text":txt,"img":img,"likes":0,"comments":[]}); save("posts.json", posts)
        return redirect("/home")
    return page("<div class='card'><h3>Upload Post</h3><form method='POST' enctype='multipart/form-data'><input name='text' placeholder='Write a caption...'><input type='file' name='photo' accept='image/*'><button>Upload</button></form></div>")
@app.route("/inbox")
def inbox():
    if not request.cookies.get("registered"): return redirect("/register")
    msgs = load("messages.json")
    rows = "".join([f"<div class='card'><b>{m['name']}</b><p>{m['text']}</p></div>" for m in msgs[::-1]]) or "<div class='card'>Inbox is empty.</div>"
    return page(f"<h3 style='margin:12px'>Inbox</h3>{rows}<div class='card'><a href='/chat'><button>Open Chat</button></a></div>")
'''
    anchor = '@app.route("/profile")'
    assert anchor in s, "PROFILE ROUTE NOT FOUND - no changes made"
    s = s.replace(anchor, routes + anchor, 1)
    open("app.py","w").write(s)
    print("PATCHED OK")
