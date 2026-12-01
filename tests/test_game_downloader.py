from importlib.machinery import SourceFileLoader
from pathlib import Path
m=SourceFileLoader("downloader",str(Path(__file__).resolve().parents[1]/"linux/droi-game-downloader")).load_module()
assert m.app_id("https://store.steampowered.com/app/620/Portal_2/")=="620"
assert m.app_id("620")=="620"
for bad in ("0","-1","https://example.com/app/620","4294967296"):
    try: m.app_id(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
args=m.command("DepotDownloader","620","windows",16,"qr","",True)
assert "-qr" in args and "-validate" in args and "-password" not in args
assert args[args.index("-max-downloads")+1]=="16"
assert m.SHA256=="d9fb612ccebc1db8eeea3b4045d2221ec70431381393ce908fb72f01d4f9c812"
assert m.SIZE==32026406
assert m.TAG=="DepotDownloader_3.4.0"
src=Path(__file__).resolve().parents[1].joinpath("linux/droi-game-downloader").read_text()
assert "hashlib.sha256" in src and "digest!=SHA256" in src
print("Droi Game Downloader arguments passed")
