code = open('app.py').read()
old = "<a href='/logout'><button>Logout</button></a>"
new = "<a href='/settings'><button>Settings</button></a> <a href='/logout'><button>Logout</button></a>"
assert code.count(old) == 1, "Logout button not found exactly once"
code = code.replace(old, new)
route = '''
@app.route("/settings")
def settings():
    if not request.cookies.get("registered"): return redirect("/register")
    return page("<div class='card' style='text-align:center'><h3>Settings</h3><p>Settings page coming soon.</p><a href='/profile'><button>Back to Profile</button></a></div>")
'''
code = code.replace('@app.route("/logout")', route + '\n@app.route("/logout")', 1)
open('app.py','w').write(code)
print("OK - Settings button added")
