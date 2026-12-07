from flask import Flask, request, redirect, make_response
import json, os
app = Flask(__name__)
WHATSAPP = "2340000000000"
os.makedirs("static/uploads", exist_ok=True)
def load(f):
    try: return json.load(open(f))
    except: return []
def save(f, d): json.dump(d, open(f, "w"))
def page(body, title="MB Beauty & Spa"):
    name = request.cookies.get("name","")
    if not request.cookies.get("registered"):
        return f"<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial;margin:0;background:#fafafa}}header{{background:linear-gradient(45deg,#d62976,#962fbf);color:#fff;padding:24px;text-align:center}}input,button,select,textarea{{width:100%;padding:12px;margin:6px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}}button{{background:#0095f6;color:#fff;border:none;font-weight:bold}}.card{{background:#fff;margin:14px;padding:16px;border-radius:12px;border:1px solid #dbdbdb}}</style><header><h1>Welcome to MB Beauty & Spa</h1><p style='font-family:cursive;font-size:24px'>Your beauty is our concern</p></header>{body}"
    return f"""<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial;margin:0;background:#fafafa;padding-bottom:75px}}a{{text-decoration:none;color:#000}}.top{{background:#fff;border-bottom:1px solid #dbdbdb;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;z-index:9}}.logo{{font-family:cursive;font-size:26px}}.stories{{display:flex;gap:14px;overflow-x:auto;padding:12px;background:#fff;border-bottom:1px solid #dbdbdb}}.story{{text-align:center;font-size:12px;min-width:60px}}.ring{{width:56px;height:56px;border-radius:50%;background:linear-gradient(45deg,#feda75,#d62976,#962fbf);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:bold;margin:auto}}.card{{background:#fff;border:1px solid #dbdbdb;border-radius:12px;margin:12px;padding:12px}}.avatar{{width:38px;height:38px;border-radius:50%;background:linear-gradient(45deg,#feda75,#d62976,#962fbf);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:bold}}.row{{display:flex;align-items:center;gap:10px}}img.post{{width:100%;border-radius:8px;margin:10px 0}}input,button,select,textarea{{width:100%;padding:11px;margin:6px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}}button{{background:#0095f6;color:#fff;border:none;font-weight:bold}}.like{{background:none;color:#000;width:auto;padding:4px;font-size:18px}}.nav{{position:fixed;bottom:0;left:0;right:0;background:#fff;border-top:1px solid #dbdbdb;display:flex;justify-content:space-around;padding:8px;font-size:12px;text-align:center}}.price{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #eee}}</style><div class='top'><span class='logo'>MB Beauty & Spa</span><span>Hi, {name}</span></div><div class='stories'><div class='story'><div class='ring'>M</div>MB Spa</div><div class='story'><div class='ring'>{name[:1].upper()}</div>You</div><div class='story'><div class='ring'>H</div>Hair</div><div class='story'><div class='ring'>N</div>Nails</div><div class='story'><div class='ring'>S</div>Skin</div></div>{body}<div class='nav'><a href='/home'>Home</a><a href='/friends'>Friends</a><a href='/upload'>Upload</a><a href='/inbox'>Inbox</a><a href='/profile'>Profile</a></div>"""
@app.route("/", methods=["GET","POST"])
def home():
    if not request.cookies.get("registered"):
        return redirect("/register")
    posts = load("posts.json"); name = request.cookies.get("name","Guest")
    if request.method == "POST":
        a = request.form.get("action")
        if a == "post":
            txt = request.form.get("text","").strip(); img = ""
            f = request.files.get("photo")
            if f and f.filename:
                fn = f.filename.replace(" ","_"); f.save("static/uploads/"+fn); img = "/static/uploads/"+fn
            if txt or img: posts.insert(0, {"name":name,"text":txt,"img":img,"likes":0,"comments":[]}); save("posts.json", posts)
        elif a == "like":
            i = int(request.form.get("idx","0"))
            if 0 <= i < len(posts): posts[i]["likes"] = posts[i].get("likes",0)+1; save("posts.json", posts)
        elif a == "comment":
            i = int(request.form.get("idx","0")); txt = request.form.get("text","").strip()
            if txt and 0 <= i < len(posts): posts[i]["comments"].append({"name":name,"text":txt}); save("posts.json", posts)
        return redirect("/")
    cards = ""
    for i,p in enumerate(posts):
        comments = "".join([f"<p style='margin:4px 0'><b>{c['name']}</b> {c['text']}</p>" for c in p.get("comments",[])])
        img = f"<img class='post' src='{p['img']}'>" if p.get("img") else ""
        cards += f"<div class='card'><div class='row'><div class='avatar'>{p['name'][:1].upper()}</div><b>{p['name']}</b></div>{img}<p>{p['text']}</p><form method='POST' style='display:inline'><input type='hidden' name='action' value='like'><input type='hidden' name='idx' value='{i}'><button class='like'>❤️ {p.get('likes',0)}</button></form>{comments}<form method='POST'><input type='hidden' name='action' value='comment'><input type='hidden' name='idx' value='{i}'><input name='text' placeholder='Add a comment...'><button>Post Comment</button></form></div>"
    if not cards: cards = "<div class='card' style='text-align:center'>Welcome to MB Beauty & Spa!<br>Be the first to post.</div>"
    body = f"<div class='card'><form method='POST' enctype='multipart/form-data'><input type='hidden' name='action' value='post'><input name='text' placeholder=\"What's on your mind, {name}?\" ><input type='file' name='photo' accept='image/*'><button>Post</button></form></div>{cards}<div class='card'><h3>Opening Hours</h3><p>Monday - Sunday: 8:00 AM - 10:00 PM</p><h3>Location</h3><p>Okpagha Community, Off Benin-Auchi Bypass, Benin City, Edo State, Nigeria</p><a href='https://www.google.com/maps/search/?api=1&query=Okpagha+Community+Off+Benin-Auchi+Bypass+Benin+City+Edo+State+Nigeria' target='_blank'><button>Get Directions</button></a><a href='https://wa.me/{WHATSAPP}' target='_blank'><button style='background:#25d366'>WhatsApp Us</button></a></div>"
    return page(body)
# patch13
@app.route("/login", methods=["GET","POST"])
def login():
    if request.cookies.get("registered"): return redirect("/home")
    err = ""
    if request.method == "POST":
        name = request.form.get("name","").strip(); phone = request.form.get("phone","").strip()
        users = load("users.json")
        found = [u for u in users if u["name"].lower() == name.lower() and u["phone"] == phone]
        if found:
            r = make_response(redirect("/home")); r.set_cookie("registered","1"); r.set_cookie("name", found[0]["name"]); r.set_cookie("phone", phone); return r
        err = "<p style='color:red'>Account not found. Check name/phone or create account.</p>"
    return page(f"<div class='card' style='text-align:center'><h2>MB Beauty & Spa</h2><h3>Login</h3>{err}<form method='POST'><input name='name' placeholder='Full Name' required><input name='phone' placeholder='Phone Number' required><button>Login</button></form><p>No account? <a href='/register'>Create Account</a></p></div>")
@app.route("/welcome")
def welcome():
    if request.cookies.get("registered"): return redirect("/home")
    return page("<div class='card' style='text-align:center'><h2>Welcome to MB Beauty & Spa</h2><p>Login or create an account to continue.</p><a href='/login'><button>Login</button></a><a href='/register'><button>Create Account</button><p>Already have an account? <a href='/login'>Login</a></p></a></div>")
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name","").strip(); phone = request.form.get("phone","").strip()
        if name and phone:
            users = load("users.json"); users.append({"name":name,"phone":phone}); save("users.json", users)
            r = make_response(redirect("/")); r.set_cookie("registered","1"); r.set_cookie("name", name); r.set_cookie("phone", phone); return r
    return page("<div class='card'><h3>Register to Continue</h3><form method='POST'><input name='name' placeholder='Full Name' required><input name='phone' placeholder='Phone Number' required><button>Register</button></form></div>")
@app.route("/services")
def services():
    if not request.cookies.get("registered"): return redirect("/register")
    items = [("Hair Styling","₦5,000"),("Manicure","₦3,000"),("Pedicure","₦4,000"),("Facial Treatment","₦8,000"),("Massage","₦10,000"),("Makeup","₦7,000")]
    rows = "".join([f"<div class='price'><span>{n}</span><b>{p}</b></div>" for n,p in items])
    return page(f"<div class='card'><h3>Services & Prices</h3>{rows}<a href='/book'><button>Book Appointment</button></a></div>")
@app.route("/book", methods=["GET","POST"])
def book():
    if not request.cookies.get("registered"): return redirect("/register")
    msg = ""
    if request.method == "POST":
        b = load("bookings.json"); b.append({"name":request.cookies.get("name"),"service":request.form.get("service"),"date":request.form.get("date"),"time":request.form.get("time")}); save("bookings.json", b); msg = "<p style='color:green'>Booking received! We will contact you.</p>"
    return page(f"<div class='card'><h3>Book Appointment</h3>{msg}<form method='POST'><select name='service'><option>Hair Styling</option><option>Manicure</option><option>Pedicure</option><option>Facial Treatment</option><option>Massage</option><option>Makeup</option></select><input type='date' name='date' required><input type='time' name='time' required><button>Book Now</button></form></div>")
@app.route("/chat", methods=["GET","POST"])
def chat():
    if not request.cookies.get("registered"): return redirect("/register")
    msgs = load("messages.json"); name = request.cookies.get("name","Guest")
    if request.method == "POST":
        txt = request.form.get("text","").strip()
        if txt: msgs.append({"name":name,"text":txt}); save("messages.json", msgs)
        return redirect("/chat")
    rows = "".join([f"<p><b>{m['name']}:</b> {m['text']}</p>" for m in msgs])
    return page(f"<div class='card'><h3>Chat</h3>{rows}<form method='POST'><input name='text' placeholder='Type a message...'><button>Send</button></form></div>")
# patch12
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
@app.route("/search", methods=["GET","POST"])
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
@app.route("/profile")
def profile():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest"); phone = request.cookies.get("phone","")
    photo = request.cookies.get("photo","")
    pic = f"<img src='{photo}' style='width:80px;height:80px;border-radius:50%;object-fit:cover'>" if photo else f"<div class='avatar' style='width:80px;height:80px;font-size:32px'>{name[:1].upper()}</div>"
    posts = load("posts.json"); mine = [p for p in posts if p.get("name")==name]
    grid = "".join([f"<img src='{p['img']}' style='width:32%;border-radius:6px;margin:2px'>" for p in mine if p.get("img")]) or "<p>No posts yet.</p>"
    return page(f"<div class='card' style='text-align:center'>{pic}<h3>{name}</h3><p>{phone}</p><form method='POST' action='/profile/photo' enctype='multipart/form-data'><input type='file' name='photo' accept='image/*'><button>Upload Profile Photo</button></form><a href='/logout'><button>Logout</button></a></div><div class='card'><h3>My Posts ({len(mine)})</h3>{grid}</div>")
@app.route("/logout")
def logout():
    r = make_response(redirect("/register")); r.delete_cookie("registered"); r.delete_cookie("name"); r.delete_cookie("phone"); return r
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
