import hashlib
import time
from flask import Flask, request, redirect, make_response
import json, os
# patch18
# patch16
# patch15
app = Flask(__name__)
COUNTRIES = [("+234","Nigeria"),("+233","Ghana"),("+254","Kenya"),("+27","South Africa"),("+20","Egypt"),("+212","Morocco"),("+213","Algeria"),("+216","Tunisia"),("+251","Ethiopia"),("+256","Uganda"),("+255","Tanzania"),("+237","Cameroon"),("+225","Ivory Coast"),("+221","Senegal"),("+223","Mali"),("+226","Burkina Faso"),("+227","Niger"),("+228","Togo"),("+229","Benin"),("+232","Sierra Leone"),("+231","Liberia"),("+220","Gambia"),("+224","Guinea"),("+230","Mauritius"),("+244","Angola"),("+243","DR Congo"),("+242","Congo"),("+241","Gabon"),("+235","Chad"),("+249","Sudan"),("+211","South Sudan"),("+252","Somalia"),("+260","Zambia"),("+263","Zimbabwe"),("+264","Namibia"),("+267","Botswana"),("+261","Madagascar"),("+258","Mozambique"),("+265","Malawi"),("+250","Rwanda"),("+1","USA/Canada"),("+44","UK"),("+49","Germany"),("+33","France"),("+39","Italy"),("+34","Spain"),("+31","Netherlands"),("+32","Belgium"),("+41","Switzerland"),("+43","Austria"),("+46","Sweden"),("+47","Norway"),("+45","Denmark"),("+358","Finland"),("+353","Ireland"),("+351","Portugal"),("+30","Greece"),("+48","Poland"),("+380","Ukraine"),("+7","Russia"),("+90","Turkey"),("+966","Saudi Arabia"),("+971","UAE"),("+974","Qatar"),("+965","Kuwait"),("+973","Bahrain"),("+968","Oman"),("+962","Jordan"),("+961","Lebanon"),("+964","Iraq"),("+98","Iran"),("+972","Israel"),("+91","India"),("+92","Pakistan"),("+880","Bangladesh"),("+94","Sri Lanka"),("+977","Nepal"),("+86","China"),("+81","Japan"),("+82","South Korea"),("+65","Singapore"),("+60","Malaysia"),("+62","Indonesia"),("+63","Philippines"),("+66","Thailand"),("+84","Vietnam"),("+61","Australia"),("+64","New Zealand"),("+55","Brazil"),("+52","Mexico"),("+54","Argentina"),("+56","Chile"),("+57","Colombia"),("+51","Peru")]
def country_select():
    opts = "".join([f"<option value='{c}'>{c} {n}</option>" for c,n in COUNTRIES])
    return f"<select name='code' style='width:100%;padding:10px;margin:6px 0;border:1px solid #ddd;border-radius:6px'>{opts}</select>"
def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()

WHATSAPP = "2340000000000"
os.makedirs("static/uploads", exist_ok=True)
_DBURL = os.environ.get("DATABASE_URL", "")
def _db():
    import psycopg2
    return psycopg2.connect(_DBURL)
def load(f):
    if _DBURL:
        try:
            c = _db(); cur = c.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v JSONB)")
            cur.execute("SELECT v FROM kv WHERE k=%s", (f,))
            r = cur.fetchone(); c.commit(); c.close()
            if r is not None: return r[0]
            d = json.load(open(f))
            save(f, d)
            return d
        except Exception:
            pass
    try: return json.load(open(f))
    except: return []
def save(f, d):
    if _DBURL:
        try:
            c = _db(); cur = c.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v JSONB)")
            cur.execute("INSERT INTO kv(k,v) VALUES(%s,%s) ON CONFLICT(k) DO UPDATE SET v=EXCLUDED.v", (f, json.dumps(d)))
            c.commit(); c.close()
            return
        except Exception:
            pass
    json.dump(d, open(f, "w"))
def page(body, title="MB Beauty & Spa"):
    name = request.cookies.get("name","")
    uph = ""
    try:
        _data = load("users.json")
        _users = _data.values() if isinstance(_data, dict) else _data
        for _u in _users:
            if isinstance(_u, dict) and (_u.get("name") == name or _u.get("username") == name):
                uph = _u.get("photo") or ""
                break
    except Exception:
        pass
    you_ring = f"<img src='{uph}' style='width:100%;height:100%;border-radius:50%;object-fit:cover;display:block'>" if uph else (name[:1].upper() if name else "Y")
    if not request.cookies.get("registered"):
        return f"<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial;margin:0;background:#fafafa}}header{{background:linear-gradient(45deg,#d62976,#962fbf);color:#fff;padding:24px;text-align:center}}input,button,select,textarea{{width:100%;padding:12px;margin:6px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}}button{{background:#0095f6;color:#fff;border:none;font-weight:bold}}.card{{background:#fff;margin:14px;padding:16px;border-radius:12px;border:1px solid #dbdbdb}}</style><header><h1>Welcome to MB Beauty & Spa</h1><p style='font-family:cursive;font-size:24px'>Your beauty is our concern</p></header>{body}"
    return f"""<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial;margin:0;background:#fafafa;padding-bottom:75px}}a{{text-decoration:none;color:#000}}.top{{background:#fff;border-bottom:1px solid #dbdbdb;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;z-index:9}}.logo{{font-family:cursive;font-size:26px}}.stories{{display:flex;gap:14px;overflow-x:auto;padding:12px;background:#fff;border-bottom:1px solid #dbdbdb}}.story{{text-align:center;font-size:12px;min-width:60px}}.ring{{width:56px;height:56px;border-radius:50%;background:linear-gradient(45deg,#feda75,#d62976,#962fbf);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:bold;margin:auto}}.card{{background:#fff;border:1px solid #dbdbdb;border-radius:12px;margin:12px;padding:12px}}.avatar{{width:38px;height:38px;border-radius:50%;background:linear-gradient(45deg,#feda75,#d62976,#962fbf);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:bold}}.row{{display:flex;align-items:center;gap:10px}}img.post{{width:100%;border-radius:8px;margin:10px 0}}input,button,select,textarea{{width:100%;padding:11px;margin:6px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}}button{{background:#0095f6;color:#fff;border:none;font-weight:bold}}.like{{background:none;color:#000;width:auto;padding:4px;font-size:18px}}.nav{{position:fixed;bottom:0;left:0;right:0;background:#fff;border-top:1px solid #dbdbdb;display:flex;justify-content:space-around;padding:8px;font-size:12px;text-align:center}}.price{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #eee}}</style><div class='top'><span class='logo'>MB Beauty & Spa</span><span>Hi, {name}</span></div><div class='stories'><div class='story'><div class='ring'>M</div>MB Spa</div><div class='story'><div class='ring'>{you_ring}</div>You</div><div class='story'><div class='ring'>H</div>Hair</div><div class='story'><div class='ring'>N</div>Nails</div><div class='story'><div class='ring'>S</div>Skin</div></div>{body}<div class='nav'><a href='/home'>Home</a><a href='/friends'>Friends</a><a href='/upload'>Upload</a><a href='/inbox'>Inbox</a><a href='/profile'>Profile</a></div>"""
@app.route("/", methods=["GET","POST"])
def home():
    if not request.cookies.get("registered"):
        return redirect("/register")
    posts = load("posts.json"); name = request.cookies.get("name","Guest"); umap = {**{u.get("name",""):u for u in load("users.json")}, **{u.get("username",""):u for u in load("users.json")}}
    if request.method == "POST":
        a = request.form.get("action")
        if a == "post":
            txt = request.form.get("text","").strip(); img = ""
            f = request.files.get("photo")
            if f and f.filename:
                fn = f.filename.replace(" ","_"); f.save("static/uploads/"+fn); img = "/static/uploads/"+fn
            if txt or img: posts.insert(0, {"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt,"img":img,"likes":0,"comments":[]}); save("posts.json", posts)
        elif a == "like":
            i = int(request.form.get("idx","0"))
            if 0 <= i < len(posts): posts[i]["likes"] = posts[i].get("likes",0)+1; save("posts.json", posts)
        elif a == "comment":
            i = int(request.form.get("idx","0")); txt = request.form.get("text","").strip()
            if txt and 0 <= i < len(posts): posts[i]["comments"].append({"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt}); save("posts.json", posts)
        return redirect("/")
    cards = ""
    umap = {u["name"]: u for u in load("users.json")}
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
        ident = request.form.get("ident","").strip().lower(); code = request.form.get("code","+234"); phone_raw = request.form.get("phone","").strip().replace(" ","").lstrip("0"); pw = request.form.get("password","")
        phone = code + phone_raw if phone_raw else ""
        users = load("users.json")
        found = [u for u in users if (ident and (u.get("username","").lower()==ident or u.get("email","").lower()==ident or u["name"].lower()==ident)) or (phone and u.get("phone")==phone)]
        if found:
            u = found[0]
            if not u.get("password"):
                u["password"] = hash_pw(pw); save("users.json", users)
                r = make_response(redirect("/home")); r.set_cookie("registered","1"); r.set_cookie("name", u["name"]); r.set_cookie("phone", u.get("phone","")); r.set_cookie("username", u.get("username","")); return r
            elif u["password"] == hash_pw(pw):
                r = make_response(redirect("/home")); r.set_cookie("registered","1"); r.set_cookie("name", u["name"]); r.set_cookie("phone", u.get("phone","")); r.set_cookie("username", u.get("username","")); return r
            err = "<p style='color:red'>Wrong password.</p>"
        else:
            err = "<p style='color:red'>Account not found. Check details or create account.</p>"
    return page(f"<div class='card' style='text-align:center'><h2>MB Beauty & Spa</h2><h3>Login</h3>{err}<form method='POST'><input name='ident' placeholder='Username'><input name='password' placeholder='Password' type='password' required><button>Login</button></form><p>No account? <a href='/register'>Create Account</a></p></div>")
@app.route("/welcome")
def welcome():
    if request.cookies.get("registered"): return redirect("/home")
    return page("<div class='card' style='text-align:center'><h2>Welcome to MB Beauty & Spa</h2><p>Login or create an account to continue.</p><a href='/login'><button>Login</button></a><a href='/register'><button>Create Account</button><p>Already have an account? <a href='/login'>Login</a></p></a></div>")
@app.route("/register", methods=["GET","POST"])
def register():
    if request.cookies.get("registered"): return redirect("/home")
    err = ""
    if request.method == "POST":
        name = request.form.get("name","").strip(); username = request.form.get("username","").strip().lower().replace(" ","_")
        code = request.form.get("code","+234"); phone_raw = request.form.get("phone","").strip().replace(" ","").lstrip("0")
        email = request.form.get("email","").strip().lower(); pw = request.form.get("password",""); pw2 = request.form.get("password2","")
        phone = code + phone_raw if phone_raw else ""
        if not name or not username or not phone_raw or not pw:
            err = "<p style='color:red'>Fill Full Name, Username, Phone and Password.</p>"
        elif len(pw) < 6:
            err = "<p style='color:red'>Password must be at least 6 characters.</p>"
        elif pw != pw2:
            err = "<p style='color:red'>Passwords do not match.</p>"
        else:
            users = load("users.json")
            if any(u.get("username")==username for u in users):
                err = "<p style='color:red'>Username taken. Try another.</p>"
            elif any(u.get("phone")==phone for u in users):
                err = "<p style='color:red'>Phone already registered. Login instead.</p>"
            elif email and any(u.get("email")==email for u in users):
                err = "<p style='color:red'>Gmail already registered. Login instead.</p>"
            else:
                users.append({"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"username":username,"phone":phone,"email":email,"password":hash_pw(pw)}); save("users.json", users)
                r = make_response(redirect("/home")); r.set_cookie("registered","1"); r.set_cookie("name", name); r.set_cookie("phone", phone); r.set_cookie("username", username); return r
    return page(f"<div class='card'><h3>Create Account</h3>{err}<form method='POST'><input name='name' placeholder='Full Name' required><input name='username' placeholder='Username (e.g. yungalhaji)' required><label>Country Code</label>{country_select()}<input name='phone' placeholder='Phone Number (without 0)' required><input name='email' placeholder='Gmail (optional)' type='email'><input name='password' placeholder='Password' type='password' required><input name='password2' placeholder='Confirm Password' type='password' required><button>Register</button></form><p>Already have an account? <a href='/login'>Login</a></p></div>")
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
        if txt: msgs.append({"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt}); save("messages.json", msgs)
        return redirect("/chat")
    rows = "".join([f"<p><b>{m['name']}:</b> {m['text']}</p>" for m in msgs])
    return page(f"<div class='card'><h3>Chat</h3>{rows}<form method='POST'><input name='text' placeholder='Type a message...'><button>Send</button></form></div>")
# patch12
@app.route("/home", methods=["GET","POST"])
def home_page():
    if not request.cookies.get("registered"): return redirect("/register")
    posts = load("posts.json"); name = request.cookies.get("name","Guest"); umap = {**{u.get("name",""):u for u in load("users.json")}, **{u.get("username",""):u for u in load("users.json")}}
    if request.method == "POST":
        a = request.form.get("action"); idx = request.form.get("idx","")
        try: i = int(idx)
        except: i = -1
        if a == "like" and 0 <= i < len(posts):
            posts[i]["likes"] = posts[i].get("likes",0)+1; save("posts.json", posts)
        elif a == "comment" and 0 <= i < len(posts):
            txt = request.form.get("text","").strip()
            if txt: posts[i].setdefault("comments",[]).append({"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt}); save("posts.json", posts)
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
        au = umap.get(p["name"]) or umap.get(p.get("username","")) or {}; uph = au.get("photo","") or p.get("photo") or ""; av = f"<img src='{uph}?v=2' style='width:36px;height:36px;border-radius:50%;object-fit:cover'>" if uph else f"<div class='avatar'>{p['name'][:1].upper()}</div>"; un = p.get("username") or au.get("username",""); ushow = f"<div style='color:#888;font-size:12px'>@{un}</div>" if un else ""
        cards += f"<div class='card'><div class='row'>{av}<div><b>{p['name']}</b>{ushow}</div></div>{img}<p>{p['text']}</p><form method='POST'><input type='hidden' name='action' value='like'><input type='hidden' name='idx' value='{i}'><button>Like ({p.get('likes',0)})</button></form>{comments}<form method='POST'><input type='hidden' name='action' value='comment'><input type='hidden' name='idx' value='{i}'><input name='text' placeholder='Add a comment...'><button>Comment</button></form>{own}</div>"
    if not cards: cards = "<div class='card'>No posts yet. Tap Upload to post!</div>"
    stories=[x for x in load("stories.json") if int(time.time())-int(x.get("ts",0))<86400]
    sbar="<div class='card'><b>Stories</b> <a href='/story/upload'><button>+ Add Story</button></a><div style='display:flex;gap:10px;overflow-x:auto;margin-top:8px'>"
    for x in stories:
        im=x.get('img',''); nm=x.get('name','')
        sbar+=f"<div style='text-align:center'><a href='{im}'><img src='{im}' style='width:64px;height:64px;border-radius:50%;object-fit:cover;border:3px solid #e91e63'></a><div style='font-size:11px'>{nm}</div></div>"
    sbar+="</div></div>"
    cards=sbar+cards
    return page(f"<h3 style='margin:12px'>Home</h3>{cards}<div class='card'><a href='/services'><button>Services & Prices</button></a><a href='/book'><button>Book Appointment</button></a><a href='/search'><button>Search Users</button></a><a href='/admin'><button>Admin</button></a></div>")
@app.route("/friends")
def friends():
    if not request.cookies.get("registered"): return redirect("/register")
    users = load("users.json"); name = request.cookies.get("name","")
    rows = "".join([f"<a href='/chat'><div class='chatrow'><div class='avatar'>{u['name'][:1].upper()}</div><div><b>{u['name']}</b><div class='preview'>@{u.get('username','user')}</div></div></div></a>" for u in users if u["name"] != name]) or "<div class='card'>No friends yet.</div>"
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
            posts = load("posts.json"); posts.insert(0, {"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt,"img":img,"likes":0,"comments":[]}); save("posts.json", posts)
        return redirect("/home")
    return page("<div class='card'><h3>Upload Post</h3><form method='POST' enctype='multipart/form-data'><input name='text' placeholder='Write a caption...'><input type='file' name='photo' accept='image/*'><button>Upload</button></form></div>")

@app.route("/story/upload", methods=["GET","POST"])
def story_upload():
    if request.method=="POST":
        f=request.files.get("file")
        if f and f.filename:
            fn=f.filename.replace(" ","_")
            f.save(f"static/uploads/{fn}")
            stories=load("stories.json")
            stories.insert(0, {"name":request.cookies.get("name","Guest"), "username":request.cookies.get("username",""), "img":f"/static/uploads/{fn}", "ts":int(time.time())})
            save("stories.json", stories)
        return redirect("/home")
    return page("<h3 style='margin:12px'>Add Story</h3><div class='card'><form method='POST' enctype='multipart/form-data'><input type='file' name='file' accept='image/*'><button>Add Story</button></form></div>")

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
    rows = "".join([f"<div class='chatrow'><div class='avatar'>{u['name'][:1].upper()}</div><div><b>{u['name']}</b><div class='preview'>@{u.get('username','user')}</div></div></div>" for u in found]) or "<div class='card'>No users found.</div>"
    return page(f"<div class='card'><h3>Search Users</h3><form method='POST'><input name='q' placeholder='Search by name...'><button>Search</button></form></div>{rows}")
@app.route("/admin")
def admin():
    if not request.cookies.get("registered"): return redirect("/register")
    bookings = load("bookings.json"); users = load("users.json")
    brows = "".join([f"<div class='card'><b>{b.get('name','')}</b><p>{b.get('service','')} | {b.get('date','')} {b.get('time','')}</p></div>" for b in bookings]) or "<div class='card'>No bookings yet.</div>"
    urows = "".join([f"<div class='card'><b>{u['name']}</b><p>@{u.get('username','user')}</p></div>" for u in users]) or "<div class='card'>No users yet.</div>"
    return page(f"<h3 style='margin:12px'>Admin - Bookings ({len(bookings)})</h3>{brows}<h3 style='margin:12px'>Users ({len(users)})</h3>{urows}")
@app.route("/profile/photo", methods=["POST"])
def profile_photo():
    if not request.cookies.get("registered"): return redirect("/register")
    f = request.files.get("photo")
    if f and f.filename:
        fn = "profile_" + request.cookies.get("name","user").replace(" ","_") + "_" + f.filename.replace(" ","_")
        f.save("static/uploads/"+fn)
        us = load("users.json")
        for u in us:
            if u.get("name")==request.cookies.get("name") or u.get("username")==request.cookies.get("username"):
                u["photo"]="/static/uploads/"+fn; u["pic"]="/static/uploads/"+fn
        save("users.json", us)
        r = make_response(redirect("/profile")); r.set_cookie("photo", "/static/uploads/"+fn); return r
    return redirect("/profile")
@app.route("/profile")
def profile():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest"); username = request.cookies.get("username","")
    photo = request.cookies.get("photo","")
    pic = f"<img src='{photo}' style='width:80px;height:80px;border-radius:50%;object-fit:cover'>" if photo else f"<div class='avatar' style='width:80px;height:80px;font-size:32px'>{name[:1].upper()}</div>"
    posts = load("posts.json"); mine = [p for p in posts if p.get("name")==name]
    grid = "".join([f"<img src='{p['img']}' style='width:32%;border-radius:6px;margin:2px'>" for p in mine if p.get("img")]) or "<p>No posts yet.</p>"
    uname = f"<p style='color:#666;margin:-10px 0 10px 0'>@{username}</p>" if username else ""
    return page(f"<div class='card' style='text-align:center'>{pic}<h3>{name}</h3>{uname}<form method='POST' action='/profile/photo' enctype='multipart/form-data'><input type='file' name='photo' accept='image/*'><button>Upload Profile Photo</button></form><a href='/settings'><button>Settings</button></a> <a href='/logout'><button>Logout</button></a></div><div class='card'><h3>My Posts ({len(mine)})</h3>{grid}</div>")

@app.route("/settings")
def settings():
    if not request.cookies.get("registered"): return redirect("/register")
    return page("<div class='card' style='text-align:center'><h3>Settings</h3><p>Settings page coming soon.</p><a href='/profile'><button>Back to Profile</button></a></div>")

@app.route("/logout")
def logout():
    r = make_response(redirect("/register")); r.delete_cookie("registered"); r.delete_cookie("name"); r.delete_cookie("phone"); return r
    

@app.route('/manifest.json')
def manifest():
    return app.send_static_file('manifest.json')

@app.route('/sw.js')
def sw():
    return app.send_static_file('sw.js')

@app.after_request
def add_pwa(resp):
    try:
        if resp.content_type and 'text/html' in resp.content_type:
            html = resp.get_data(as_text=True)
            if 'manifest.json' not in html:
                tags = '<link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#000000"><meta name="mobile-web-app-capable" content="yes"><link rel="apple-touch-icon" href="/static/icon-192.png"><script>if("serviceWorker" in navigator){navigator.serviceWorker.register("/sw.js");}</script>'
                resp.set_data(tags + html)
    except Exception:
        pass
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)), debug=False)
