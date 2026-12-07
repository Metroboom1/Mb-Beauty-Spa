s = open("app.py").read()
if "patch19" in s:
    print("ALREADY DONE")
else:
    s = s.replace('app = Flask(__name__)', 'app = Flask(__name__)\n# patch19', 1)
    # remove Country Code + Phone fields from login form
    old = "<label>Country Code</label>{country_select()}<input name='phone' placeholder='Phone Number (without 0)'>"
    assert old in s, "LOGIN FORM NOT FOUND - no changes made"
    s = s.replace(old, "", 1)
    # ident field now Username only
    old = "placeholder='Username / Gmail / Full Name'"
    assert old in s, "PLACEHOLDER NOT FOUND - no changes made"
    s = s.replace(old, "placeholder='Username'", 1)
    open("app.py","w").write(s)
    print("PATCHED OK")
