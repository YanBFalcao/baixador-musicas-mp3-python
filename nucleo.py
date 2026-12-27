import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp

HOSTS_VALIDOS = {"youtube.com", "www.youtube.com", "m.youtube.com",
                 "music.youtube.com", "youtu.be"}

# Trechos "de ruído" entre parênteses/colchetes: (Official Video), [HD], (Lyrics)...
RUIDO_PARENTESES = re.compile(
    r"[\(\[][^\)\]]*\b(official|oficial|video|vídeo|audio|áudio|lyrics?|letra|hd|4k|hq|visualizer|clipe)\b[^\)\]]*[\)\]]",
    re.IGNORECASE,
)
# Ruído solto no final: "... OFFICIAL VIDEO"
RUIDO_FINAL = re.compile(
    r"\s*[-|]?\s*(official\s+(hd\s+)?(music\s+)?(video|audio)|video\s+oficial|clipe\s+oficial)\s*$",
    re.IGNORECASE,
)


def pasta_base():
    if getattr(sys, "frozen", False):  # rodando como .exe
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).parent


def validar_url(url):
    p = urlparse(url.strip())
    if p.scheme not in ("http", "https") or p.hostname not in HOSTS_VALIDOS:
        raise ValueError("Link inválido: use um link do YouTube.")
    if p.path.startswith("/playlist"):
        raise ValueError("Playlists não são suportadas.")
    return url.strip()


def limpar_nome(texto):
    texto = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", texto)
    return texto.strip(" .")[:150]


def limpar_titulo(texto):
    texto = RUIDO_PARENTESES.sub("", texto)
    texto = RUIDO_FINAL.sub("", texto)
    texto = re.sub(r"\s{2,}", " ", texto)
    return texto.strip(" -|")


def montar_nome(info):
    artista = info.get("artist") or info.get("uploader") or ""
    artista = artista.split(",")[0].replace(" - Topic", "")
    artista = re.sub(r"vevo$", "", artista, flags=re.IGNORECASE).strip()

    musica = limpar_titulo(info.get("track") or info.get("title") or "")

    if info.get("artist") and info.get("track"):
        nome = f"{artista} - {musica}"
    elif " - " in musica or not artista:
        nome = musica  # o título já traz "Artista - Música"
    else:
        nome = f"{artista} - {musica}"  # título sem artista: usa o canal

    return limpar_nome(nome).upper() or "SEM TITULO"


def baixar(url, pasta):
    url = validar_url(url)
    base = {"noplaylist": True, "quiet": True}

    with yt_dlp.YoutubeDL(base) as ydl:
        info = ydl.extract_info(url, download=False)

    nome = montar_nome(info)
    opcoes = {
        **base,
        "format": "bestaudio/best",
        "paths": {"home": str(pasta)},
        "outtmpl": nome.replace("%", "%%") + ".%(ext)s",
        "postprocessors": [{"key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "192"}],
    }

    local = pasta_base() / "ffmpeg"
    if local.exists():
        opcoes["ffmpeg_location"] = str(local)

    with yt_dlp.YoutubeDL(opcoes) as ydl:
        ydl.download([url])
    return nome + ".mp3"