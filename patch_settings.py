code = open("app.py").read()

# 1) Insert Settings button under Upload Profile Photo, above Logout
old = "<button>Upload Profile Photo</button></form><a href='/logout'>"
new = "<button>Upload Profile Photo</button></form><a href='/settings'><button>Settings</button></a><a href='/logout'>"
count = code.count(old)
code = code.replace(old, new)
print(f"Settings button inserted: {count} replacement(s)")

# 2) Add a simple /settings route before the app.run block
route = """
@app.route('/settings')
def settings():
    return page("<div class='card'><h3>Settings</h3><p>Settings page coming soon.</p><a href='/profile'><button>Back to Profile</button></a></div>")

"""
if "/settings" not in code.split("def settings")[0][-200:]:
    if "if __name__" in code:
        code = code.replace("if __name__", route + "if __name__", 1)
        print("Settings route added")
    else:
        code = code + route
        print("Settings route appended")

open("app.py", "w").write(code)
print("Done!")
