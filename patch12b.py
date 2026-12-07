import re
s = open("app.py").read()
if "patch12" in s:
    print("ALREADY DONE")
else:
    new_home = '''# patch12
@app.route("/home", methods=["GET","POST"])
def home_page():
    if not request.cookies.get("registered"): return redirect("/register")
    posts = load("posts.json"); name = request.cookies.get("name","Guest")
    if request.method == "POST":
        a = request.form.get("action"); idx = request.form.get("idx","")
        try: i = int(idx)
        except: i = -1
        if a == "like" and 0 <= i < len(posts):
            posts[i]["likes"] = posts[i].get("likes",0)+1; save("posts.json", posts)
        elif a == "comment" and 0 <= i < len(posts):
            txt = request.form.get("text","").strip()
            if txt: posts[i].setdefault("comments",[]).append({"name":name,"text":txt}); save("posts.json", posts)
        elif a == "delete" and 0 <= i < len(posts) and posts[i].get("name") == name:
            posts.pop(i); save("posts.json", posts)
        elif a == "edit" and 0 <= i < len(posts) and posts[i].get("name") == name:
            txt = request.form.get("text","").strip()
            if txt: posts[i]["text"] = txt; save("posts.json", posts)
        return redirect("/home")
    cards = ""
    for i,p in enumerate(posts):
        img = f"<img src='{p['img']}' style='width:100%;border-radius:8px;margin:10px 0'>" if p.get("img") else ""
        comments = "".join([f"<p style='margin:4px 0'><b>{c['name']}</b> {c['text']}</p>" for c in p.get("comments",[])])
        own = ""
        if p.get("name") == name:
            own = f"<form method='POST'><input type='hidden' name='action' value='edit'><input type='hidden' name='idx' value='{i}'><input name='text' value='{p['text']}'><button>Edit</button></form><form method='POST'><input type='hidden' name='action' value='delete'><input type='hidden' name='idx' value='{i}'><button style='background:#e41e3f'>Delete</button></form>"
        cards += f"<div class='card'><b>{p['name']}</b>{img}<p>{p['text']}</p><form method='POST'><input type='hidden' name='action' value='like'><input type='hidden' name='idx' value='{i}'><button>Like ({p.get('likes',0)})</button></form>{comments}<form method='POST'><input type='hidden' name='action' value='comment'><input type='hidden' name='idx' value='{i}'><input name='text' placeholder='Add a comment...'><button>Comment</button></form>{own}</div>"
    if not cards: cards = "<div class='card'>No posts yet. Tap Upload to post!</div>"
    return page(f"<h3 style='margin:12px'>Home</h3>{cards}<div class='card'><a href='/services'><button>Services & Prices</button></a><a href='/book'><button>Book Appointment</button></a><a href='/search'><button>Search Users</button></a><a href='/admin'><button>Admin</button></a></div>")
'''
    s2 = re.sub(r'@app\.route\("/home"\).*?(?=@app\.route\("/friends"\))', new_home, s, count=1, flags=re.S)
    assert s2 != s, "HOME NOT FOUND - no changes made"
    s = s2
    routes = '''@app.route("/search", methods=["GET","POST"])
def search():
    if not request.cookies.get("registered"): return redirect("/register")
    users = load("users.json"); q = request.form.get("q","").strip().lower() if request.method == "POST" else ""
    found = [u for u in users if q in u["name"].lower()] if q else users
    rows = "".join([f"<div class='chatrow'><div class='avatar'>{u['name'][:1].upper()}</div><div><b>{u['name']}</b><div class='preview'>{u['phone']}</div></div></div>" for u in found]) or "<div class='card'>No users found.</div>"
    return page(f"<div class='card'><h3>Search Users</h3><form method='POST'><input name='q' placeholder='Search by name...'><button>Search</button></form></div>{rows}")
@app.route("/admin")
def admin():
    if not request.cookies.get("registered"): return redirect("/register")
    bookings = load("bookings.json"); users = load("users.json")
    brows = "".join([f"<div class='card'><b>{b.get('name','')}</b><p>{b.get('service','')} | {b.get('date','')} {b.get('time','')}</p></div>" for b in bookings]) or "<div class='card'>No bookings yet.</div>"
    urows = "".join([f"<div class='card'><b>{u['name']}</b><p>{u['phone']}</p></div>" for u in users]) or "<div class='card'>No users yet.</div>"
    return page(f"<h3 style='margin:12px'>Admin - Bookings ({len(bookings)})</h3>{brows}<h3 style='margin:12px'>Users ({len(users)})</h3>{urows}")
@app.route("/profile/photo", methods=["POST"])
def profile_photo():
    if not request.cookies.get("registered"): return redirect("/register")
    f = request.files.get("photo")
    if f and f.filename:
        fn = "profile_" + request.cookies.get("name","user").replace(" ","_") + "_" + f.filename.replace(" ","_")
        f.save("static/uploads/"+fn)
        r = make_response(redirect("/profile")); r.set_cookie("photo", "/static/uploads/"+fn); return r
    return redirect("/profile")
'''
    anchor = '@app.route("/profile")'
    assert anchor in s, "PROFILE NOT FOUND - no changes made"
    s = s.replace(anchor, routes + anchor, 1)
    new_profile = '''@app.route("/profile")
def profile():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest"); phone = request.cookies.get("phone","")
    photo = request.cookies.get("photo","")
    pic = f"<img src='{photo}' style='width:80px;height:80px;border-radius:50%;object-fit:cover'>" if photo else f"<div class='avatar' style='width:80px;height:80px;font-size:32px'>{name[:1].upper()}</div>"
    posts = load("posts.json"); mine = [p for p in posts if p.get("name")==name]
    grid = "".join([f"<img src='{p['img']}' style='width:32%;border-radius:6px;margin:2px'>" for p in mine if p.get("img")]) or "<p>No posts yet.</p>"
    return page(f"<div class='card' style='text-align:center'>{pic}<h3>{name}</h3><p>{phone}</p><form method='POST' action='/profile/photo' enctype='multipart/form-data'><input type='file' name='photo' accept='image/*'><button>Upload Profile Photo</button></form><a href='/logout'><button>Logout</button></a></div><div class='card'><h3>My Posts ({len(mine)})</h3>{grid}</div>")
'''
    s2 = re.sub(r'@app\.route\("/profile"\)\ndef profile\(\):.*?(?=@app\.route\()', new_profile, s, count=1, flags=re.S)
    assert s2 != s, "PROFILE PAGE NOT FOUND - no changes made"
    s = s2
    open("app.py","w").write(s)
    print("PATCHED OK")
