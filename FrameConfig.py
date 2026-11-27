#--coding: utf-8 --
#!/usr/bin/python
import platform
import os,sys
from PIL import Image, ExifTags, ImageFilter # these are needed for getting exif data from images
from PIL.ExifTags import GPSTAGS,TAGS
#############################################
#    Configuration script for FrameGeo program
#
#
#
# Set Up file search prefix depending on platform, as examples
uname=platform.uname() # tuple with (system, node, release, version, machine, processor)

if uname.system == "Windows" :
   PI3DDEMO = os.environ['HOMEPATH']+'/pi3d_demos-master'
   BUTTONS = False
   BROWSER="C:\Program Files\Google\Chrome\Application\chrome.exe"
   KEYCOMM='true'
   TEMPDIR='C:\\temp'
   PLATFORM='Windows'
   print("Running on Windows")

elif "aarch64" == uname.machine or "armv7l" == uname.machine: 
   PI3DDEMO = '/usr/local/lib/pi3d_demos' # requires copying downloaded demos from https://github.com/pi3d/pi3d_demos/archive/master.zip
   BUTTONS = True
   BROWSER='chromium-browser'
   KEYCOMM='xdotool'
   TEMPDIR='/mnt/frododata/temp'
   PLATFORM='Raspberry Pi'
   print("Running on Raspberry Pi")
   from gpiozero import Button
else :
   PI3DDEMO = '/home/victor/pi3d_demos' # assume in a Linux environment it will be located directly on user home
   BUTTONS = False
   BROWSER="chromium"
   KEYCOMM='true'
   TEMPDIR='/tmp'
   PLATFORM='Linux'
   print("Running on Linux")
   
# Default values
GEONAMESUSER = ''
DEFAULT_CONFIG_FILE = '.photo-frame'
PIC_DIR = './examples' #change this to your images default location folder
BKUP_DIR = '.backup-MarcoFotos' # This will be used to store modified or deleted image files. Must exist
CHECK_DIR_TM = 3600 # Time to check for directory changes
NUMBEROFROUNDS = 1 # number of rounds before re-fetching images 0 means after one pass
SHOW_WEATHER_TIME = 300 # time to show weather info in seconds
LOG_FILE = 'framegeo.log' # log file name
LOG_LEVEL = 'INFO' # DEBUG, INFO, WARNING, ERROR, CRITICAL
SOLAR_SERVER = 'http://bilbo.local:1880/ui'
NAMES_LIST_URL = 'http://frodo.local:8223/api/photos/list?path='
BASE_HOST_PATH = "/mnt/frodomedia"
BASE_CONTAINER_PATH = "/media"
mounts = {BASE_HOST_PATH:BASE_CONTAINER_PATH}

from pathlib import PurePosixPath

def container_to_host_path(
    container_path: str,
    container_mount: str = BASE_CONTAINER_PATH,
    host_mount: str = BASE_HOST_PATH,
) -> str:
    """Convert a container path under `container_mount` to a host path under `host_mount`."""
    mount_src = PurePosixPath(container_mount)
    mount_dst = PurePosixPath(host_mount)
    target = PurePosixPath(container_path)

    if not target.is_absolute():
        raise ValueError(f"Expected an absolute container path, got: {container_path!r}")

    if not target.is_relative_to(mount_src):
        raise ValueError(
            f"Path {container_path!r} is outside container mount {container_mount!r}"
        )

    rel_path = target.relative_to(mount_src)
    return str(mount_dst / rel_path)


from collections.abc import Mapping

def host_to_container_path(
    host_path: str,
    mounts: Mapping[str, str] | None = None,
) -> str:
    """Convert a host path to a container path using `{host_mount: container_mount}` mappings."""
    if mounts is None:
        mounts = {"/mnt/frodomedia": "/media"}

    target = PurePosixPath(host_path)
    if not target.is_absolute():
        raise ValueError(f"Expected an absolute host path, got: {host_path!r}")

    if ".." in target.parts:
        raise ValueError(f"Path traversal ('..') is not allowed: {host_path!r}")

    # Sort by most specific host mount first to handle nested mounts
    sorted_mounts = sorted(
        ((PurePosixPath(h), PurePosixPath(c)) for h, c in mounts.items()),
        key=lambda pair: len(pair[0].parts),
        reverse=True,
    )

    for host_mount, container_mount in sorted_mounts:
        if target.is_relative_to(host_mount):
            rel_path = target.relative_to(host_mount)
            return str(container_mount / rel_path)

    raise ValueError(f"Host path {host_path!r} does not match any configured mount.")



FPS = 20
FIT = True
EDGE_ALPHA = 0.5 # see background colour at edge. 1.0 would show reflection of image
BACKGROUND = (0.2, 0.2, 0.2, 1.0)
RESHUFFLE_NUM = 5 # times through before reshuffling
FONT_FILE = PI3DDEMO + '/fonts/NotoSans-Regular.ttf'

# Use your Locale for these:
CODEPOINTS = '1234567890:;ABCDEFGHIJKLMNÑOPQRSTUVWXYZ., _-/ÁÉÍÓÚabcdefghijklmnñopqrstuvwxyzáéíóú' # limit to 49 ie 7x7 grid_size
#CODEPOINTS=list(range(32,255))
MES = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
TIME_FORMAT="%d/%m/%Y %H:%M:%S"




#####################################################
# Prepare EXIF data extraction (just instance some constants)
#####################################################
EXIF_DATID = None
EXIF_ORIENTATION = None
EXIF_GPS = None
for k in ExifTags.TAGS:
  if ExifTags.TAGS[k] == 'DateTimeOriginal':
    EXIF_DATID = k
  if ExifTags.TAGS[k] == 'Orientation':
    EXIF_ORIENTATION = k
  if ExifTags.TAGS[k] == 'GPSInfo' :
    EXIF_GPS = k
