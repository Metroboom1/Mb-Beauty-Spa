import hashlib
from flask import Flask, request, redirect, make_response
import json, time, os
app = Flask(__name__)
def _user_photo(name="", username=""):
    try:
        users = load("users.json")
        for u in users:
            if username and u.get("username") == username and u.get("photo"):
                return u.get("photo")
        for u in users:
            if name and u.get("name") == name and u.get("photo"):
                return u.get("photo")
    except:
        pass
    try:
        if username and username == request.cookies.get("username",""):
            return request.cookies.get("photo","")
    except:
        pass
    return ""

def _avatar_html(name="", username="", size=38):
    ph = _user_photo(name, username)
    if ph:
        return f"<img src='{ph}' style='width:{size}px;height:{size}px;border-radius:50%;object-fit:cover'>"
    ini = (name[:1].upper() if name else "?")
    return f"<div class='avatar' style='width:{size}px;height:{size}px'>{ini}</div>"


def save_upload(file_obj, fn):
    import os, base64
    os.makedirs("static/uploads", exist_ok=True)
    try:
        data = file_obj.read()
    except:
        data = b""
    try:
        with open("static/uploads/"+fn, "wb") as out:
            out.write(data)
    except:
        pass
    if _DB_URL and data:
        try:
            conn = _db_conn(); cur = conn.cursor()
            cur.execute("INSERT INTO kv_store(k,v) VALUES(%s,%s) ON CONFLICT(k) DO UPDATE SET v=EXCLUDED.v", ("file:"+fn, base64.b64encode(data).decode()))
            conn.commit(); conn.close()
        except Exception as e:
            print("file db save error:", e)

@app.route("/static/uploads/<path:fn>")
def serve_upload_db(fn):
    import os, base64
    from flask import send_file, Response, abort
    local = "static/uploads/"+fn
    if os.path.exists(local):
        return send_file(local)
    if _DB_URL:
        try:
            conn = _db_conn(); cur = conn.cursor()
            cur.execute("SELECT v FROM kv_store WHERE k=%s", ("file:"+fn,))
            row = cur.fetchone(); conn.close()
            if row:
                data = base64.b64decode(row[0])
                ext = fn.rsplit(".",1)[-1].lower() if "." in fn else "jpg"
                mime = "image/png" if ext=="png" else "image/jpeg"
                return Response(data, mimetype=mime)
        except Exception as e:
            print("file db load error:", e)
    abort(404)



# === AUTO SAVE ALL DATA ===
import os, json, shutil, datetime
os.makedirs("data", exist_ok=True)
os.makedirs("backups", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

def save_all_data():
    files = ["users.json","posts.json","messages.json","verification_requests.txt","settings.json","groups.json","stories.json"]
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    for f in files:
        if os.path.exists(f):
            shutil.copy(f, f"data/{f}")
            shutil.copy(f, f"backups/{stamp}_{f}")
    return True

def load_all_data():
    for f in ["users.json","posts.json","messages.json","settings.json","groups.json","stories.json"]:
        if not os.path.exists(f) and os.path.exists(f"data/{f}"):
            shutil.copy(f"data/{f}", f)
    if not os.path.exists("verification_requests.txt") and os.path.exists("data/verification_requests.txt"):
        shutil.copy("data/verification_requests.txt", "verification_requests.txt")

load_all_data()
try:
    save_all_data()
except:
    pass

@app.after_request
def auto_save_after(response):
    try:
        save_all_data()
    except:
        pass
    return response
# === END AUTO SAVE ===

# patch19
# patch18
# patch16
# patch15
COUNTRIES = [("+234","Nigeria"),("+233","Ghana"),("+254","Kenya"),("+27","South Africa"),("+20","Egypt"),("+212","Morocco"),("+213","Algeria"),("+216","Tunisia"),("+251","Ethiopia"),("+256","Uganda"),("+255","Tanzania"),("+237","Cameroon"),("+225","Ivory Coast"),("+221","Senegal"),("+223","Mali"),("+226","Burkina Faso"),("+227","Niger"),("+228","Togo"),("+229","Benin"),("+232","Sierra Leone"),("+231","Liberia"),("+220","Gambia"),("+224","Guinea"),("+230","Mauritius"),("+244","Angola"),("+243","DR Congo"),("+242","Congo"),("+241","Gabon"),("+235","Chad"),("+249","Sudan"),("+211","South Sudan"),("+252","Somalia"),("+260","Zambia"),("+263","Zimbabwe"),("+264","Namibia"),("+267","Botswana"),("+261","Madagascar"),("+258","Mozambique"),("+265","Malawi"),("+250","Rwanda"),("+1","USA/Canada"),("+44","UK"),("+49","Germany"),("+33","France"),("+39","Italy"),("+34","Spain"),("+31","Netherlands"),("+32","Belgium"),("+41","Switzerland"),("+43","Austria"),("+46","Sweden"),("+47","Norway"),("+45","Denmark"),("+358","Finland"),("+353","Ireland"),("+351","Portugal"),("+30","Greece"),("+48","Poland"),("+380","Ukraine"),("+7","Russia"),("+90","Turkey"),("+966","Saudi Arabia"),("+971","UAE"),("+974","Qatar"),("+965","Kuwait"),("+973","Bahrain"),("+968","Oman"),("+962","Jordan"),("+961","Lebanon"),("+964","Iraq"),("+98","Iran"),("+972","Israel"),("+91","India"),("+92","Pakistan"),("+880","Bangladesh"),("+94","Sri Lanka"),("+977","Nepal"),("+86","China"),("+81","Japan"),("+82","South Korea"),("+65","Singapore"),("+60","Malaysia"),("+62","Indonesia"),("+63","Philippines"),("+66","Thailand"),("+84","Vietnam"),("+61","Australia"),("+64","New Zealand"),("+55","Brazil"),("+52","Mexico"),("+54","Argentina"),("+56","Chile"),("+57","Colombia"),("+51","Peru")]
def country_select():
    opts = "".join([f"<option value='{c}'>{c} {n}</option>" for c,n in COUNTRIES])
    return f"<select name='code' style='width:100%;padding:10px;margin:6px 0;border:1px solid #ddd;border-radius:6px'>{opts}</select>"
def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()

WHATSAPP = "2340000000000"
os.makedirs("static/uploads", exist_ok=True)
import os as _os
_DB_URL = _os.environ.get("DATABASE_URL", "")
def _db_conn():
    import psycopg2
    conn = psycopg2.connect(_DB_URL, sslmode="require")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS kv_store (k TEXT PRIMARY KEY, v TEXT)")
    conn.commit()
    return conn
def load(f):
    if _DB_URL:
        try:
            conn = _db_conn(); cur = conn.cursor()
            cur.execute("SELECT v FROM kv_store WHERE k=%s", (f,))
            row = cur.fetchone(); conn.close()
            return json.loads(row[0]) if row else []
        except Exception as e:
            print("DB load error:", e); return []
    try: return json.load(open(f))
    except: return []
def save(f, d):
    if _DB_URL:
        try:
            conn = _db_conn(); cur = conn.cursor()
            cur.execute("INSERT INTO kv_store(k,v) VALUES(%s,%s) ON CONFLICT(k) DO UPDATE SET v=EXCLUDED.v", (f, json.dumps(d)))
            conn.commit(); conn.close(); return
        except Exception as e:
            print("DB save error:", e)
    json.dump(d, open(f, "w"))
def page(body, title="MB Beauty & Spa"):
    name = request.cookies.get("name","")
    if not request.cookies.get("registered"):
        return f"<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial;margin:0;background:#fafafa}}header{{background:linear-gradient(45deg,#d62976,#962fbf);color:#fff;padding:24px;text-align:center}}input,button,select,textarea{{width:100%;padding:12px;margin:6px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}}button{{background:#0095f6;color:#fff;border:none;font-weight:bold}}.card{{background:#fff;margin:14px;padding:16px;border-radius:12px;border:1px solid #dbdbdb}}</style><header><h1>Welcome to MB Beauty & Spa</h1><p style='font-family:cursive;font-size:24px'>Your beauty is our concern</p></header>{body}"
    _me = name or "Guest"
    _now = time.time()
    try:
        _all = load("stories.json")
    except:
        _all = []
    _fresh = [x for x in _all if _now - x.get("time", _now) < 86400]
    _mine = [x for x in _fresh if x.get("name") == _me]
    if _mine:
        _latest = _mine[0]
        you_circle = f"<a href='/story/{_me}' style='text-decoration:none;color:#000'><div class='story'><div class='ring'><img src='{_latest['img']}' style='width:56px;height:56px;border-radius:50%;object-fit:cover'></div>You</div></a>"
    else:
        you_circle = f"<div class='story'><div class='ring'>{_avatar_html(name, request.cookies.get('username',''), 56)}</div>You</div>"
    return f"""<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial;margin:0;background:#fafafa;padding-bottom:75px}}a{{text-decoration:none;color:#000}}.top{{background:#fff;border-bottom:1px solid #dbdbdb;padding:10px 14px;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;z-index:9}}.logo{{font-family:cursive;font-size:26px}}.stories{{display:flex;gap:14px;overflow-x:auto;padding:12px;background:#fff;border-bottom:1px solid #dbdbdb}}.story{{text-align:center;font-size:12px;min-width:60px}}.ring{{width:56px;height:56px;border-radius:50%;background:linear-gradient(45deg,#feda75,#d62976,#962fbf);color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:bold;margin:auto}}.card{{background:#fff;border:1px solid #dbdbdb;border-radius:12px;margin:12px;padding:12px}}.avatar{{width:38px;height:38px;border-radius:50%;background:linear-gradient(45deg,#feda75,#d62976,#962fbf);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:bold}}.row{{display:flex;align-items:center;gap:10px}}img.post{{width:100%;border-radius:8px;margin:10px 0}}input,button,select,textarea{{width:100%;padding:11px;margin:6px 0;border:1px solid #ddd;border-radius:8px;box-sizing:border-box}}button{{background:#0095f6;color:#fff;border:none;font-weight:bold}}.like{{background:none;color:#000;width:auto;padding:4px;font-size:18px}}.nav{{position:fixed;bottom:0;left:0;right:0;background:#fff;border-top:1px solid #dbdbdb;display:flex;justify-content:space-around;padding:8px;font-size:12px;text-align:center}}.price{{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #eee}}</style><div class='top'><span class='logo'>MB Beauty & Spa</span><span>Hi, {name}</span></div><div class='stories'><div class='story'><div class='ring'>M</div>MB Spa</div>{you_circle}<div class='story'><div class='ring'>H</div>Hair</div><div class='story'><div class='ring'>N</div>Nails</div><div class='story'><div class='ring'>S</div>Skin</div></div>{body}<div class='nav'><a href='/home'>Home</a><a href='/friends'>Friends</a><a href='/upload'>Upload</a><a href='/inbox'>Inbox</a><a href='/profile'>Profile</a></div>"""

def toggle_post_like(posts, i):
    # Username from cookie - same as line 190 uses. Owner CAN like, max 1 per user.
    me = request.cookies.get("username", "") or request.cookies.get("user", "") or ""
    if not me:
        me = "guest_" + str(abs(hash((request.remote_addr or "") + (request.headers.get("User-Agent") or ""))) % 100000000)
    liked_by = posts[i].get("liked_by")
    if not isinstance(liked_by, list):
        liked_by = []
    liked_by = list(dict.fromkeys(liked_by))
    if me in liked_by:
        liked_by.remove(me)
    else:
        liked_by.append(me)
    posts[i]["liked_by"] = liked_by
    posts[i]["likes"] = len(liked_by)


def like_btn_style(p):
    me = request.cookies.get("username", "") or ""
    liked = me in (p.get("liked_by") or []) if me else False
    bg = "#e0245e" if liked else "#ffffff"
    fg = "#ffffff" if liked else "#111111"
    bc = "#e0245e" if liked else "#cccccc"
    return f"width:auto;min-width:90px;max-width:150px;display:block;float:left;background:{bg};color:{fg};border:1px solid {bc};border-radius:20px;padding:6px 16px;cursor:pointer;"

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
                fn = f.filename.replace(" ","_"); save_upload(f, fn); img = "/static/uploads/"+fn
            if txt or img: posts.insert(0, {"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt,"img":img,"likes":0,"comments":[]}); save("posts.json", posts)
        elif a == "like":
            i = int(request.form.get("idx","0"))
            if 0 <= i < len(posts): toggle_post_like(posts, i); save("posts.json", posts)
        elif a == "comment":
            i = int(request.form.get("idx","0")); txt = request.form.get("text","").strip()
            if txt and 0 <= i < len(posts): posts[i]["comments"].append({"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt}); save("posts.json", posts)
        return redirect("/")
    cards = ""
    umap = {u["name"]: u for u in load("users.json")}
    for i,p in enumerate(posts):
        comments = "".join([f"<p style='margin:4px 0'><b>{c['name']}</b> {c['text']}</p>" for c in p.get("comments",[])])
        img = f"<img class='post' src='{p['img']}'>" if p.get("img") else ""
        cards += f"<div class='card'><div class='row'>{_avatar_html(p['name'], p.get('username',''))}<b>{p['name']}</b></div>{img}<p>{p['text']}</p><form method='POST' style='display:inline'><input type='hidden' name='action' value='like'><input type='hidden' name='idx' value='{i}'><button class='like'>❤️ {p.get('likes',0)}</button></form>{comments}<form method='POST'><input type='hidden' name='action' value='comment'><input type='hidden' name='idx' value='{i}'><input name='text' placeholder='Add a comment...'><button>Post Comment</button></form></div>"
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
    posts = load("posts.json"); name = request.cookies.get("name","Guest")
    if request.method == "POST":
        a = request.form.get("action"); idx = request.form.get("idx","")
        try: i = int(idx)
        except: i = -1
        if a == "like" and 0 <= i < len(posts):
            toggle_post_like(posts, i); save("posts.json", posts)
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
        delete_btn = ""
        if p.get("name") == name:
            own = f"<form method='POST'><input type='hidden' name='action' value='edit'><input type='hidden' name='idx' value='{i}'><input name='text' value='{p['text']}'><button>Edit</button></form>"
            delete_btn = f"<form method='POST'><input type='hidden' name='action' value='delete'><input type='hidden' name='idx' value='{i}'><button style='width:auto;min-width:90px;max-width:150px;display:block;float:right;background:#e41e3f;color:#ffffff;border:none;border-radius:20px;padding:6px 16px;cursor:pointer;'>Delete</button></form>"
        users_all = load("users.json"); au = {u["name"]: u for u in users_all}.get(p["name"], {}) or {u.get("username",""): u for u in users_all}.get(p.get("username",""), {}); uph = _user_photo(p.get("name",""), p.get("username","")) or au.get("photo",""); av = f'<img src="{uph}" style="width:36px;height:36px;border-radius:50%;object-fit:cover">' if uph else f'<div class="avatar">{p["name"][:1].upper()}</div>'; un = p.get("username") or au.get("username",""); ushow = f'<div style="color:#888;font-size:12px">@{un}</div>' if un else ""
        cards += f"<div class='card'><div class='row'>{av}<div><b>{p['name']}</b>{ushow}</div></div>{img}<p>{p['text']}</p><form method='POST'><input type='hidden' name='action' value='like'><input type='hidden' name='idx' value='{i}'><button style='{like_btn_style(p)}'>Like ({p.get('likes',0)})</button></form>{delete_btn}<div style='clear:both'></div>{comments}<form method='POST'><input type='hidden' name='action' value='comment'><input type='hidden' name='idx' value='{i}'><input name='text' placeholder='Add a comment...'><button>Comment</button></form>{own}</div>"
    if not cards: cards = "<div class='card'>No posts yet. Tap Upload to post!</div>"
    return page(f"<h3 style='margin:12px'>Home</h3>{cards}<div class='card'><a href='/services'><button>Services & Prices</button></a><a href='/book'><button>Book Appointment</button></a><a href='/search'><button>Search Users</button></a><a href='/admin'><button>Admin</button></a></div>")
@app.route("/friends")
def friends():
    if not request.cookies.get("registered"): return redirect("/register")
    users = load("users.json"); name = request.cookies.get("name","")
    rows = "".join([f"<a href='/chat'><div class='chatrow'>{_avatar_html(u['name'], u.get('username',''))}<div><b>{u['name']}</b><div class='preview'>@{u.get('username','user')}</div></div></div></a>" for u in users if u["name"] != name]) or "<div class='card'>No friends yet.</div>"
    return page(f"<h3 style='margin:12px'>Friends</h3>{rows}")
@app.route("/upload", methods=["GET","POST"])
def upload():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest")
    if request.method == "POST":
        txt = request.form.get("text","").strip(); img = ""
        f = request.files.get("photo")
        if f and f.filename:
            fn = f.filename.replace(" ","_"); save_upload(f, fn); img = "/static/uploads/"+fn
        if txt or img:
            posts = load("posts.json"); posts.insert(0, {"name":name,"username":request.cookies.get("username",""),"photo":request.cookies.get("photo",""),"text":txt,"img":img,"likes":0,"comments":[]}); save("posts.json", posts)
        return redirect("/home")
    return page("<div class='card'><h3>Upload Post</h3><form method='POST' enctype='multipart/form-data'><input name='text' placeholder='Write a caption...'><input type='file' name='photo' accept='image/*'><button>Upload</button></form></div><div class='card'><h3>Upload to Story</h3><form method='POST' action='/stories' enctype='multipart/form-data'><input type='file' name='photo' accept='image/*'><button>Upload Story</button></form></div>")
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
    rows = "".join([f"<div class='chatrow'>{_avatar_html(u['name'], u.get('username',''))}<div><b>{u['name']}</b><div class='preview'>@{u.get('username','user')}</div></div></div>" for u in found]) or "<div class='card'>No users found.</div>"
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
        save_upload(f, fn)
        users = load("users.json")
        uname = request.cookies.get("username","")
        for u in users:
            if u.get("username") == uname:
                u["photo"] = "/static/uploads/"+fn
        save("users.json", users)
        r = make_response(redirect("/profile")); r.set_cookie("photo", "/static/uploads/"+fn); return r
    return redirect("/profile")
@app.route("/profile")
def profile():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest"); username = request.cookies.get("username","")
    photo = _user_photo(name, request.cookies.get("username","")) or request.cookies.get("photo","")
    pic = f"<img src='{photo}' style='width:80px;height:80px;border-radius:50%;object-fit:cover'>" if photo else f"<div class='avatar' style='width:80px;height:80px;font-size:32px'><img src='/static/uploads/profile_YuNg_Alhaji_Lumii_20260307_123233437.jpg' style='width:56px;height:56px;border-radius:50%;object-fit:cover'></div>"
    posts = load("posts.json"); mine = [p for p in posts if p.get("name")==name]
    grid = "".join([f"<img src='{p['img']}' style='width:32%;border-radius:6px;margin:2px'>" for p in mine if p.get("img")]) or "<p>No posts yet.</p>"
    uname = f"<p style='color:#666;margin:-10px 0 10px 0'>@{username}</p>" if username else ""
    return page(f"<div class='card' style='text-align:center'>{pic}<h3>{name}</h3>{uname}<form method='POST' action='/profile/photo' enctype='multipart/form-data'><input type='file' name='photo' accept='image/*'><button>Upload Profile Photo</button></form><a href='/settings'><button>Settings</button></a><a href='/logout'><button>Logout</button></a></div><div class='card'><h3>My Posts ({len(mine)})</h3>{grid}</div>")
@app.route("/logout")
def logout():
    r = make_response(redirect("/register")); r.delete_cookie("registered"); r.delete_cookie("name"); r.delete_cookie("phone"); return r

@app.route("/stories", methods=["GET","POST"])
def stories_page():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest")
    try:
        stories = load("stories.json")
    except:
        stories = []
    stories = [x for x in stories if time.time() - x.get("time", time.time()) < 86400]
    if request.method == "POST":
        f = request.files.get("story") or request.files.get("photo")
        if f and f.filename:
            fn = "story_" + name.replace(" ","_") + "_" + f.filename.replace(" ","_")
            save_upload(f, fn)
            stories.insert(0, {"name": name, "img": "/static/uploads/" + fn, "time": time.time()})
            try:
                save("stories.json", stories)
            except:
                import json; open("stories.json","w").write(json.dumps(stories))
        return redirect("/stories")
    imgs = "".join([f"<div class='card'><p><b>{x.get('name','')}</b></p><img src='{x.get('img','')}' style='width:100%;border-radius:12px'></div>" for x in stories]) or "<p>No stories yet. Upload the first one!</p>"
    form = "<div class='card'><h3>Add Story</h3><form method='POST' enctype='multipart/form-data'><input type='file' name='story' accept='image/*'><button>Upload Story</button></form></div>"
    return page(form + imgs)


@app.route("/story/<who>")
def story_view(who):
    try:
        stories = load("stories.json")
    except:
        stories = []
    now = time.time()
    mine = [x for x in stories if x.get("name") == who and now - x.get("time", now) < 86400]
    if not mine:
        return page("<div class='card'><h3>No story</h3><p>This story has expired or does not exist.</p><a href='/'>Back home</a></div>")
    imgs = "".join(f"<img src='{x['img']}' style='width:100%;border-radius:12px;margin:10px 0'>" for x in mine)
    return page(f"<div class='card'><h3>{who}'s Story</h3>{imgs}<a href='/'>Close</a></div>")


# ===== STORY TIMER + RESHARE INFO (ADDED SAFELY) =====
@app.route("/api/stories/list")
def api_stories_list():
    stories = _load_json("stories.json", [])
    now = time.time()
    fresh = [s for s in stories if now - s.get("time", now) < 86400]
    seen = []
    for s in fresh:
        if s.get("name") not in seen:
            seen.append(s.get("name"))
    return {"owners": seen, "stories": fresh}

@app.route("/api/story/info/<owner>")
def api_story_info(owner):
    stories = _load_json("stories.json", [])
    now = time.time()
    fresh = [s for s in stories if now - s.get("time", now) < 86400 and s.get("name") == owner]
    if not fresh:
        return {"found": False}
    s = fresh[0]
    return {"found": True, "name": s.get("name"), "img": s.get("img"), "reshared_from": s.get("reshared_from", ""), "caption": s.get("caption", "")}

@app.after_request
def inject_story_timer(resp):
    try:
        if resp.content_type and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "</body>" in html and "story-timer-injected" not in html:
                js = """
<div id="story-timer-injected">
  <div id="progressWrap" style="position:fixed;top:0;left:0;right:0;height:4px;background:rgba(255,255,255,.3);z-index:10000;display:none">
    <div id="progressBar" style="height:100%;width:0%;background:white;transition:none"></div>
  </div>
  <div id="originalBadge" style="position:fixed;top:12px;left:12px;z-index:10000;background:rgba(0,0,0,.6);color:white;padding:6px 10px;border-radius:20px;font-size:13px;font-family:sans-serif;display:none"></div>
</div>
<script>
(function(){
  // Only run on story viewer pages: /story/<name> or /s1 /s2 etc
  let path = window.location.pathname;
  let isStory = path.startsWith('/story/') || /^\/s\d+$/.test(path);
  if(!isStory) return;

  document.getElementById('progressWrap').style.display = 'block';

  let owner = path.split('/').pop();
  // For /s1 style pages, try to get owner from page title/text
  if(/^s\d+$/.test(owner)){
    let t = document.body.innerText.match(/([A-Za-z0-9_ ]+)'s Story/);
    if(t) owner = t[1].trim();
  }

  const DURATION = 10000; // 10 seconds
  let remaining = DURATION;
  let lastTick = Date.now();
  let paused = false;
  let timerId = null;
  let ownersList = [];

  // Show "Reshared from @OriginalUser" if this story was reshared
  fetch('/api/story/info/' + encodeURIComponent(owner))
    .then(r => r.json())
    .then(d => {
      if(d.found && d.reshared_from){
        let b = document.getElementById('originalBadge');
        b.innerText = '🔄 Reshared from @' + d.reshared_from;
        b.style.display = 'block';
      }
    }).catch(()=>{});

  // Get list of story owners for auto-advance
  fetch('/api/stories/list')
    .then(r => r.json())
    .then(d => { ownersList = d.owners || []; })
    .catch(()=>{});

  function goNext(){
    if(ownersList.length > 0){
      let idx = ownersList.indexOf(owner);
      if(idx >= 0 && idx < ownersList.length - 1){
        window.location.href = '/story/' + encodeURIComponent(ownersList[idx+1]);
        return;
      }
    }
    // No next story -> go home
    window.location.href = '/';
  }

  function tick(){
    if(paused) return;
    let now = Date.now();
    remaining -= (now - lastTick);
    lastTick = now;

    let pct = Math.max(0, Math.min(100, ((DURATION - remaining) / DURATION) * 100));
    document.getElementById('progressBar').style.width = pct + '%';

    if(remaining <= 0){
      clearInterval(timerId);
      goNext();
    }
  }

  timerId = setInterval(tick, 50);

  function pauseStory(e){
    // Don't pause when tapping buttons/inputs in the social bar
    if(e.target.closest('#social-bar-injected')) return;
    paused = true;
  }
  function resumeStory(){
    if(!paused) return;
    paused = false;
    lastTick = Date.now(); // resume from last count, no jump
  }

  // Hold to pause - touch + mouse
  document.addEventListener('touchstart', pauseStory, {passive:true});
  document.addEventListener('touchend', resumeStory);
  document.addEventListener('touchcancel', resumeStory);
  document.addEventListener('mousedown', pauseStory);
  document.addEventListener('mouseup', resumeStory);
  document.addEventListener('mouseleave', resumeStory);
})();
</script>
"""
                html = html.replace("</body>", js + "</body>")
                resp.set_data(html)
    except Exception as e:
        print("timer inject error", e)
    return resp
# ===== END STORY TIMER =====


# ===== LIKE TOGGLE v2 - ONE LIKE PER USER (ADDED SAFELY) =====
def _get_current_user(req_data=None):
    # Try every common session key your app might use
    for k in ["user", "username", "name", "current_user", "logged_in_user"]:
        if session.get(k):
            return str(session.get(k))
    if req_data and req_data.get("me"):
        return str(req_data.get("me"))
    # Fallback header from frontend localStorage
    if request.headers.get("X-App-User"):
        return request.headers.get("X-App-User")
    return "Guest"

@app.route("/api/v2/story/like", methods=["POST"])
def api_v2_story_like():
    data_req = request.get_json(silent=True) or {}
    owner = data_req.get("owner", "")
    me = _get_current_user(data_req)
    if not owner:
        return {"ok": False, "likes": 0, "liked": False}
    data = _load_json("story_likes.json", {})
    users = data.get(owner, [])
    # Remove duplicates just in case old data has them
    users = list(dict.fromkeys(users))
    if me in users:
        users.remove(me)
        liked = False
    else:
        users.append(me)
        liked = True
    data[owner] = users
    _save_json("story_likes.json", data)
    return {"ok": True, "likes": len(users), "liked": liked, "users": users}

@app.route("/api/v2/story/like/status/<owner>")
def api_v2_story_like_status(owner):
    me = _get_current_user()
    # also allow ?me=username from frontend
    if request.args.get("me"):
        me = request.args.get("me")
    data = _load_json("story_likes.json", {})
    users = list(dict.fromkeys(data.get(owner, [])))
    return {"likes": len(users), "liked": me in users, "users": users}

@app.route("/api/v2/post/like", methods=["POST"])
def api_v2_post_like():
    data_req = request.get_json(silent=True) or {}
    img = data_req.get("img", "")
    me = _get_current_user(data_req)
    if not img:
        return {"ok": False, "likes": 0, "liked": False}
    data = _load_json("post_likes.json", {})
    users = list(dict.fromkeys(data.get(img, [])))
    if me in users:
        users.remove(me)
        liked = False
    else:
        users.append(me)
        liked = True
    data[img] = users
    _save_json("post_likes.json", data)
    return {"ok": True, "likes": len(users), "liked": liked, "users": users}

@app.route("/api/v2/post/like/status")
def api_v2_post_like_status():
    img = request.args.get("img", "")
    me = request.args.get("me") or _get_current_user()
    data = _load_json("post_likes.json", {})
    users = list(dict.fromkeys(data.get(img, [])))
    return {"likes": len(users), "liked": me in users, "users": users}

@app.after_request
def inject_like_toggle_ui(resp):
    try:
        if resp.content_type and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "</body>" in html and "like-toggle-v2" not in html:
                js = """
<div id="like-toggle-v2"></div>
<script>
(function(){
  // Get a stable user id for this device/browser if not logged in
  function getMe(){
    let me = localStorage.getItem('app_username');
    if(!me){
      me = localStorage.getItem('guest_id');
      if(!me){
        me = 'guest_' + Math.random().toString(36).slice(2,9);
        localStorage.setItem('guest_id', me);
      }
    }
    return me;
  }
  const ME = getMe();

  // --- STORY LIKE (override old likeStory) ---
  window.likeStory = async function(){
    let btn = document.querySelector('#social-bar-injected button');
    if(btn) btn.disabled = true;
    let owner = window.location.pathname.split('/').pop();
    if(/^s\d+$/.test(owner)){
      let t = document.body.innerText.match(/([A-Za-z0-9_ ]+)'s Story/);
      if(t) owner = t[1].trim();
    }
    try{
      let r = await fetch('/api/v2/story/like', {
        method:'POST',
        headers:{'Content-Type':'application/json','X-App-User':ME},
        body: JSON.stringify({owner: owner, me: ME})
      });
      let d = await r.json();
      let countEl = document.getElementById('likeCount');
      if(countEl) countEl.innerText = d.likes; // real number from server
      if(btn) btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
    }catch(e){}
    if(btn) setTimeout(()=>btn.disabled=false, 300);
  };

  // On story page load, show correct heart + real count
  let path = window.location.pathname;
  if(path.startsWith('/story/') || /^\/s\d+$/.test(path)){
    let owner = path.split('/').pop();
    if(/^s\d+$/.test(owner)){
      let t = document.body.innerText.match(/([A-Za-z0-9_ ]+)'s Story/);
      if(t) owner = t[1].trim();
    }
    fetch('/api/v2/story/like/status/' + encodeURIComponent(owner) + '?me=' + encodeURIComponent(ME))
      .then(r=>r.json()).then(d=>{
        let countEl = document.getElementById('likeCount');
        if(countEl) countEl.innerText = d.likes;
        let btn = document.querySelector('#social-bar-injected button');
        if(btn) btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
      }).catch(()=>{});
  }

  // --- POST LIKES on home feed ---
  // Add a like button under each post image if not already there
  document.querySelectorAll('img').forEach(function(img){
    let src = img.getAttribute('src') || '';
    // Skip story circles / profile pics (small images)
    if(img.width && img.width < 100) return;
    if(src.includes('profile_')) return;
    if(img.dataset.likeAdded) return;
    img.dataset.likeAdded = '1';

    let bar = document.createElement('div');
    bar.style.cssText = 'display:flex;gap:8px;align-items:center;padding:6px 4px;font-family:sans-serif';
    bar.innerHTML = `<button style="font-size:20px;border:none;background:none;cursor:pointer">🤍 <span>0</span></button>`;
    img.insertAdjacentElement('afterend', bar);
    let btn = bar.querySelector('button');
    let span = bar.querySelector('span');

    // load real count
    fetch('/api/v2/post/like/status?img=' + encodeURIComponent(src) + '&me=' + encodeURIComponent(ME))
      .then(r=>r.json()).then(d=>{
        span.innerText = d.likes;
        btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
      }).catch(()=>{});

    btn.onclick = async function(){
      btn.disabled = true;
      let r = await fetch('/api/v2/post/like', {
        method:'POST',
        headers:{'Content-Type':'application/json','X-App-User':ME},
        body: JSON.stringify({img: src, me: ME})
      });
      let d = await r.json();
      span.innerText = d.likes;
      btn.firstChild.textContent = d.liked ? '❤️ ' : '🤍 ';
      setTimeout(()=>btn.disabled=false, 300);
    };
  });
})();
</script>
"""
                html = html.replace("</body>", js + "</body>")
                resp.set_data(html)
    except Exception as e:
        print("like toggle inject error", e)
    return resp
# ===== END LIKE TOGGLE v2 =====


# ===== POST LIKE FIX v3 - OWNER CAN LIKE, MAX 1 PER USER =====
@app.route("/api/v3/post/like_toggle", methods=["POST"])
def api_v3_post_like_toggle():
    data_req = request.get_json(silent=True) or {}
    post_key = str(data_req.get("post_key", "")).strip()
    me = _get_current_user(data_req)
    if not post_key:
        return {"ok": False, "likes": 0, "liked": False}

    store = _load_json("post_likes_v3.json", {})
    if post_key not in store:
        # Seed from old likes count in posts.json so the number doesn't reset to 0
        legacy = 0
        posts = _load_json("posts.json", [])
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo")]
                    if post_key in vals or any(post_key in v for v in vals if v):
                        try:
                            legacy = int(p.get("likes", 0))
                        except:
                            legacy = 0
                        break
        elif isinstance(posts, dict):
            p = posts.get(post_key, {})
            if isinstance(p, dict):
                try:
                    legacy = int(p.get("likes", 0))
                except:
                    legacy = 0
        store[post_key] = {"base": legacy, "users": []}

    entry = store[post_key]
    users = list(dict.fromkeys(entry.get("users", [])))  # dedupe, max 1 per user
    base = int(entry.get("base", 0))

    # NOTE: No owner check here - post owner CAN like their own post
    if me in users:
        users.remove(me)
        liked = False
    else:
        users.append(me)
        liked = True

    entry["users"] = users
    entry["base"] = base
    store[post_key] = entry
    _save_json("post_likes_v3.json", store)

    total = base + len(users)

    # Keep posts.json in sync so old pages show the real total
    try:
        posts = _load_json("posts.json", [])
        changed = False
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo")]
                    if post_key in vals or any(post_key in v for v in vals if v):
                        p["likes"] = total
                        p["liked_by"] = users
                        changed = True
        if changed:
            _save_json("posts.json", posts)
    except Exception as e:
        print("sync posts likes error", e)

    return {"ok": True, "likes": total, "liked": liked, "users": users}

@app.route("/api/v3/post/like_status")
def api_v3_post_like_status():
    post_key = request.args.get("post_key", "")
    me = request.args.get("me") or _get_current_user()
    store = _load_json("post_likes_v3.json", {})
    if post_key not in store:
        # Show legacy count before first toggle
        legacy = 0
        posts = _load_json("posts.json", [])
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo")]
                    if post_key in vals or any(post_key in v for v in vals if v):
                        try:
                            legacy = int(p.get("likes", 0))
                        except:
                            legacy = 0
                        break
        return {"likes": legacy, "liked": False, "users": []}
    entry = store[post_key]
    users = list(dict.fromkeys(entry.get("users", [])))
    total = int(entry.get("base", 0)) + len(users)
    return {"likes": total, "liked": me in users, "users": users}

@app.after_request
def inject_post_like_fix(resp):
    return resp
    try:
        if resp.content_type and "text/html" in resp.content_type:
            html = resp.get_data(as_text=True)
            if "</body>" in html and "post-like-fix-v3" not in html:
                js = """
<div id="post-like-fix-v3"></div>
<script>
(function(){
  function getMe(){
    let me = localStorage.getItem('app_username');
    if(!me){
      me = localStorage.getItem('guest_id');
      if(!me){
        me = 'guest_' + Math.random().toString(36).slice(2,9);
        localStorage.setItem('guest_id', me);
      }
    }
    return me;
  }
  const ME = getMe();

  function findPostKey(el){
    // 1) from href like /like/123 or /like/filename.jpg
    let href = el.getAttribute('href') || '';
    let m = href.match(/like\/(.+)$/);
    if(m) return decodeURIComponent(m[1]);
    // 2) from onclick
    let oc = el.getAttribute('onclick') || '';
    m = oc.match(/like[^'"]*['"]([^'"]+)['"]/);
    if(m) return m[1];
    // 3) from parent form action
    let form = el.closest('form');
    if(form){
      let act = form.getAttribute('action') || '';
      m = act.match(/like\/(.+)$/);
      if(m) return decodeURIComponent(m[1]);
      let hidden = form.querySelector('input[type=hidden]');
      if(hidden && hidden.value) return hidden.value;
    }
    // 4) from nearest post image above the button
    let container = el.closest('div');
    for(let i=0;i<6 && container;i++){
      let img = container.querySelector('img');
      if(img && img.getAttribute('src')) return img.getAttribute('src');
      container = container.parentElement;
    }
    // 5) fallback: previous image in document
    let imgs = Array.from(document.querySelectorAll('img'));
    let before = imgs.filter(im => im.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING);
    if(before.length) return before[before.length-1].getAttribute('src');
    return window.location.pathname;
  }

  // Find the old blue "Like (4)" buttons/links
  document.querySelectorAll('a, button, input[type=submit]').forEach(function(el){
    let txt = (el.innerText || el.value || '').trim();
    if(!/^Like\s*\(\d+\)/i.test(txt)) return;
    if(el.dataset.v3Fixed) return;
    el.dataset.v3Fixed = '1';

    let postKey = findPostKey(el);

    // Load real status
    fetch('/api/v3/post/like_status?post_key=' + encodeURIComponent(postKey) + '&me=' + encodeURIComponent(ME))
      .then(r=>r.json()).then(d=>{
        el.innerText = (d.liked ? '❤️ Liked (' : 'Like (') + d.likes + ')';
      }).catch(()=>{});

    el.addEventListener('click', async function(e){
      e.preventDefault();
      e.stopPropagation();
      el.style.pointerEvents = 'none';
      try{
        let r = await fetch('/api/v3/post/like_toggle', {
          method:'POST',
          headers:{'Content-Type':'application/json','X-App-User':ME},
          body: JSON.stringify({post_key: postKey, me: ME})
        });
        let d = await r.json();
        el.innerText = (d.liked ? '❤️ Liked (' : 'Like (') + d.likes + ')';
      }catch(err){}
      setTimeout(()=>{ el.style.pointerEvents='auto'; }, 300);
    }, true);
  });
})();
</script>
"""
                html = html.replace("</body>", js + "</body>")
                resp.set_data(html)
    except Exception as e:
        print("post like fix inject error", e)
    return resp
# ===== END POST LIKE FIX v3 =====


# ===== LIKE FINAL FIX v4 - SERVER SIDE TOGGLE, BLOCKS OLD COUNTER =====
@app.before_request
def block_old_like_counter():
    return None
    # Only intercept old like routes, not our new API routes
    if request.path.startswith("/api/"):
        return None
    # Old routes look like /like/<id>, /like_post/<id>, /post/like/<id>
    if "like" not in request.path.lower():
        return None

    # Get post key = last part of URL, or form/json field
    post_key = request.path.rstrip("/").split("/")[-1]
    if post_key in ("like", "like_post", ""):
        post_key = request.form.get("post_id") or request.form.get("id") or request.args.get("id") or ""
    post_key = str(post_key).strip()
    if not post_key:
        return None

    me = _get_current_user(request.form.to_dict() if request.form else {})
    # If still Guest, use IP + user-agent as stable id so same person can't multi-like
    if me == "Guest":
        me = "user_" + str(abs(hash((request.remote_addr or "") + (request.headers.get("User-Agent") or ""))) % 100000000)

    store = _load_json("post_likes_final.json", {})
    users = list(dict.fromkeys(store.get(post_key, [])))

    # Toggle: owner CAN like, max 1 per user
    if me in users:
        users.remove(me)
    else:
        users.append(me)

    store[post_key] = users
    _save_json("post_likes_final.json", store)
    total = len(users)

    # Sync posts.json so the blue button shows the REAL total
    try:
        posts = _load_json("posts.json", [])
        if isinstance(posts, list):
            for p in posts:
                if isinstance(p, dict):
                    vals = [str(p.get(k, "")) for k in ("id", "img", "image", "file", "filename", "photo", "name")]
                    if post_key in vals or any(post_key in v for v in vals if v) or str(posts.index(p)) == post_key:
                        p["likes"] = total
                        p["liked_by"] = users
            _save_json("posts.json", posts)
        elif isinstance(posts, dict) and post_key in posts:
            posts[post_key]["likes"] = total
            posts[post_key]["liked_by"] = users
            _save_json("posts.json", posts)
    except Exception as e:
        print("like final sync error", e)

    # Go back to previous page instead of running old increment code
    return redirect(request.referrer or "/")
# ===== END LIKE FINAL FIX v4 =====


@app.route('/settings')
def settings():
    return page("<div class='card'><h3>Settings</h3><p>Settings page coming soon.</p><a href='/verify'><button>Verify Me</button></a><a href='/profile'><button>Back to Profile</button></a></div>")


@app.route('/verify', methods=['GET', 'POST'])
def verify():
    if request.method == 'POST':
        data = (
            f"Full Name: {request.form.get('full_name','')}\n"
            f"Username: {request.form.get('username','')}\n"
            f"Region/State: {request.form.get('region','')}\n"
            f"City: {request.form.get('city','')}\n"
            f"Email: {request.form.get('email','')}\n"
            f"Phone: {request.form.get('country_code','')} {request.form.get('phone','')}\n"
            f"ID Type: {request.form.get('id_type','')}\n"
            f"ID Number: {request.form.get('id_number','')}\n"
            f"Reason: {request.form.get('reason','')}\n"
            f"---\n"
        )
        open('verification_requests.txt', 'a').write(data)
        return page("<div class='card'><h3>Verify Me</h3><p>Verification request sent successfully. We will review it soon.</p><a href='/settings'><button>Back to Settings</button></a></div>")
    form = """
    <div class='card'>
    <h3>Verify Me</h3>
    <p>Fill in every detail below to send a verification request.</p>
    <form method='POST' action='/verify'>
    <input type='text' name='full_name' placeholder='Full Name' required><br><br>
    <input type='text' name='username' placeholder='Username' required><br><br>
    <select name='region' required><option value=''>Region/State - Select Country</option><option value='Nigeria'>Nigeria</option><option value='United States'>United States</option><option value='United Kingdom'>United Kingdom</option><option value='Ghana'>Ghana</option><option value='South Africa'>South Africa</option><option value='Kenya'>Kenya</option><option value='India'>India</option><option value='Pakistan'>Pakistan</option><option value='Bangladesh'>Bangladesh</option><option value='Canada'>Canada</option><option value='Australia'>Australia</option><option value='Germany'>Germany</option><option value='France'>France</option><option value='Spain'>Spain</option><option value='Italy'>Italy</option><option value='Netherlands'>Netherlands</option><option value='Belgium'>Belgium</option><option value='Sweden'>Sweden</option><option value='Norway'>Norway</option><option value='Denmark'>Denmark</option><option value='Finland'>Finland</option><option value='Ireland'>Ireland</option><option value='Portugal'>Portugal</option><option value='Poland'>Poland</option><option value='Turkey'>Turkey</option><option value='Saudi Arabia'>Saudi Arabia</option><option value='United Arab Emirates'>United Arab Emirates</option><option value='Qatar'>Qatar</option><option value='Kuwait'>Kuwait</option><option value='Egypt'>Egypt</option><option value='Morocco'>Morocco</option><option value='Algeria'>Algeria</option><option value='Tunisia'>Tunisia</option><option value='Ethiopia'>Ethiopia</option><option value='Uganda'>Uganda</option><option value='Tanzania'>Tanzania</option><option value='Cameroon'>Cameroon</option><option value='Ivory Coast'>Ivory Coast</option><option value='Senegal'>Senegal</option><option value='Mali'>Mali</option><option value='Burkina Faso'>Burkina Faso</option><option value='Niger'>Niger</option><option value='Chad'>Chad</option><option value='Angola'>Angola</option><option value='Zambia'>Zambia</option><option value='Zimbabwe'>Zimbabwe</option><option value='Botswana'>Botswana</option><option value='Namibia'>Namibia</option><option value='Mozambique'>Mozambique</option><option value='Madagascar'>Madagascar</option><option value='China'>China</option><option value='Japan'>Japan</option><option value='South Korea'>South Korea</option><option value='Indonesia'>Indonesia</option><option value='Malaysia'>Malaysia</option><option value='Singapore'>Singapore</option><option value='Thailand'>Thailand</option><option value='Vietnam'>Vietnam</option><option value='Philippines'>Philippines</option><option value='Brazil'>Brazil</option><option value='Mexico'>Mexico</option><option value='Argentina'>Argentina</option><option value='Chile'>Chile</option><option value='Colombia'>Colombia</option><option value='Peru'>Peru</option><option value='Venezuela'>Venezuela</option><option value='Russia'>Russia</option><option value='Ukraine'>Ukraine</option><option value='Other'>Other</option></select><br><br>
    <input type='text' name='city' placeholder='City' required><br><br>
    <input type='email' name='email' placeholder='Email Address' required><br><br>
    <select name='country_code' required><option value=''>Country Code</option><option value='+234'>+234 Nigeria</option><option value='+1'>+1 United States</option><option value='+44'>+44 United Kingdom</option><option value='+233'>+233 Ghana</option><option value='+27'>+27 South Africa</option><option value='+254'>+254 Kenya</option><option value='+91'>+91 India</option><option value='+92'>+92 Pakistan</option><option value='+880'>+880 Bangladesh</option><option value='+61'>+61 Australia</option><option value='+49'>+49 Germany</option><option value='+33'>+33 France</option><option value='+34'>+34 Spain</option><option value='+39'>+39 Italy</option><option value='+31'>+31 Netherlands</option><option value='+32'>+32 Belgium</option><option value='+46'>+46 Sweden</option><option value='+47'>+47 Norway</option><option value='+45'>+45 Denmark</option><option value='+358'>+358 Finland</option><option value='+353'>+353 Ireland</option><option value='+351'>+351 Portugal</option><option value='+48'>+48 Poland</option><option value='+90'>+90 Turkey</option><option value='+966'>+966 Saudi Arabia</option><option value='+971'>+971 United Arab Emirates</option><option value='+974'>+974 Qatar</option><option value='+965'>+965 Kuwait</option><option value='+20'>+20 Egypt</option><option value='+212'>+212 Morocco</option><option value='+213'>+213 Algeria</option><option value='+216'>+216 Tunisia</option><option value='+251'>+251 Ethiopia</option><option value='+256'>+256 Uganda</option><option value='+255'>+255 Tanzania</option><option value='+237'>+237 Cameroon</option><option value='+225'>+225 Ivory Coast</option><option value='+221'>+221 Senegal</option><option value='+223'>+223 Mali</option><option value='+226'>+226 Burkina Faso</option><option value='+227'>+227 Niger</option><option value='+235'>+235 Chad</option><option value='+244'>+244 Angola</option><option value='+260'>+260 Zambia</option><option value='+263'>+263 Zimbabwe</option><option value='+267'>+267 Botswana</option><option value='+264'>+264 Namibia</option><option value='+258'>+258 Mozambique</option><option value='+261'>+261 Madagascar</option><option value='+86'>+86 China</option><option value='+81'>+81 Japan</option><option value='+82'>+82 South Korea</option><option value='+62'>+62 Indonesia</option><option value='+60'>+60 Malaysia</option><option value='+65'>+65 Singapore</option><option value='+66'>+66 Thailand</option><option value='+84'>+84 Vietnam</option><option value='+63'>+63 Philippines</option><option value='+55'>+55 Brazil</option><option value='+52'>+52 Mexico</option><option value='+54'>+54 Argentina</option><option value='+56'>+56 Chile</option><option value='+57'>+57 Colombia</option><option value='+51'>+51 Peru</option><option value='+58'>+58 Venezuela</option><option value='+7'>+7 Russia</option></select><br><br><input type='text' name='phone' placeholder='Phone Number' required><br><br>
    <select name='id_type' required>
    <option value=''>Select ID Type</option>
    <option value='National ID'>National ID</option>
    <option value='International Passport'>International Passport</option>
    <option value='Driver License'>Driver License</option>
    <option value='Voter Card'>Voter Card</option>
    </select><br><br>
    <input type='text' name='id_number' placeholder='ID Number' required><br><br>
    <textarea name='reason' placeholder='Why do you want to be verified?' required></textarea><br><br>
    <button>Send Verification Request</button>
    </form>
    <a href='/settings'><button>Back to Settings</button></a>
    </div>
    """
    return page(form)





@app.route('/manifest.json')
def manifest_route():
    return app.send_static_file('manifest.json')

@app.route('/sw.js')
def sw_route():
    return app.send_static_file('sw.js')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
