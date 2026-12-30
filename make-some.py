"""Makes the SOME vocal model for the DAW, in one go.

How to use:
 1. Put this file in the same folder as the unzipped SOME model (the folder that holds the .ckpt and config.yaml).
 2. Install Python from python.org if you don't have it (tick "Add Python to PATH").
 3. Open a terminal/command prompt in that folder and run:   python make-some.py
 4. When it finishes it has made some.js. Move some.js into the  daw/models  folder.
It downloads the SOME code and the tools it needs, so it needs the internet once and takes a while.
"""
import os, sys, glob, subprocess, zipfile, urllib.request, base64, shutil

here = os.path.dirname(os.path.abspath(__file__))

def run(*cmd, cwd=None):
    print('>', ' '.join(cmd)); subprocess.check_call(list(cmd), cwd=cwd)

ckpts = glob.glob(os.path.join(here, '**', '*.ckpt'), recursive=True)
if not ckpts:
    sys.exit('No .ckpt file found. Put make-some.py inside the unzipped model folder and run it again.')
ckpt = ckpts[0]
print('Using model:', ckpt)
if not os.path.exists(os.path.join(os.path.dirname(ckpt), 'config.yaml')):
    sys.exit('config.yaml must be in the same folder as the .ckpt. Keep both files together.')

code = os.path.join(here, '_some_code')
if not os.path.isdir(os.path.join(code, 'SOME-main')):
    os.makedirs(code, exist_ok=True)
    z = os.path.join(code, 'some.zip')
    print('Downloading the SOME code...')
    urllib.request.urlretrieve('https://github.com/openvpi/SOME/archive/refs/heads/main.zip', z)
    zipfile.ZipFile(z).extractall(code)
repo = os.path.join(code, 'SOME-main')

run(sys.executable, '-m', 'pip', 'install', 'torch')
run(sys.executable, '-m', 'pip', 'install', '-r', os.path.join(repo, 'requirements.txt'))
run(sys.executable, '-m', 'pip', 'install', 'onnx', 'onnxsim')

onnx_path = os.path.join(here, 'some.onnx')
run(sys.executable, 'export.py', '--model', ckpt, '--out', onnx_path, cwd=repo)

data = open(onnx_path, 'rb').read()
out = os.path.join(here, 'some.js')
with open(out, 'w') as f:
    f.write('window.DATA=window.DATA||{};DATA.some="' + base64.b64encode(data).decode() + '";\n')
print('\nDone. Made', out, '(%d MB)' % (len(data) // 1048576))
for cand in (os.path.join(here, 'daw', 'models'), os.path.join(here, '..', 'daw', 'models')):
    if os.path.isdir(cand):
        shutil.copy(out, cand); print('Copied some.js into', os.path.abspath(cand)); break
else:
    print('Now move some.js into the  daw/models  folder.')
