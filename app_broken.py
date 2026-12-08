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

app.run(host="0.0.0.0", port=5001, debug=True)
