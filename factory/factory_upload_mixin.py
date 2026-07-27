"""Domain mixin for FactoryHandler."""
import os, json, time, secrets, re
import urllib.request, urllib.parse


class UploadMixin:
    def serve_upload_page(self):
        """Serve the image/file upload tab so the user can send files to the agent."""
        UPLOAD_PAGE = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Green Touch — Upload</title>
<style>
:root{--bg:#03050a;--surface:rgba(10,14,23,0.85);--border:rgba(255,255,255,0.1);--text:#e8e8ed;--muted:#8b93a7;--green:#22c55e;--blue:#3b82f6}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;background:var(--bg);color:var(--text);min-height:100vh;
background-image:radial-gradient(circle at 20% 10%,rgba(34,197,94,0.08),transparent 40%),radial-gradient(circle at 80% 90%,rgba(59,130,246,0.06),transparent 40%)}
.wrap{max-width:760px;margin:0 auto;padding:40px 24px}
.brand{display:flex;align-items:center;gap:12px;font-weight:800;font-size:20px;margin-bottom:6px}
.brand .mark{width:36px;height:36px;border-radius:9px;background:linear-gradient(135deg,var(--green),#15803d);display:flex;align-items:center;justify-content:center;font-size:18px}
.brand small{display:block;font-size:11px;font-weight:500;color:var(--muted)}
h1{font-size:26px;font-weight:800;letter-spacing:-0.02em;margin:18px 0 6px}
.sub{color:var(--muted);font-size:14px;margin-bottom:24px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:24px}
.drop{border:2px dashed var(--border);border-radius:12px;padding:36px;text-align:center;cursor:pointer;transition:all .2s}
.drop:hover{border-color:rgba(34,197,94,0.5);background:rgba(34,197,94,0.05)}
.drop.drag{border-color:var(--green);background:rgba(34,197,94,0.1)}
.drop .ic{font-size:40px}
.drop p{color:var(--muted);margin-top:8px;font-size:14px}
#file{display:none}
.btn{width:100%;margin-top:16px;padding:13px;background:linear-gradient(135deg,var(--green),#15803d);color:#fff;border:none;border-radius:10px;font-weight:700;font-size:15px;cursor:pointer}
.btn:disabled{opacity:.5;cursor:not-allowed}
label.f{display:block;font-size:12px;color:var(--muted);margin:14px 0 6px}
input[type=text]{width:100%;padding:11px;background:var(--bg);color:var(--text);border:1px solid var(--border);border-radius:8px;font-family:inherit;font-size:13px}
.gallery{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:12px;margin-top:24px}
.g-item{border:1px solid var(--border);border-radius:10px;overflow:hidden;background:var(--surface)}
.g-item img{width:100%;height:90px;object-fit:cover;display:block}
.g-item .meta{padding:6px 8px;font-size:11px;color:var(--muted);word-break:break-all}
.g-item a{color:var(--blue);text-decoration:none}
.status{margin-top:14px;font-size:13px;min-height:18px}
.ok{color:var(--green)}.err{color:#ef4444}
.hint{font-size:12px;color:var(--muted);margin-top:10px;line-height:1.5}
</style></head>
<body><div class="wrap">
<div class="brand"><span class="mark">🏗️</span><div>Green Touch<small>File Upload</small></div></div>
<h1>Send me a file</h1>
<div class="sub">Upload an image or document — it lands in the agent's uploads folder and I can use it (e.g. your proposal letterhead photo).</div>
<div class="card">
  <div class="drop" id="drop"><div class="ic">📤</div><p><b>Click to choose</b> or drag &amp; drop<br>PNG · JPG · GIF · WEBP · PDF · DOC · up to 15MB</p></div>
  <input type="file" id="file" accept="image/*,.pdf,.doc,.docx,.txt,.csv,.json,.xlsx,.zip" multiple>
  <label class="f">Note (optional — tells me what this is for)</label>
  <input type="text" id="note" placeholder="e.g. proposal letterhead photo">
  <button class="btn" id="up">Upload →</button>
  <div class="status" id="status"></div>
  <div class="hint">Files are stored on the server under the uploads directory. After uploading, tell me in chat what to do with it.</div>
</div>
<h2 style="font-size:16px;margin-top:30px">Uploaded</h2>
<div class="gallery" id="gallery"><span style="color:var(--muted);font-size:13px">Loading…</span></div>
</div>
<script>
const drop=document.getElementById('drop'),file=document.getElementById('file'),up=document.getElementById('up'),status=document.getElementById('status'),note=document.getElementById('note'),gallery=document.getElementById('gallery');
drop.onclick=()=>file.click();
drop.ondragover=e=>{e.preventDefault();drop.classList.add('drag')};
drop.ondragleave=()=>drop.classList.remove('drag');
drop.ondrop=e=>{e.preventDefault();drop.classList.remove('drag');file.files=e.dataTransfer.files;};
function loadGallery(){fetch('/api/uploads').then(r=>r.json()).then(d=>{gallery.innerHTML=d.files.length?d.files.map(f=>{
  const isImg=/\\.(png|jpe?g|gif|webp)$/i.test(f.name);
  return `<div class="g-item">${isImg?`<img src="${f.url}" alt="${f.name}">`:`<div style="height:90px;display:flex;align-items:center;justify-content:center;font-size:28px">📄</div>`}<div class="meta"><a href="${f.url}" target="_blank" rel="noopener">${f.name}</a><br>${f.size}</div></div>`}).join(''):'<span style="color:var(--muted);font-size:13px">No uploads yet</span>';}).catch(()=>gallery.innerHTML='<span style="color:#ef4444;font-size:13px">Could not load</span>');}
up.onclick=()=>{const f=file.files;if(!f.length){status.innerHTML='<span class="err">Choose a file first</span>';return;}
  const fd=new FormData();for(const x of f)fd.append('file',x);if(note.value)fd.append('note',note.value);
  up.disabled=true;status.innerHTML='Uploading…';
  fetch('/api/upload',{method:'POST',body:fd}).then(r=>r.json()).then(d=>{up.disabled=false;if(d.ok){status.innerHTML=`<span class="ok">✓ ${d.saved.length} file(s) saved</span>`;file.value='';note.value='';loadGallery();}else{status.innerHTML=`<span class="err">${d.error||'Upload failed'}</span>`;}}).catch(e=>{up.disabled=false;status.innerHTML=`<span class="err">${e}</span>`;});};
loadGallery();
</script></body></html>'''
        content = UPLOAD_PAGE.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)
    def handle_uploads_list(self):
        """Return list of uploaded files (for the gallery)."""
        files = []
        try:
            for fn in sorted(os.listdir(UPLOAD_DIR), reverse=True):
                p = os.path.join(UPLOAD_DIR, fn)
                if os.path.isfile(p):
                    sz = os.path.getsize(p)
                    if sz < 1024:
                        s = '%d B' % sz
                    elif sz < 1024 * 1024:
                        s = '%.1f KB' % (sz / 1024)
                    else:
                        s = '%.1f MB' % (sz / 1024 / 1024)
                    files.append({'name': fn, 'size': s, 'url': '/uploads/' + fn})
        except Exception:
            pass
        self.send_json({'files': files})
    def serve_uploaded_file(self):
        """Serve a previously uploaded file from UPLOAD_DIR (path-traversal safe)."""
        rel = self.path[len('/uploads/'):].split('?')[0]
        rel = urllib.parse.unquote(rel)
        # prevent path traversal
        safe = os.path.basename(rel)
        if not safe or safe != rel:
            self.send_error(400, 'Invalid path')
            return
        p = os.path.join(UPLOAD_DIR, safe)
        if not os.path.isfile(p):
            self.send_error(404, 'Not found')
            return
        ext = os.path.splitext(safe)[1].lower()
        mime = {
            '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
            '.gif': 'image/gif', '.webp': 'image/webp', '.svg': 'image/svg+xml',
            '.pdf': 'application/pdf', '.txt': 'text/plain', '.csv': 'text/csv',
            '.json': 'application/json', '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.zip': 'application/zip'
        }.get(ext, 'application/octet-stream')
        try:
            with open(p, 'rb') as f:
                data = f.read()
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(data)
        except Exception:
            self.send_error(500)
    def handle_upload(self):
        """Accept multipart file uploads and save them to UPLOAD_DIR.
        Does NOT use the removed `cgi` module (Python 3.13+). Parses the
        multipart body manually."""
        import email
        ctype = self.headers.get('Content-Type', '')
        if not ctype.startswith('multipart/form-data'):
            self.send_json({'ok': False, 'error': 'Expected multipart/form-data'}, 400)
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_UPLOAD_BYTES:
            self.send_json({'ok': False, 'error': 'Invalid or too-large payload'}, 400)
            return
        try:
            raw = self.rfile.read(length)
        except Exception as e:
            self.send_json({'ok': False, 'error': 'Read failed: %s' % e}, 400)
            return
        # email needs the Content-Type (with boundary) to split the body
        full = ('Content-Type: %s\r\n\r\n' % ctype).encode() + raw
        # Parse each part using email.message_from_bytes on the whole body
        msg = email.message_from_bytes(full)
        saved = []
        # Walk all parts (handles nested multipart)
        stack = [msg]
        while stack:
            part = stack.pop()
            if part.is_multipart():
                stack.extend(part.get_payload())
                continue
            disp = part.get('Content-Disposition', '')
            if 'filename=' not in disp:
                continue
            # extract filename
            import re as _re
            m = _re.search(r'filename="?([^";]+)"?', disp)
            if not m:
                continue
            fname = os.path.basename(m.group(1))
            ext = os.path.splitext(fname)[1].lower()
            if ext not in ALLOWED_UPLOAD_EXT:
                self.send_json({'ok': False, 'error': 'File type not allowed: %s' % ext}, 400)
                return
            payload = part.get_payload(decode=True)
            if payload is None:
                continue
            safe = _re.sub(r'[^a-zA-Z0-9._-]', '_', fname)
            dest = os.path.join(UPLOAD_DIR, safe)
            if os.path.exists(dest):
                dest = os.path.join(UPLOAD_DIR, '%d_%s' % (int(time.time()), safe))
            try:
                with open(dest, 'wb') as out:
                    out.write(payload)
                saved.append(os.path.basename(dest))
            except Exception as e:
                self.send_json({'ok': False, 'error': 'Write failed: %s' % e}, 500)
                return
        if not saved:
            self.send_json({'ok': False, 'error': 'No valid file received'}, 400)
            return
        self.send_json({'ok': True, 'saved': saved, 'dir': UPLOAD_DIR})

