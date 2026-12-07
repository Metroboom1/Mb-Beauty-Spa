s = open("app.py").read()
if "/login" in s:
    print("ALREADY DONE")
else:
    routes = '''# patch13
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
    return page("<div class='card' style='text-align:center'><h2>Welcome to MB Beauty & Spa</h2><p>Login or create an account to continue.</p><a href='/login'><button>Login</button></a><a href='/register'><button>Create Account</button></a></div>")
'''
    anchor = '@app.route("/register"'
    assert anchor in s, "REGISTER NOT FOUND - no changes made"
    s = s.replace(anchor, routes + anchor, 1)
    # add login link on register page (safe, optional)
    s = s.replace("<button>Create Account</button>", "<button>Create Account</button><p>Already have an account? <a href='/login'>Login</a></p>", 1)
    open("app.py","w").write(s)
    print("PATCHED OK")
