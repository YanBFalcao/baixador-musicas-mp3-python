# 🎵 Baixador de Músicas — Portable em Python

## 📋 Início

| Campo | Informação |
| :--- | :--- |
| **Autor da Documentação** | Yan Falcão |
| **Data de Conclusão** | 2026-12-27 |
| **Título** | Baixador de Músicas (portable para Windows) |

## 📝 Resumo

Aplicação local em formato *portable* para **Windows** que baixa o áudio de um vídeo avulso do YouTube e converte para **MP3 (192 kbps)** no padrão `ARTISTA - MÚSICA.mp3`, com interface gráfica em `ttkbootstrap`, execução sem console e histórico em memória das 3 últimas faixas.

## 🧱 Stack & Estrutura

* **Stack:** Python 3.12, `yt-dlp[default]`, `yt-dlp-ejs`, Deno, FFmpeg/FFprobe, `tkinter`, `ttkbootstrap`, PyInstaller
* `nucleo.py` — validação de URL, sanitização de nomes, consulta e conversão para MP3
* `app.py` — interface gráfica (`560x400`), abas Download/Histórico e execução em thread
* `preparar.py` — cópia de FFmpeg, FFprobe e Deno para `recursos/`
* `construir.bat`, `iniciar.bat`, `iniciar.vbs` — automação de build e execução
* `teste.py` — teste simples do núcleo

## 🔍 Principais pontos levantados

* Rejeita playlists e domínios fora da allowlist do YouTube, reduzindo risco de downloads indesejados ou injeção de comandos (uso de `yt-dlp` como biblioteca).
* Normaliza títulos removendo ruídos comuns (`(Official Video)`, `[HD]`, `(Lyrics)`) e caracteres inválidos no Windows.
* Encerramento limpo (botão ou `X`) e histórico apenas em memória, sem gravação no registro do Windows.
* Aviso legal: uso restrito a conteúdo com permissão do usuário; verificar termos da plataforma e direitos autorais.

## 🛠️ Programas e outros utilizados

* **Python 3.12 + venv** — ambiente de desenvolvimento
* **yt-dlp / yt-dlp-ejs / Deno** — extração e resolução de desafios de JS
* **FFmpeg / FFprobe** — conversão para MP3 (192 kbps)
* **ttkbootstrap / Pillow** — tema `darkly` sobre `tkinter`
* **PyInstaller (`--onedir`, `--noconsole`)** — geração do pacote portable

## 🖼️ Imagens e Vídeos
![Interface do Baixador de Músicas em MP3](./BAIXADOR%20DE%20MUSICAS.jpg)
