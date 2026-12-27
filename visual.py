import customtkinter as ctk
from datetime import date
from tkinter import messagebox
from app_command import (categorias, extrato, resumo, dinheiro, registrar,
                         excluir_movimentacao, cadastrar_categoria)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
BG = "#0F172A"
CARD = "#1E293B"
SIDE = "#111827"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
BLUE = "#2563EB"
GREEN = "#34D399"
RED = "#FB7185"


class FinancasApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Finanças | Controle financeiro")
        self.geometry("1200x750")
        self.minsize(950, 650)
        self.configure(fg_color=BG)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.menu = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=SIDE)
        self.menu.grid(row=0, column=0, sticky="nsew")
        self.menu.grid_propagate(False)
        ctk.CTkLabel(self.menu, text="FINANÇAS", font=("Segoe UI", 26, "bold")).pack(pady=(35, 45))
        for label, key in [("Dashboard", "dashboard"), ("Extrato", "extrato"),
                           ("Nova movimentação", "novo"), ("Categorias", "categorias"),
                           ("Configurações", "config")]:
            ctk.CTkButton(self.menu, text=label, anchor="w", height=44,
                          fg_color="transparent", hover_color=CARD,
                          command=lambda k=key: self.abrir(k)).pack(fill="x", padx=14, pady=5)
        self.area = ctk.CTkFrame(self, fg_color="transparent")
        self.area.grid(row=0, column=1, padx=30, pady=28, sticky="nsew")
        self.area.grid_columnconfigure(0, weight=1)
        self.area.grid_rowconfigure(1, weight=1)
        self.abrir("dashboard")

    def limpar(self):
        for item in self.area.winfo_children():
            item.destroy()

    def cabecalho(self, titulo, subtitulo):
        topo = ctk.CTkFrame(self.area, fg_color="transparent")
        topo.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        ctk.CTkLabel(topo, text=titulo, font=("Segoe UI", 30, "bold")).pack(anchor="w")
        ctk.CTkLabel(topo, text=subtitulo, text_color=MUTED,
                     font=("Segoe UI", 13)).pack(anchor="w")

    def abrir(self, tela):
        self.limpar()
        try:
            {"dashboard": self.dashboard, "extrato": self.tela_extrato,
             "novo": self.tela_novo, "categorias": self.tela_categorias,
             "config": self.configuracoes}[tela]()
        except Exception as exc:
            self.cabecalho("Não foi possível carregar", "Verifique a conexão com o MySQL.")
            ctk.CTkLabel(self.area, text=str(exc), text_color=RED,
                         wraplength=600).grid(row=1, column=0, sticky="nw")

    def card(self, parent):
        return ctk.CTkFrame(parent, fg_color=CARD, corner_radius=14)

    def dashboard(self):
        self.cabecalho("Visão geral", "Acompanhe suas finanças em um só lugar")
        corpo = ctk.CTkFrame(self.area, fg_color="transparent")
        corpo.grid(row=1, column=0, sticky="nsew")
        corpo.grid_columnconfigure((0, 1, 2), weight=1)
        info = resumo()
        for col, (titulo, chave, cor) in enumerate([
            ("Saldo atual", "saldo", TEXT), ("Entradas", "entradas", GREEN),
            ("Saídas", "saidas", RED)]):
            box = self.card(corpo)
            box.grid(row=0, column=col, padx=7, sticky="ew")
            ctk.CTkLabel(box, text=titulo, text_color=MUTED).pack(anchor="w", padx=22, pady=(20, 5))
            ctk.CTkLabel(box, text=dinheiro(info[chave]), text_color=cor,
                         font=("Segoe UI", 25, "bold")).pack(anchor="w", padx=22, pady=(0, 22))
        ctk.CTkLabel(corpo, text="Últimas movimentações", font=("Segoe UI", 20, "bold")).grid(
            row=1, column=0, columnspan=3, sticky="w", padx=8, pady=(30, 12))
        lista = ctk.CTkScrollableFrame(corpo, fg_color=CARD, height=330)
        lista.grid(row=2, column=0, columnspan=3, sticky="nsew", padx=7)
        corpo.grid_rowconfigure(2, weight=1)
        self.linhas(lista, extrato()[:12])
        ctk.CTkButton(corpo, text="Ver extrato completo", command=lambda: self.abrir("extrato"),
                      fg_color=BLUE).grid(row=3, column=0, columnspan=3, pady=16)

    def linhas(self, parent, registros, excluir=False):
        parent.grid_columnconfigure(0, weight=1)
        if not registros:
            ctk.CTkLabel(parent, text="Nenhuma movimentação encontrada.", text_color=MUTED).grid(pady=25)
            return
        for i, item in enumerate(registros):
            linha = ctk.CTkFrame(parent, fg_color=SIDE, corner_radius=9)
            linha.grid(row=i, column=0, sticky="ew", pady=4, padx=4)
            linha.grid_columnconfigure(0, weight=1)
            descricao = item["descricao"] or item["categoria"]
            ctk.CTkLabel(linha, text=descricao, font=("Segoe UI", 13, "bold"),
                         anchor="w").grid(row=0, column=0, sticky="ew", padx=14, pady=(9, 0))
            ctk.CTkLabel(linha, text=f'{item["data_movimentacao"]}  •  {item["categoria"]}  •  {item["forma_pagamento"] or "-"}',
                         text_color=MUTED, anchor="w").grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 9))
            sinal = "+" if item["tipo"] == "ENTRADA" else "-"
            cor = GREEN if item["tipo"] == "ENTRADA" else RED
            ctk.CTkLabel(linha, text=sinal + dinheiro(item["valor"]), text_color=cor,
                         font=("Segoe UI", 14, "bold")).grid(row=0, column=1, rowspan=2, padx=14)
            if excluir:
                ctk.CTkButton(linha, text="Excluir", width=65, fg_color="#9F1239",
                              command=lambda ident=item["id"]: self.confirmar_exclusao(ident)).grid(
                                  row=0, column=2, rowspan=2, padx=(0, 12))

    def tela_extrato(self):
        self.cabecalho("Extrato", "Consulte e gerencie suas movimentações")
        corpo = ctk.CTkFrame(self.area, fg_color="transparent")
        corpo.grid(row=1, column=0, sticky="nsew")
        corpo.grid_columnconfigure(0, weight=1)
        corpo.grid_rowconfigure(1, weight=1)
        filtros = ctk.CTkFrame(corpo, fg_color="transparent")
        filtros.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        busca = ctk.CTkEntry(filtros, placeholder_text="Buscar descrição ou categoria", width=320, height=40)
        busca.pack(side="left", padx=(0, 12))
        tipo = ctk.CTkOptionMenu(filtros, values=["Todos", "ENTRADA", "SAIDA"], width=140, height=40)
        tipo.pack(side="left")
        lista = ctk.CTkScrollableFrame(corpo, fg_color=CARD)
        lista.grid(row=1, column=0, sticky="nsew")
        def atualizar(*_):
            for w in lista.winfo_children():
                w.destroy()
            try:
                self.linhas(lista, extrato(busca.get(), tipo.get()), excluir=True)
            except Exception as exc:
                messagebox.showerror("Erro", str(exc))
        ctk.CTkButton(filtros, text="Pesquisar", command=atualizar, width=110, height=40).pack(side="left", padx=12)
        busca.bind("<Return>", atualizar)
        tipo.configure(command=lambda _: atualizar())
        atualizar()

    def confirmar_exclusao(self, ident):
        if not messagebox.askyesno("Confirmar exclusão", f"Excluir a movimentação #{ident}? Esta ação não pode ser desfeita."):
            return
        try:
            excluir_movimentacao(ident)
            self.abrir("extrato")
        except Exception as exc:
            messagebox.showerror("Erro ao excluir", str(exc))

    def campo(self, parent, titulo, linha, coluna, opcoes=None):
        bloco = ctk.CTkFrame(parent, fg_color="transparent")
        bloco.grid(row=linha, column=coluna, sticky="ew", padx=18, pady=12)
        ctk.CTkLabel(bloco, text=titulo, font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 7))
        if opcoes is None:
            widget = ctk.CTkEntry(bloco, height=42)
        else:
            widget = ctk.CTkOptionMenu(bloco, values=opcoes or ["Sem opções"], height=42)
        widget.pack(fill="x")
        return widget

    def tela_novo(self):
        self.cabecalho("Nova movimentação", "Registre uma entrada ou despesa")
        form = self.card(self.area)
        form.grid(row=1, column=0, sticky="new")
        form.grid_columnconfigure((0, 1), weight=1)
        valor = self.campo(form, "Valor (R$)", 0, 0)
        tipo = self.campo(form, "Tipo", 0, 1, ["SAIDA", "ENTRADA"])
        cats = categorias()
        nomes = [c["nome"] for c in cats]
        categoria = self.campo(form, "Categoria", 1, 0, nomes)
        pagamento = self.campo(form, "Forma de pagamento", 1, 1,
                               ["Pix", "Débito", "Crédito", "Dinheiro", "Transferência"])
        descricao = self.campo(form, "Descrição", 2, 0)
        data = self.campo(form, "Data (AAAA-MM-DD)", 2, 1)
        data.insert(0, date.today().isoformat())
        def salvar():
            try:
                mapa = {c["nome"]: c["id"] for c in cats}
                registrar(valor.get(), tipo.get(), mapa[categoria.get()],
                          descricao.get(), data.get(), pagamento.get())
                messagebox.showinfo("Sucesso", "Movimentação cadastrada!")
                self.abrir("extrato")
            except Exception as exc:
                messagebox.showerror("Não foi possível salvar", str(exc))
        ctk.CTkButton(form, text="Salvar movimentação", command=salvar,
                      height=46, font=("Segoe UI", 15, "bold")).grid(
                          row=3, column=0, columnspan=2, sticky="ew", padx=18, pady=(20, 25))

    def tela_categorias(self):
        self.cabecalho("Categorias", "Organize seus tipos de movimentação")
        corpo = self.card(self.area)
        corpo.grid(row=1, column=0, sticky="nsew")
        corpo.grid_columnconfigure(0, weight=1)
        corpo.grid_rowconfigure(1, weight=1)
        barra = ctk.CTkFrame(corpo, fg_color="transparent")
        barra.grid(row=0, column=0, sticky="ew", padx=18, pady=16)
        nome = ctk.CTkEntry(barra, placeholder_text="Nome da nova categoria", width=310, height=40)
        nome.pack(side="left", padx=(0, 12))
        def salvar():
            try:
                cadastrar_categoria(nome.get())
                self.abrir("categorias")
            except Exception as exc:
                messagebox.showerror("Erro", str(exc))
        ctk.CTkButton(barra, text="Adicionar categoria", command=salvar, height=40).pack(side="left")
        lista = ctk.CTkScrollableFrame(corpo, fg_color="transparent")
        lista.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        for cat in categorias():
            ctk.CTkLabel(lista, text=f'{cat["id"]:02d}    {cat["nome"]}',
                         anchor="w", height=35, font=("Segoe UI", 14)).pack(fill="x", padx=12, pady=2)

    def configuracoes(self):
        self.cabecalho("Configurações", "Personalize a aparência do aplicativo")
        box = self.card(self.area)
        box.grid(row=1, column=0, sticky="new", padx=0)
        ctk.CTkLabel(box, text="Tema do aplicativo", font=("Segoe UI", 18, "bold")).pack(
            anchor="w", padx=25, pady=(25, 12))
        ctk.CTkOptionMenu(box, values=["Escuro", "Claro", "Sistema"],
                          command=lambda v: ctk.set_appearance_mode(
                              {"Escuro": "dark", "Claro": "light", "Sistema": "system"}[v])).pack(
                                  anchor="w", padx=25, pady=(0, 25))
        ctk.CTkLabel(box, text="Finanças • Python + CustomTkinter + MySQL",
                     text_color=MUTED).pack(anchor="w", padx=25, pady=(0, 25))


if __name__ == "__main__":
    app = FinancasApp()
    app.mainloop()
