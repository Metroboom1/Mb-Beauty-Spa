import re
s = open("app.py").read()
if "patch15" in s:
    print("ALREADY DONE")
else:
    if "import hashlib" not in s:
        s = s.replace("from flask import", "import hashlib\nfrom flask import", 1)
    if "COUNTRIES" not in s:
        codes = '''COUNTRIES = [("+234","Nigeria"),("+233","Ghana"),("+254","Kenya"),("+27","South Africa"),("+20","Egypt"),("+212","Morocco"),("+213","Algeria"),("+216","Tunisia"),("+251","Ethiopia"),("+256","Uganda"),("+255","Tanzania"),("+237","Cameroon"),("+225","Ivory Coast"),("+221","Senegal"),("+223","Mali"),("+226","Burkina Faso"),("+227","Niger"),("+228","Togo"),("+229","Benin"),("+232","Sierra Leone"),("+231","Liberia"),("+220","Gambia"),("+224","Guinea"),("+230","Mauritius"),("+244","Angola"),("+243","DR Congo"),("+242","Congo"),("+241","Gabon"),("+235","Chad"),("+249","Sudan"),("+211","South Sudan"),("+252","Somalia"),("+260","Zambia"),("+263","Zimbabwe"),("+264","Namibia"),("+267","Botswana"),("+261","Madagascar"),("+258","Mozambique"),("+265","Malawi"),("+250","Rwanda"),("+1","USA/Canada"),("+44","UK"),("+49","Germany"),("+33","France"),("+39","Italy"),("+34","Spain"),("+31","Netherlands"),("+32","Belgium"),("+41","Switzerland"),("+43","Austria"),("+46","Sweden"),("+47","Norway"),("+45","Denmark"),("+358","Finland"),("+353","Ireland"),("+351","Portugal"),("+30","Greece"),("+48","Poland"),("+380","Ukraine"),("+7","Russia"),("+90","Turkey"),("+966","Saudi Arabia"),("+971","UAE"),("+974","Qatar"),("+965","Kuwait"),("+973","Bahrain"),("+968","Oman"),("+962","Jordan"),("+961","Lebanon"),("+964","Iraq"),("+98","Iran"),("+972","Israel"),("+91","India"),("+92","Pakistan"),("+880","Bangladesh"),("+94","Sri Lanka"),("+977","Nepal"),("+86","China"),("+81","Japan"),("+82","South Korea"),("+65","Singapore"),("+60","Malaysia"),("+62","Indonesia"),("+63","Philippines"),("+66","Thailand"),("+84","Vietnam"),("+61","Australia"),("+64","New Zealand"),("+55","Brazil"),("+52","Mexico"),("+54","Argentina"),("+56","Chile"),("+57","Colombia"),("+51","Peru")]
def country_select():
    opts = "".join([f"<option value='{c}'>{c} {n}</option>" for c,n in COUNTRIES])
    return f"<select name='code' style='width:100%;padding:10px;margin:6px 0;border:1px solid #ddd;border-radius:6px'>{opts}</select>"
def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()
'''
        s = s.replace('app = Flask(__name__)', 'app = Flask(__name__)\n# patch15\n' + codes, 1)
    else:
        s = s.replace('app = Flask(__name__)', 'app = Flask(__name__)\n# patch15\ndef hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()', 1)
    new_register = '''@app.route("/register", methods=["GET","POST"])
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
                users.append({"name":name,"username":username,"phone":phone,"email":email,"password":hash_pw(pw)}); save("users.json", users)
                r = make_response(redirect("/home")); r.set_cookie("registered","1"); r.set_cookie("name", name); r.set_cookie("phone", phone); r.set_cookie("username", username); return r
    return page(f"<div class='card'><h3>Create Account</h3>{err}<form method='POST'><input name='name' placeholder='Full Name' required><input name='username' placeholder='Username (e.g. yungalhaji)' required><label>Country Code</label>{country_select()}<input name='phone' placeholder='Phone Number (without 0)' required><input name='email' placeholder='Gmail (optional)' type='email'><input name='password' placeholder='Password' type='password' required><input name='password2' placeholder='Confirm Password' type='password' required><button>Register</button></form><p>Already have an account? <a href='/login'>Login</a></p></div>")
'''
    s2 = re.sub(r'@app\.route\("/register".*?def register\(\):.*?(?=@app\.route\()', new_register, s, count=1, flags=re.S)
    assert s2 != s, "REGISTER NOT FOUND - no changes made"
    s = s2
    new_login = '''@app.route("/login", methods=["GET","POST"])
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
    return page(f"<div class='card' style='text-align:center'><h2>MB Beauty & Spa</h2><h3>Login</h3>{err}<form method='POST'><input name='ident' placeholder='Username / Gmail / Full Name'><label>Country Code</label>{country_select()}<input name='phone' placeholder='Phone Number (without 0)'><input name='password' placeholder='Password' type='password' required><button>Login</button></form><p>No account? <a href='/register'>Create Account</a></p></div>")
'''
    s2 = re.sub(r'@app\.route\("/login".*?def login\(\):.*?(?=@app\.route\()', new_login, s, count=1, flags=re.S)
    assert s2 != s, "LOGIN NOT FOUND - no changes made"
    s = s2
    open("app.py","w").write(s)
    print("PATCHED OK")
