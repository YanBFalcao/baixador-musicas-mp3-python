import os
import sys

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import re
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import ttkbootstrap as ttk

from nucleo import baixar, validar_url


class App(ttk.Window):
    def __init__(self):
        super().__init__(themename="darkly")
        self.title("Baixador de Músicas")
        self.geometry("560x400")
        self.resizable(False, False)
        self.place_window_center()
        self.protocol("WM_DELETE_WINDOW", self.encerrar)  # clicar no X encerra

        self.historico = []   # só em memória: some ao fechar
        self.baixando = False
        self.var_tela = tk.StringVar(value="download")

        self._criar_cabecalho()
        self._criar_rodape()
        self._criar_tela_download()
        self._criar_tela_historico()
        self.mostrar()

    # ---------- montagem da janela ----------
    def _criar_cabecalho(self):
        topo = ttk.Frame(self, padding=(24, 20, 24, 12))
        topo.pack(fill="x")

        textos = ttk.Frame(topo)
        textos.pack(side="left")
        ttk.Label(textos, text="Baixador de Músicas",
                  font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(textos, text="Baixe músicas do YouTube em MP3",
                  bootstyle="secondary").pack(anchor="w")

        nav = ttk.Frame(topo)
        nav.pack(side="right", anchor="n")
        for texto, valor in (("Download", "download"), ("Histórico", "historico")):
            ttk.Radiobutton(nav, text=texto, value=valor, variable=self.var_tela,
                            command=self.mostrar, width=10,
                            bootstyle="outline-toolbutton").pack(side="left", padx=(6, 0))

        ttk.Separator(self).pack(fill="x", padx=24)

    def _criar_rodape(self):
        rodape = ttk.Frame(self, padding=(24, 10, 24, 20))
        rodape.pack(side="bottom", fill="x")
        ttk.Button(rodape, text="Encerrar programa", bootstyle="danger-outline",
                   command=self.encerrar).pack(side="right")

    def _criar_tela_download(self):
        f = ttk.Frame(self, padding=(24, 16))

        card = ttk.Labelframe(f, text=" Link da música ", padding=16)
        card.pack(fill="x")

        self.var_url = tk.StringVar()
        entrada = ttk.Entry(card, textvariable=self.var_url, font=("Segoe UI", 10))
        entrada.pack(fill="x", pady=(0, 14), ipady=4)
        entrada.bind("<Return>", lambda e: self.clicar_download())

        botoes = ttk.Frame(card)
        botoes.pack(fill="x")
        self.btn_limpar = ttk.Button(botoes, text="Limpar campos", width=16,
                                     bootstyle="secondary-outline", command=self.limpar)
        self.btn_limpar.pack(side="left")
        self.btn_download = ttk.Button(botoes, text="Download", bootstyle="success",
                                       command=self.clicar_download)
        self.btn_download.pack(side="left", fill="x", expand=True, padx=(10, 0))

        self.barra = ttk.Progressbar(f, mode="determinate", bootstyle="success")
        self.barra.pack(fill="x", pady=(22, 8))
        self.lbl_status = ttk.Label(f, text="Cole um link e clique em Download.",
                                    bootstyle="secondary", wraplength=500)
        self.lbl_status.pack(anchor="w")
        self.tela_download = f

    def _criar_tela_historico(self):
        f = ttk.Frame(self, padding=(24, 16))
        card = ttk.Labelframe(f, text=" Últimas músicas baixadas ", padding=16)
        card.pack(fill="x")
        self.linhas_hist = [ttk.Label(card, text="", wraplength=480, justify="left")
                            for _ in range(3)]
        for linha in self.linhas_hist:
            linha.pack(anchor="w", pady=4)
        self.tela_historico = f
        self._atualizar_historico()

    def mostrar(self):
        self.tela_download.pack_forget()
        self.tela_historico.pack_forget()
        alvo = self.tela_download if self.var_tela.get() == "download" else self.tela_historico
        alvo.pack(fill="both", expand=True)

    # ---------- apoio ----------
    def _status(self, texto, estilo="secondary"):
        self.lbl_status.configure(text=texto, bootstyle=estilo)

    def _atualizar_historico(self):
        if not self.historico:
            self.linhas_hist[0].configure(text="Nenhuma música baixada ainda.",
                                          bootstyle="secondary")
            for linha in self.linhas_hist[1:]:
                linha.configure(text="")
            return
        for i, linha in enumerate(self.linhas_hist):
            if i < len(self.historico):
                linha.configure(text=f"♪  {self.historico[i]}", bootstyle="light")
            else:
                linha.configure(text="")

    # ---------- ações ----------
    def limpar(self):
        self.var_url.set("")
        self.barra["value"] = 0
        self._status("Cole um link e clique em Download.")

    def clicar_download(self):
        if self.baixando:
            return
        url = self.var_url.get()
        try:
            validar_url(url)  # avisa do erro antes de pedir a pasta
        except ValueError as erro:
            messagebox.showwarning("Atenção", str(erro))
            return

        pasta = filedialog.askdirectory(title="Escolha onde salvar a música")
        if not pasta:
            return

        self.baixando = True
        self.btn_download.config(state="disabled")
        self.btn_limpar.config(state="disabled")
        self.barra.configure(mode="indeterminate")
        self.barra.start(12)
        self._status("Baixando... aguarde.", "info")
        threading.Thread(target=self._trabalho, args=(url, pasta), daemon=True).start()

    def _trabalho(self, url, pasta):  # roda em segundo plano (thread)
        try:
            nome = baixar(url, pasta)
            self.after(0, self._sucesso, nome)
        except Exception as erro:
            self.after(0, self._falha, erro)

    def _finalizar(self):
        self.baixando = False
        self.barra.stop()
        self.barra.configure(mode="determinate")
        self.btn_download.config(state="normal")
        self.btn_limpar.config(state="normal")

    def _sucesso(self, nome):
        self._finalizar()
        self.barra["value"] = 100
        self._status(f"Pronto! Salvo como: {nome}", "success")
        self.historico.insert(0, nome)
        self.historico = self.historico[:3]  # guarda só as 3 últimas
        self._atualizar_historico()

    def _falha(self, erro):
        self._finalizar()
        self.barra["value"] = 0
        texto = re.sub(r"\x1b\[[0-9;]*m", "", str(erro))[:300]
        self._status("Não foi possível baixar.", "danger")
        messagebox.showerror("Erro", texto)

    def encerrar(self):
        self.destroy()


if __name__ == "__main__":
    App().mainloop()