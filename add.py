s = open('app.py').read()
code = '''
@app.route("/stories", methods=["GET","POST"])
def stories_page():
    if not request.cookies.get("registered"): return redirect("/register")
    name = request.cookies.get("name","Guest")
    try:
        stories = load("stories.json")
    except:
        stories = []
    if request.method == "POST":
        f = request.files.get("story")
        if f and f.filename:
            fn = "story_" + name.replace(" ","_") + "_" + f.filename.replace(" ","_")
            f.save("static/uploads/" + fn)
            stories.insert(0, {"name": name, "img": "/static/uploads/" + fn})
            try:
                save("stories.json", stories)
            except:
                import json; open("stories.json","w").write(json.dumps(stories))
        return redirect("/stories")
    imgs = "".join([f"<div class='card'><p><b>{x.get('name','')}</b></p><img src='{x.get('img','')}' style='width:100%;border-radius:12px'></div>" for x in stories]) or "<p>No stories yet. Upload the first one!</p>"
    form = "<div class='card'><h3>Add Story</h3><form method='POST' enctype='multipart/form-data'><input type='file' name='story' accept='image/*'><button>Upload Story</button></form></div>"
    return page(form + imgs)

'''
marker = 'if __name__ == "__main__":'
assert marker in s and "/stories" not in s
open('app.py','w').write(s.replace(marker, code + marker))
print("stories added")
