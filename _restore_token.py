import zlib

blob_hex = 'edb727c2a27b13fd8bc7607eaebea92ee60978bf'
obj_path = f'/opt/data/agentforce/.git/objects/{blob_hex[:2]}/{blob_hex[2:]}'

with open(obj_path, 'rb') as f:
    raw = zlib.decompress(f.read())

null_idx = raw.find(b'\x00')
content = raw[null_idx+1:]

# Extract the original first 3 lines (token, username, factory)
orig_lines = content.split(b'\n')[:3]
orig_prefix = b'\n'.join(orig_lines).decode()

print("GOT", len(orig_prefix), "bytes from git blob")

# Read current file
with open('/opt/data/agentforce/bot_config.py', 'r') as f:
    current = f.read()

# The current bot_config starts with: import os\n\ndef _read...
# We need to find the TOKEN / BOT_USERNAME / FACTORY lines and replace them
# with the originals

# Find where the config lines start
lines = current.split('\n')
new_lines = []
for line in lines:
    if line.startswith('TOKEN='):
        # Replace this and the next 2 lines with originals
        new_lines.append(orig_lines[0].decode())
        new_lines.append(orig_lines[1].decode())
        new_lines.append(orig_lines[2].decode())
        # Skip the next 2 lines since they'll be wrong
        found_token = True
    elif line.startswith('BOT_USERNAME') or line.startswith('FACTORY ='):
        if 'found_token' in dir():
            continue  # skip, already added
        new_lines.append(line)
    elif line.startswith('TUNNEL'):
        new_lines.append(line)
    else:
        new_lines.append(line)

with open('/opt/data/agentforce/bot_config.py', 'w') as f:
    f.write('\n'.join(new_lines))

# Verify
with open('/opt/data/agentforce/bot_config.py', 'rb') as f:
    for l in f.read().split(b'\n'):
        if b'TOKEN' in l:
            idx = l.find(b':')
            suffix = l[idx+1:].rstrip(b'"')
            print(f"TOKEN suffix has {len(suffix)} bytes (should be 38)")