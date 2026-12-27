import shutil
from pathlib import Path

destino = Path("recursos")
(destino / "ffmpeg").mkdir(parents=True, exist_ok=True)
(destino / "deno").mkdir(parents=True, exist_ok=True)

for programa, subpasta in (("ffmpeg", "ffmpeg"), ("ffprobe", "ffmpeg"), ("deno", "deno")):
    origem = shutil.which(programa)  # procura o programa no Windows
    if not origem:
        print("NÃO ACHEI:", programa)
        continue
    shutil.copy2(origem, destino / subpasta / (programa + ".exe"))
    print("OK:", programa, "<-", origem)