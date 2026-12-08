s = open('app.py').read()
code = '''
@app.after_request
def add_pwa(resp):
    try:
        if resp.content_type and 'text/html' in resp.content_type:
            html = resp.get_data(as_text=True)
            tags = '<link rel="manifest" href="/manifest.json"><meta name="theme-color" content="#000000"><meta name="mobile-web-app-capable" content="yes"><link rel="apple-touch-icon" href="/static/icon-192.png"><script>if("serviceWorker" in navigator){navigator.serviceWorker.register("/sw.js");}</script>'
            if '</head>' in html:
                html = html.replace('</head>', tags + '</head>', 1)
            elif '<head>' in html:
                html = html.replace('<head>', '<head>' + tags, 1)
            resp.set_data(html)
    except Exception:
        pass
    return resp
'''
if 'add_pwa' not in s:
    s = s.replace("if __name__ == '__main__':", code + "\nif __name__ == '__main__':")
    open('app.py','w').write(s)
print('OK')
