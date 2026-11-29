import urllib.request
import zipfile

url = "https://github.com/Sir-Walrus/Flips/releases/download/v198/flips-linux.zip"
urllib.request.urlretrieve(url, "/opt/flips.zip")
with zipfile.ZipFile("/opt/flips.zip") as z:
    z.extractall("/opt/flips")
print("extracted")
