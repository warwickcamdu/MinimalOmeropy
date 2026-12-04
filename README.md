# MinimalOmeropy

Connect to OMERO using Python and inspect image data.

Requires Python 3.12. macOS requires version 11 or later; Windows requires the Visual C++ 14 Redistributable.

### Setup

Linux:

```sh
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements_linux.txt
```

macOS:

```sh
python3.12 -m venv venv 
source venv/bin/activate
python -m pip install -r requirements_mac.txt
```

Windows (PowerShell):

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements_win.txt
```

Start the notebook with `jupyter notebook`.

### Maximum intensity projection

Use `mip_from_omero.py` to create a maximum intensity projection:

```sh
# Save locally as TIFF
python mip_from_omero.py USERNAME IMAGE_ID --filename projection.tif

#e.g.
python mip_from_omero.py public 178477 --filename projection.tif

# Save a new 2D image back to OMERO
python mip_from_omero.py USERNAME IMAGE_ID
```
You will be prompted to enter a password.

Use `--channel CHANNEL` and `--timepoint TIMEPOINT` to select a channel and timepoint. The default is channel 0 and timepoint 0. Use `--host` and `--port` to select a different server.

## AI declaration
Github Copilot used to craete documentation and translate error messages


