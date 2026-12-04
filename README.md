# MinimalOmeropy

Connect to OMERO using Python and inspect image data.

Requires Python 3.12. macOS requires version 11 or later; Windows requires the Visual C++ 14 Redistributable.

### Setup

Linux:

```sh
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements_linux.txt
```

macOS:

```sh
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements_mac.txt
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements_win.txt
```

Start the notebook with `jupyter notebook`.

