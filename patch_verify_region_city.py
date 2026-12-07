code = open("app.py").read()

# 1) Add Region and City inputs under Username in the form
old = """<input type='text' name='username' placeholder='Username' required><br><br>"""
new = """<input type='text' name='username' placeholder='Username' required><br><br>
    <input type='text' name='region' placeholder='Region' required><br><br>
    <input type='text' name='city' placeholder='City' required><br><br>"""
if old in code and "name='region'" not in code:
    code = code.replace(old, new, 1)
    print("Form inputs added: 1 replacement(s)")
else:
    print("Form inputs already added or not found")

# 2) Save Region and City when the form is submitted
old2 = """f"Username: {request.form.get('username','')}\\n\""""
new2 = """f"Username: {request.form.get('username','')}\\n"
            f"Region: {request.form.get('region','')}\\n"
            f"City: {request.form.get('city','')}\\n\""""
if old2 in code and "Region: {request.form.get('region'" not in code:
    code = code.replace(old2, new2, 1)
    print("Save code added: 1 replacement(s)")
else:
    print("Save code already added or not found")

open("app.py", "w").write(code)
print("Done!")
