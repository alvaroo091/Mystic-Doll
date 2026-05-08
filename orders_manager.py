import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys
import datetime


class OrdersApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Administração de Pedidos - Mystic Doll")
        self.geometry("1000x650")
        self.resizable(True, True)

        # Estilos básicos para melhorar visual
        self.style = ttk.Style()
        try:
            self.style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
            self.style.configure("Treeview", rowheight=22)
        except Exception:
            pass

        base_dir = getattr(sys, '_MEIPASS', os.path.dirname(__file__))
        self.data_file = os.path.join(base_dir, "data.json")
        self.data = {
            "orders": [],
            "clients": [],
            "next_order_id": 1,
            "next_client_id": 1,
            "finance": {
                "cofrinho": 0.0,
                "resina_target": 180.0,
                "resina_saved": 0.0,
                "transactions": []
            }
        }

        self.cart = []  # lista de order ids selecionados para o cliente atual

        self.categories = ["Ever After High", "Monster High"]

        # Menus de contexto (criados cedo; funções referenciadas existem na classe)
        self.orders_menu = tk.Menu(self, tearoff=0)
        self.orders_menu.add_command(label="Editar", command=self.edit_selected_order)
        self.orders_menu.add_command(label="Remover", command=self.remove_selected_orders)
        self.orders_menu.add_separator()
        self.orders_menu.add_command(label="Adicionar ao carrinho", command=self.add_selected_to_cart)

        self.clients_menu = tk.Menu(self, tearoff=0)
        self.clients_menu.add_command(label="Editar cliente", command=self.edit_selected_client)
        self.clients_menu.add_command(label="Remover cliente", command=self.remove_selected_client)

        self.load_data()
        self.create_widgets()

    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.data = json.load(f)
            except Exception:
                messagebox.showwarning("Aviso", "Falha ao carregar data.json — iniciando vazio.")

    def save_data(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível salvar: {e}")

    def create_widgets(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        orders_frame = ttk.Frame(notebook)
        clients_frame = ttk.Frame(notebook)
        finance_frame = ttk.Frame(notebook)

        notebook.add(orders_frame, text="Pedidos")
        notebook.add(clients_frame, text="Clientes pendentes")
        notebook.add(finance_frame, text="Financeiro")

        self.build_orders_tab(orders_frame)
        self.build_clients_tab(clients_frame)
        self.build_finance_tab(finance_frame)

    # ---------------- Orders Tab ----------------
    def build_orders_tab(self, parent):
        # PanedWindow: formulário (esquerda) | área principal (direita)
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(paned, width=300)
        right = ttk.Frame(paned)

        paned.add(left, weight=0)
        paned.add(right, weight=1)

        # Formulário de pedido (esquerda)
        ttk.Label(left, text="Nome do pedido:", anchor=tk.W).pack(anchor=tk.W, padx=6, pady=(6, 0))
        self.order_name_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.order_name_var, width=34).pack(anchor=tk.W, padx=6, pady=2)

        ttk.Label(left, text="Descrição:").pack(anchor=tk.W, padx=6)
        self.order_desc_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.order_desc_var, width=34).pack(anchor=tk.W, padx=6, pady=2)

        ttk.Label(left, text="Categoria:").pack(anchor=tk.W, padx=6)
        self.order_cat_var = tk.StringVar()
        cat_cb = ttk.Combobox(left, textvariable=self.order_cat_var, values=self.categories, state="readonly", width=31)
        cat_cb.pack(anchor=tk.W, padx=6, pady=2)
        cat_cb.set(self.categories[0])

        ttk.Label(left, text="Preço (R$):").pack(anchor=tk.W, padx=6)
        self.order_price_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.order_price_var, width=18).pack(anchor=tk.W, padx=6, pady=2)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(anchor=tk.W, padx=6, pady=6)
        self.add_order_btn = ttk.Button(btn_frame, text="Adicionar pedido", command=self.add_order)
        self.add_order_btn.grid(row=0, column=0, padx=2)
        self.update_order_btn = ttk.Button(btn_frame, text="Atualizar pedido", command=self.update_order, state=tk.DISABLED)
        self.update_order_btn.grid(row=0, column=1, padx=2)
        ttk.Button(btn_frame, text="Limpar", command=self.clear_order_form).grid(row=0, column=2, padx=2)

        ttk.Label(left, text="Descrição selecionada:").pack(anchor=tk.W, padx=6, pady=(8, 0))
        self.selected_desc = tk.Text(left, height=8, width=38, wrap=tk.WORD)
        self.selected_desc.pack(anchor=tk.W, padx=6, pady=4)
        self.selected_desc.configure(state=tk.DISABLED)

        # Área principal direita: topo -> lista de pedidos; fundo -> carrinho
        top = ttk.Frame(right)
        top.pack(fill=tk.BOTH, expand=True)

        actions = ttk.Frame(top)
        actions.pack(fill=tk.X, padx=6, pady=4)
        ttk.Button(actions, text="Editar selecionado", command=self.edit_selected_order).pack(side=tk.LEFT, padx=2)
        ttk.Button(actions, text="Remover selecionado", command=self.remove_selected_orders).pack(side=tk.LEFT, padx=2)
        ttk.Button(actions, text="Adicionar ao carrinho", command=self.add_selected_to_cart).pack(side=tk.LEFT, padx=2)

        # Treeview de pedidos (top)
        cols = ("nome", "categoria", "preco")
        tree_frame = ttk.Frame(top)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=(0, 4))
        self.orders_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", selectmode="extended")
        self.orders_tree.heading("nome", text="Nome")
        self.orders_tree.heading("categoria", text="Categoria")
        self.orders_tree.heading("preco", text="Preço (R$)")
        self.orders_tree.column("nome", width=420)
        self.orders_tree.column("categoria", width=140)
        self.orders_tree.column("preco", width=100, anchor=tk.E)

        orders_vs = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.orders_tree.yview)
        self.orders_tree.configure(yscroll=orders_vs.set)
        self.orders_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        orders_vs.pack(side=tk.RIGHT, fill=tk.Y)

        self.orders_tree.bind("<Double-1>", lambda e: self.edit_selected_order())
        self.orders_tree.bind("<<TreeviewSelect>>", lambda e: self.show_selected_description())
        self.orders_tree.bind("<Button-3>", self.on_orders_right_click)

        # Carrinho (embaixo, direita) — ocupa largura inteira do painel direito
        cart_frame = ttk.LabelFrame(right, text="Carrinho")
        cart_frame.pack(fill=tk.X, padx=6, pady=6)

        self.cart_listbox = tk.Listbox(cart_frame, height=8)
        self.cart_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=6, pady=6)

        cart_ops = ttk.Frame(cart_frame)
        cart_ops.pack(side=tk.LEFT, padx=6, pady=6, anchor=tk.N)
        ttk.Button(cart_ops, text="Remover item", command=self.remove_from_cart).pack(fill=tk.X, pady=2)
        ttk.Button(cart_ops, text="Limpar carrinho", command=self.clear_cart).pack(fill=tk.X, pady=2)
        ttk.Button(cart_ops, text="Importar para cliente", command=self.import_cart_to_client).pack(fill=tk.X, pady=8)

        # Totais e taxa (direita do carrinho)
        totals = ttk.Frame(cart_frame)
        totals.pack(side=tk.LEFT, padx=6, pady=6, anchor=tk.N)
        ttk.Label(totals, text="Taxa Shopee (R$):").pack(anchor=tk.W)
        self.shopee_fee_var = tk.StringVar(value="10.00")
        ttk.Entry(totals, textvariable=self.shopee_fee_var, width=12).pack(anchor=tk.W, pady=2)
        ttk.Button(totals, text="Recalcular", command=self.calculate_cart_total).pack(anchor=tk.W, pady=4)

        self.total_label = ttk.Label(totals, text="Total: R$ 0.00", font=(None, 11, "bold"))
        self.total_label.pack(anchor=tk.W, pady=2)
        self.break_label = ttk.Label(totals, text="Pix direto: R$ 0.00  —  Anúncio/Frete: R$ 0.00")
        self.break_label.pack(anchor=tk.W)

        self.refresh_orders_treeview()
        self.calculate_cart_total()

    def show_selected_description(self):
        sel = self.orders_tree.selection()
        if not sel:
            self.selected_desc.configure(state=tk.NORMAL)
            self.selected_desc.delete("1.0", tk.END)
            self.selected_desc.configure(state=tk.DISABLED)
            return
        iid = sel[0]
        order = self.find_order(int(iid))
        if order:
            self.selected_desc.configure(state=tk.NORMAL)
            self.selected_desc.delete("1.0", tk.END)
            self.selected_desc.insert(tk.END, order.get("description", ""))
            self.selected_desc.configure(state=tk.DISABLED)

    def add_order(self):
        name = self.order_name_var.get().strip()
        desc = self.order_desc_var.get().strip()
        cat = self.order_cat_var.get().strip()
        price_s = self.order_price_var.get().strip().replace(",", ".")
        if not name:
            messagebox.showwarning("Erro", "Nome do pedido é obrigatório.")
            return
        try:
            price = float(price_s) if price_s else 0.0
        except ValueError:
            messagebox.showwarning("Erro", "Preço inválido.")
            return

        order = {
            "id": int(self.data.get("next_order_id", 1)),
            "name": name,
            "description": desc,
            "category": cat,
            "price": round(float(price), 2),
        }
        self.data.setdefault("orders", []).append(order)
        self.data["next_order_id"] = order["id"] + 1
        self.save_data()
        self.refresh_orders_treeview()
        # atualizar clientes/detalhes caso algum cliente tenha esse pedido referenciado
        try:
            self.refresh_clients_treeview()
        except Exception:
            pass
        self.clear_order_form()

    def clear_order_form(self):
        self.order_name_var.set("")
        self.order_desc_var.set("")
        self.order_price_var.set("")
        self.order_cat_var.set(self.categories[0])
        self.update_order_btn.configure(state=tk.DISABLED)
        self.add_order_btn.configure(state=tk.NORMAL)

    def refresh_orders_treeview(self):
        self.orders_tree.delete(*self.orders_tree.get_children())
        for o in self.data.get("orders", []):
            self.orders_tree.insert("", "end", iid=str(o["id"]), values=(o["name"], o["category"], f"{o['price']:.2f}"))

    def find_order(self, oid):
        for o in self.data.get("orders", []):
            if int(o.get("id")) == int(oid):
                return o
        return None

    def edit_selected_order(self):
        sel = self.orders_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um pedido para editar.")
            return
        iid = sel[0]
        order = self.find_order(int(iid))
        if not order:
            return
        self.order_name_var.set(order.get("name", ""))
        self.order_desc_var.set(order.get("description", ""))
        self.order_price_var.set(f"{order.get('price', 0.0):.2f}")
        self.order_cat_var.set(order.get("category", self.categories[0]))
        self.add_order_btn.configure(state=tk.DISABLED)
        self.update_order_btn.configure(state=tk.NORMAL)
        self._editing_order_id = order["id"]

    def update_order(self):
        oid = getattr(self, "_editing_order_id", None)
        if oid is None:
            return
        order = self.find_order(oid)
        if not order:
            messagebox.showerror("Erro", "Pedido não encontrado.")
            return
        name = self.order_name_var.get().strip()
        desc = self.order_desc_var.get().strip()
        cat = self.order_cat_var.get().strip()
        price_s = self.order_price_var.get().strip().replace(",", ".")
        try:
            price = float(price_s) if price_s else 0.0
        except ValueError:
            messagebox.showwarning("Erro", "Preço inválido.")
            return

        order.update({"name": name, "description": desc, "category": cat, "price": round(float(price), 2)})
        # atualizar referências em clientes não é necessário pois guardamos ids
        self.save_data()
        self.refresh_orders_treeview()
        try:
            self.refresh_clients_treeview()
        except Exception:
            pass
        self.clear_order_form()

    def remove_selected_orders(self):
        sel = self.orders_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione pedidos para remover.")
            return
        if not messagebox.askyesno("Confirmar", "Remover os pedidos selecionados? Isso também removerá referências em clientes." ):
            return
        ids_to_remove = [int(i) for i in sel]
        # remover orders
        self.data["orders"] = [o for o in self.data.get("orders", []) if int(o.get("id")) not in ids_to_remove]
        # remover referências em clients
        for c in self.data.get("clients", []):
            c_orders = c.get("order_ids", [])
            c["order_ids"] = [oid for oid in c_orders if int(oid) not in ids_to_remove]
        # também remover do carrinho
        self.cart = [oid for oid in self.cart if int(oid) not in ids_to_remove]
        self.save_data()
        self.refresh_orders_treeview()
        self.refresh_clients_treeview()
        self.refresh_cart()

    # ---------------- Cart ----------------
    def add_selected_to_cart(self):
        sel = self.orders_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione pedidos para adicionar ao carrinho.")
            return
        for iid in sel:
            oid = int(iid)
            if oid not in self.cart:
                self.cart.append(oid)
        self.refresh_cart()

    def refresh_cart(self):
        self.cart_listbox.delete(0, tk.END)
        for oid in self.cart:
            o = self.find_order(oid)
            if o:
                self.cart_listbox.insert(tk.END, f"{o['name']} — R$ {o['price']:.2f} ({o['category']})")
        self.calculate_cart_total()

    def remove_from_cart(self):
        sel = list(self.cart_listbox.curselection())
        if not sel:
            messagebox.showinfo("Info", "Selecione item(s) do carrinho para remover.")
            return
        # map to oids
        to_remove = []
        for idx in reversed(sel):
            if 0 <= idx < len(self.cart):
                to_remove.append(self.cart[idx])
                del self.cart[idx]
        self.refresh_cart()

    def clear_cart(self):
        self.cart = []
        self.refresh_cart()

    def calculate_cart_total(self):
        total = 0.0
        for oid in self.cart:
            o = self.find_order(oid)
            if o:
                total += float(o.get("price", 0.0))
        try:
            fee = float(self.shopee_fee_var.get().strip().replace(",", "."))
        except Exception:
            fee = 0.0
        fee = max(0.0, fee)
        pix = max(total - fee, 0.0)
        self.total_label.config(text=f"Total: R$ {total:.2f}")
        self.break_label.config(text=f"Pix direto: R$ {pix:.2f}  —  Anúncio/Frete (Shopee): R$ {fee:.2f}")

    def calculate_client_total(self):
        # recalcula totais para o cliente selecionado
        sel = self.clients_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um cliente para recalcular.")
            return
        try:
            cid = int(sel[0])
        except Exception:
            return
        self.refresh_client_details(cid)

    # ---------------- Clients Tab ----------------
    def build_clients_tab(self, parent):
        # Layout: formulário (esquerda) | painel clientes (direita com lista + detalhes embaixo)
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(paned, width=320)
        right = ttk.Frame(paned)

        paned.add(left, weight=0)
        paned.add(right, weight=1)

        # Formulário de cliente (esquerda)
        ttk.Label(left, text="Nome do cliente:").pack(anchor=tk.W, padx=6, pady=(6, 0))
        self.client_name_var = tk.StringVar()
        ttk.Entry(left, textvariable=self.client_name_var, width=36).pack(anchor=tk.W, pady=2, padx=6)

        ttk.Label(left, text="Pedidos do cliente (para novo cliente / importar):").pack(anchor=tk.W, pady=(6, 0), padx=6)
        self.client_orders_lb = tk.Listbox(left, selectmode=tk.MULTIPLE, height=10, width=44)
        self.client_orders_lb.pack(anchor=tk.W, pady=2, padx=6)

        import_frame = ttk.Frame(left)
        import_frame.pack(anchor=tk.W, pady=(4, 6), padx=6)
        ttk.Button(import_frame, text="Importar pedidos selecionados", command=self.import_selected_orders_to_client).grid(row=0, column=0, padx=2)
        ttk.Button(import_frame, text="Importar do carrinho", command=self.import_cart_to_client).grid(row=0, column=1, padx=2)

        ttk.Label(left, text="Status:").pack(anchor=tk.W, pady=(6, 0), padx=6)
        self.client_status_var = tk.StringVar()
        status_cb = ttk.Combobox(left, textvariable=self.client_status_var, values=["Pendente", "Pronto", "Cancelado", "Em andamento"], state="readonly", width=34)
        status_cb.pack(anchor=tk.W, pady=2, padx=6)
        status_cb.set("Pendente")

        client_btns = ttk.Frame(left)
        client_btns.pack(anchor=tk.W, pady=6, padx=6)
        ttk.Button(client_btns, text="Adicionar cliente", command=self.add_client).grid(row=0, column=0, padx=2)
        self.update_client_btn = ttk.Button(client_btns, text="Atualizar cliente", command=self.update_client, state=tk.DISABLED)
        self.update_client_btn.grid(row=0, column=1, padx=2)
        ttk.Button(client_btns, text="Limpar", command=self.clear_client_form).grid(row=0, column=2, padx=2)

        # Painel direito: lista de clientes (top) + detalhes do cliente (embaixo)
        top = ttk.Frame(right)
        top.pack(fill=tk.BOTH, expand=True)

        # Treeview de clientes
        cols = ("nome", "status", "valor")
        self.clients_tree = ttk.Treeview(top, columns=cols, show="headings", selectmode="browse")
        self.clients_tree.heading("nome", text="Nome do cliente")
        self.clients_tree.heading("status", text="Status")
        self.clients_tree.heading("valor", text="Total (R$)")
        self.clients_tree.column("nome", width=380)
        self.clients_tree.column("status", width=140)
        self.clients_tree.column("valor", width=120, anchor=tk.E)

        clients_vs = ttk.Scrollbar(top, orient=tk.VERTICAL, command=self.clients_tree.yview)
        self.clients_tree.configure(yscroll=clients_vs.set)
        self.clients_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        clients_vs.pack(side=tk.RIGHT, fill=tk.Y)

        self.clients_tree.bind("<<TreeviewSelect>>", lambda e: self.show_client_details())
        self.clients_tree.bind("<Double-1>", lambda e: self.edit_selected_client())
        self.clients_tree.bind("<Button-3>", self.on_clients_right_click)

        right_btns = ttk.Frame(top)
        right_btns.pack(fill=tk.X, pady=6)
        ttk.Button(right_btns, text="Editar cliente", command=self.edit_selected_client).pack(side=tk.LEFT, padx=4)
        ttk.Button(right_btns, text="Remover cliente", command=self.remove_selected_client).pack(side=tk.LEFT, padx=4)

        # Área de detalhes (embaixo) — mostra pedidos do cliente em tempo real e totais
        det_frame = ttk.LabelFrame(right, text="Detalhes do cliente")
        det_frame.pack(fill=tk.BOTH, padx=6, pady=6, expand=False)

        # Treeview para mostrar pedidos do cliente
        dcols = ("nome", "categoria", "preco")
        self.client_details_tree = ttk.Treeview(det_frame, columns=dcols, show="headings", height=6)
        self.client_details_tree.heading("nome", text="Nome")
        self.client_details_tree.heading("categoria", text="Categoria")
        self.client_details_tree.heading("preco", text="Preço (R$)")
        self.client_details_tree.column("nome", width=340)
        self.client_details_tree.column("categoria", width=140)
        self.client_details_tree.column("preco", width=120, anchor=tk.E)

        details_vs = ttk.Scrollbar(det_frame, orient=tk.VERTICAL, command=self.client_details_tree.yview)
        self.client_details_tree.configure(yscroll=details_vs.set)
        self.client_details_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=(6, 0), pady=6)
        details_vs.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 6), pady=6)

        # Botões e totais na área de detalhes
        det_ops = ttk.Frame(det_frame)
        det_ops.pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=6)
        ttk.Button(det_ops, text="Remover pedido", command=self.remove_selected_order_from_client).pack(fill=tk.X, pady=2)
        ttk.Button(det_ops, text="Adicionar pedidos selecionados", command=self.add_selected_orders_to_current_client).pack(fill=tk.X, pady=2)
        ttk.Button(det_ops, text="Importar do carrinho", command=self.import_cart_to_current_client).pack(fill=tk.X, pady=8)

        ttk.Label(det_ops, text="Taxa Shopee (R$):").pack(anchor=tk.W, pady=(8, 0))
        self.client_shopee_fee_var = tk.StringVar(value="10.00")
        ttk.Entry(det_ops, textvariable=self.client_shopee_fee_var, width=12).pack(anchor=tk.W, pady=2)
        ttk.Button(det_ops, text="Recalcular", command=self.calculate_client_total).pack(anchor=tk.W, pady=4)

        self.client_total_label = ttk.Label(det_ops, text="Total: R$ 0.00", font=(None, 11, "bold"))
        self.client_total_label.pack(anchor=tk.W, pady=2)
        self.client_break_label = ttk.Label(det_ops, text="Pix direto: R$ 0.00  —  Anúncio/Frete: R$ 0.00")
        self.client_break_label.pack(anchor=tk.W)

        self.refresh_client_orders_list()
        self.refresh_clients_treeview()

    def refresh_client_orders_list(self):
        # exibe todos os pedidos existentes para seleção ao criar cliente
        self.client_orders_lb.delete(0, tk.END)
        for o in self.data.get("orders", []):
            self.client_orders_lb.insert(tk.END, f"{o['id']}: {o['name']} — R$ {o['price']:.2f}")

    def refresh_client_details(self, client_id):
        # popula o treeview de detalhes do cliente e calcula totais
        client = self.find_client(client_id)
        if not client:
            return
        # limpar
        try:
            self.client_details_tree.delete(*self.client_details_tree.get_children())
        except Exception:
            pass
        total = 0.0
        for oid in client.get("order_ids", []):
            o = self.find_order(oid)
            if o:
                self.client_details_tree.insert("", "end", iid=str(oid), values=(o['name'], o.get('category',''), f"{o['price']:.2f}"))
                total += float(o.get("price", 0.0))
            else:
                # pedido foi removido globalmente
                self.client_details_tree.insert("", "end", iid=str(oid), values=(f"Pedido #{oid} (removido)", "", "0.00"))

        try:
            fee = float(self.client_shopee_fee_var.get().strip().replace(",", "."))
        except Exception:
            fee = 0.0
        fee = max(0.0, fee)
        pix = max(total - fee, 0.0)
        self.client_total_label.config(text=f"Total: R$ {total:.2f}")
        self.client_break_label.config(text=f"Pix direto: R$ {pix:.2f}  —  Anúncio/Frete (Shopee): R$ {fee:.2f}")

    def refresh_client_details_for_selected_client(self):
        sel = getattr(self, 'clients_tree', None)
        if not sel:
            return
        sel_ids = self.clients_tree.selection()
        if sel_ids:
            try:
                cid = int(sel_ids[0])
            except Exception:
                return
            self.refresh_client_details(cid)

    def select_orders_in_client_list(self, order_ids):
        # seleciona itens na listbox de pedidos do cliente com base em uma lista de ids
        try:
            self.client_orders_lb.selection_clear(0, tk.END)
        except Exception:
            pass
        for i in range(self.client_orders_lb.size()):
            txt = self.client_orders_lb.get(i)
            try:
                oid = int(txt.split(":", 1)[0])
            except Exception:
                continue
            if oid in order_ids:
                self.client_orders_lb.selection_set(i)

    def import_selected_orders_to_client(self):
        # Permitimos selecionar pedidos na Treeview principal OU na listbox lateral
        ids = []
        sel = self.orders_tree.selection()
        if sel:
            ids = [int(iid) for iid in sel]
        else:
            # checar seleção na listbox de pedidos do cliente (lado esquerdo)
            try:
                lb_sel = self.client_orders_lb.curselection()
            except Exception:
                lb_sel = ()
            if lb_sel:
                for i in lb_sel:
                    try:
                        txt = self.client_orders_lb.get(i)
                        oid = int(txt.split(":", 1)[0])
                        ids.append(oid)
                    except Exception:
                        continue

        if not ids:
            messagebox.showinfo("Info", "Selecione pedidos na lista de pedidos para importar.")
            return

        # se houver cliente selecionado, adiciona diretamente a ele
        csel = self.clients_tree.selection()
        if csel:
            cid = int(csel[0])
            self.add_orders_to_client_by_ids(cid, ids)
            return
        # caso contrário, apenas seleciona na listbox do formulário (novo cliente)
        self.select_orders_in_client_list(ids)

    def import_cart_to_client(self):
        if not self.cart:
            messagebox.showinfo("Info", "Carrinho vazio.")
            return
        # se houver cliente selecionado, adiciona diretamente a ele
        csel = self.clients_tree.selection()
        if csel:
            cid = int(csel[0])
            self.add_orders_to_client_by_ids(cid, list(self.cart))
            return
        # caso contrário, seleciona na listbox do formulário
        self.select_orders_in_client_list(self.cart)

    def add_orders_to_client_by_ids(self, client_id, order_ids):
        client = self.find_client(client_id)
        if not client:
            messagebox.showerror("Erro", "Cliente não encontrado.")
            return
        added = 0
        for oid in order_ids:
            if oid not in client.get("order_ids", []):
                client.setdefault("order_ids", []).append(int(oid))
                added += 1
        if added > 0:
            self.save_data()
            self.refresh_clients_treeview()
            self.refresh_client_details(client_id)
            messagebox.showinfo("Sucesso", f"Adicionados {added} pedido(s) ao cliente.")
        else:
            messagebox.showinfo("Info", "Nenhum pedido novo para adicionar ao cliente.")

    def add_selected_orders_to_current_client(self):
        # adiciona pedidos selecionados (Treeview global OU listbox lateral) ao cliente selecionado
        ids = []
        sel_orders = self.orders_tree.selection()
        if sel_orders:
            ids = [int(iid) for iid in sel_orders]
        else:
            # checar seleção na listbox de pedidos do formulário (lado esquerdo)
            try:
                lb_sel = self.client_orders_lb.curselection()
            except Exception:
                lb_sel = ()
            if lb_sel:
                for i in lb_sel:
                    try:
                        txt = self.client_orders_lb.get(i)
                        oid = int(txt.split(":", 1)[0])
                        ids.append(oid)
                    except Exception:
                        continue

        if not ids:
            messagebox.showinfo("Info", "Selecione pedidos na lista de pedidos para adicionar.")
            return

        csel = self.clients_tree.selection()
        if not csel:
            messagebox.showinfo("Info", "Selecione um cliente à direita para adicionar os pedidos.")
            return
        self.add_orders_to_client_by_ids(int(csel[0]), ids)

    def import_cart_to_current_client(self):
        csel = self.clients_tree.selection()
        if not csel:
            messagebox.showinfo("Info", "Selecione um cliente à direita para importar o carrinho.")
            return
        if not self.cart:
            messagebox.showinfo("Info", "Carrinho vazio.")
            return
        self.add_orders_to_client_by_ids(int(csel[0]), list(self.cart))

    def remove_selected_order_from_client(self):
        # remove pedidos selecionados na árvore de detalhes do cliente
        sel = self.client_details_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione pedido(s) para remover do cliente.")
            return
        csel = self.clients_tree.selection()
        if not csel:
            messagebox.showinfo("Info", "Selecione um cliente.")
            return
        cid = int(csel[0])
        client = self.find_client(cid)
        if not client:
            return
        if not messagebox.askyesno("Confirmar", "Remover os pedidos selecionados do cliente?"):
            return
        for iid in sel:
            oid = int(iid)
            if oid in client.get("order_ids", []):
                client["order_ids"] = [x for x in client["order_ids"] if int(x) != oid]
        self.save_data()
        self.refresh_clients_treeview()
        self.refresh_client_details(cid)


    def on_orders_right_click(self, event):
        row = self.orders_tree.identify_row(event.y)
        if row:
            self.orders_tree.selection_set(row)
            try:
                self.orders_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.orders_menu.grab_release()

    def on_clients_right_click(self, event):
        row = self.clients_tree.identify_row(event.y)
        if row:
            self.clients_tree.selection_set(row)
            try:
                self.clients_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.clients_menu.grab_release()

    def add_client(self):
        name = self.client_name_var.get().strip()
        if not name:
            messagebox.showwarning("Erro", "Nome do cliente é obrigatório.")
            return
        sel = self.client_orders_lb.curselection()
        order_ids = []
        for i in sel:
            txt = self.client_orders_lb.get(i)
            oid = int(txt.split(":", 1)[0])
            order_ids.append(oid)

        status = self.client_status_var.get() or "Pendente"
        client = {
            "id": int(self.data.get("next_client_id", 1)),
            "name": name,
            "order_ids": order_ids,
            "status": status,
        }
        self.data.setdefault("clients", []).append(client)
        self.data["next_client_id"] = client["id"] + 1
        self.save_data()
        self.refresh_clients_treeview()
        self.clear_client_form()

    def clear_client_form(self):
        self.client_name_var.set("")
        self.client_status_var.set("Pendente")
        self.client_orders_lb.selection_clear(0, tk.END)
        self.update_client_btn.configure(state=tk.DISABLED)

    def refresh_clients_treeview(self):
        self.refresh_client_orders_list()
        self.clients_tree.delete(*self.clients_tree.get_children())
        for c in self.data.get("clients", []):
            total = 0.0
            for oid in c.get("order_ids", []):
                o = self.find_order(oid)
                if o:
                    total += float(o.get("price", 0.0))
            self.clients_tree.insert("", "end", iid=str(c["id"]), values=(c["name"], c.get("status", ""), f"{total:.2f}"))
        # atualizar detalhes do cliente atualmente selecionado (se houver)
        try:
            self.refresh_client_details_for_selected_client()
        except Exception:
            pass

    def show_client_details(self):
        sel = self.clients_tree.selection()
        if not sel:
            # limpar detalhes
            try:
                self.client_details_tree.delete(*self.client_details_tree.get_children())
                self.client_total_label.config(text="Total: R$ 0.00")
                self.client_break_label.config(text="Pix direto: R$ 0.00  —  Anúncio/Frete: R$ 0.00")
            except Exception:
                pass
            return
        iid = sel[0]
        try:
            cid = int(iid)
        except Exception:
            return
        self.refresh_client_details(cid)

    def find_client(self, cid):
        for c in self.data.get("clients", []):
            if int(c.get("id")) == int(cid):
                return c
        return None

    def edit_selected_client(self):
        sel = self.clients_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um cliente para editar.")
            return
        iid = sel[0]
        client = self.find_client(int(iid))
        if not client:
            return
        self.client_name_var.set(client.get("name", ""))
        self.client_status_var.set(client.get("status", "Pendente"))
        # selecionar pedidos na listbox
        self.client_orders_lb.selection_clear(0, tk.END)
        ids = client.get("order_ids", [])
        for i in range(self.client_orders_lb.size()):
            txt = self.client_orders_lb.get(i)
            oid = int(txt.split(":", 1)[0])
            if oid in ids:
                self.client_orders_lb.selection_set(i)
        self.update_client_btn.configure(state=tk.NORMAL)
        self._editing_client_id = client["id"]
        # atualizar detalhes do cliente ao entrar em modo de edição
        try:
            self.refresh_client_details(client["id"])
        except Exception:
            pass

    def update_client(self):
        cid = getattr(self, "_editing_client_id", None)
        if cid is None:
            return
        client = self.find_client(cid)
        if not client:
            messagebox.showerror("Erro", "Cliente não encontrado.")
            return
        name = self.client_name_var.get().strip()
        if not name:
            messagebox.showwarning("Erro", "Nome do cliente é obrigatório.")
            return
        sel = self.client_orders_lb.curselection()
        order_ids = []
        for i in sel:
            txt = self.client_orders_lb.get(i)
            oid = int(txt.split(":", 1)[0])
            order_ids.append(oid)
        status = self.client_status_var.get() or "Pendente"
        client.update({"name": name, "order_ids": order_ids, "status": status})
        self.save_data()
        self.refresh_clients_treeview()
        self.clear_client_form()

    def remove_selected_client(self):
        sel = self.clients_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione um cliente para remover.")
            return
        if not messagebox.askyesno("Confirmar", "Remover o cliente selecionado?"):
            return
        iid = sel[0]
        cid = int(iid)
        self.data["clients"] = [c for c in self.data.get("clients", []) if int(c.get("id")) != cid]
        self.save_data()
        self.refresh_clients_treeview()

    # ---------------- Finance Tab ----------------
    def build_finance_tab(self, parent):
        # Layout simples: indicadores (cofrinho/resina) em cima, ações no meio, transações abaixo
        top = ttk.Frame(parent)
        top.pack(fill=tk.X, padx=8, pady=8)

        # Indicadores
        ind_frame = ttk.Frame(top)
        ind_frame.pack(fill=tk.X)
        ttk.Label(ind_frame, text="Cofrinho: ").grid(row=0, column=0, sticky=tk.W)
        self.cofrinho_label = ttk.Label(ind_frame, text="R$ 0.00", font=(None, 10, "bold"))
        self.cofrinho_label.grid(row=0, column=1, sticky=tk.W, padx=(0,12))

        ttk.Label(ind_frame, text="Resina salva: ").grid(row=0, column=2, sticky=tk.W)
        self.resina_label = ttk.Label(ind_frame, text="R$ 0.00", font=(None, 10, "bold"))
        self.resina_label.grid(row=0, column=3, sticky=tk.W, padx=(0,12))

        ttk.Label(ind_frame, text="Restante p/ resina: ").grid(row=0, column=4, sticky=tk.W)
        self.resina_remaining_label = ttk.Label(ind_frame, text="R$ 0.00")
        self.resina_remaining_label.grid(row=0, column=5, sticky=tk.W)

        # Ações: registrar receita
        actions = ttk.LabelFrame(parent, text="Registrar receita")
        actions.pack(fill=tk.X, padx=8, pady=(0,8))
        arow = ttk.Frame(actions)
        arow.pack(fill=tk.X, padx=6, pady=6)
        ttk.Label(arow, text="Valor (R$):").grid(row=0, column=0, sticky=tk.W)
        self.finance_amount_var = tk.StringVar()
        ttk.Entry(arow, textvariable=self.finance_amount_var, width=14).grid(row=0, column=1, padx=6)

        ttk.Label(arow, text="Descrição:").grid(row=0, column=2, sticky=tk.W)
        self.finance_desc_var = tk.StringVar()
        ttk.Entry(arow, textvariable=self.finance_desc_var, width=36).grid(row=0, column=3, padx=6)

        self.finance_split_half_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(arow, text="Separar metade para cofrinho", variable=self.finance_split_half_var).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(6,0))

        ttk.Label(arow, text="Alocar p/ resina (R$):").grid(row=1, column=2, sticky=tk.W, padx=(6,0))
        self.finance_resina_alloc_var = tk.StringVar(value="")
        ttk.Entry(arow, textvariable=self.finance_resina_alloc_var, width=12).grid(row=1, column=3, sticky=tk.W)

        self.finance_auto_resina_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(arow, text="Alocar automaticamente o necessário para resina", variable=self.finance_auto_resina_var).grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(6,0))

        ttk.Label(arow, text="Meta resina (R$):").grid(row=2, column=3, sticky=tk.E)
        self.finance_resina_target_var = tk.StringVar(value=f"{self.data.get('finance',{}).get('resina_target',180.0):.2f}")
        ttk.Entry(arow, textvariable=self.finance_resina_target_var, width=12).grid(row=2, column=4, sticky=tk.W, padx=(6,0))

        btns = ttk.Frame(actions)
        btns.pack(fill=tk.X, padx=6, pady=(0,8))
        ttk.Button(btns, text="Registrar receita", command=self.add_finance_transaction).pack(side=tk.LEFT)
        ttk.Button(btns, text="Remover transação selecionada", command=self.remove_finance_transaction).pack(side=tk.LEFT, padx=6)
        ttk.Button(btns, text="Atualizar meta resina", command=self.set_resina_target).pack(side=tk.LEFT, padx=6)

        # Transações
        tx_frame = ttk.LabelFrame(parent, text="Transações financeiras")
        tx_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0,8))

        cols = ("date", "desc", "amount", "cofrinho", "resina", "spending")
        self.finance_tree = ttk.Treeview(tx_frame, columns=cols, show="headings", selectmode="browse")
        for c, text in zip(cols, ["Data", "Descrição", "Valor (R$)", "Cofrinho (R$)", "Resina (R$)", "Disponível (R$)"]):
            self.finance_tree.heading(c, text=text)
        self.finance_tree.column("date", width=140)
        self.finance_tree.column("desc", width=260)
        self.finance_tree.column("amount", width=100, anchor=tk.E)
        self.finance_tree.column("cofrinho", width=100, anchor=tk.E)
        self.finance_tree.column("resina", width=100, anchor=tk.E)
        self.finance_tree.column("spending", width=100, anchor=tk.E)

        vs = ttk.Scrollbar(tx_frame, orient=tk.VERTICAL, command=self.finance_tree.yview)
        self.finance_tree.configure(yscroll=vs.set)
        self.finance_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        vs.pack(side=tk.RIGHT, fill=tk.Y)

        # Cults3D calculator (simples)
        calc_frame = ttk.LabelFrame(parent, text="Calculadora Cults3D")
        calc_frame.pack(fill=tk.X, padx=8, pady=(0,8))
        ttk.Label(calc_frame, text="Preço no Cults3D (R$):").grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        self.cults_price_var = tk.StringVar()
        ttk.Entry(calc_frame, textvariable=self.cults_price_var, width=12).grid(row=0, column=1, sticky=tk.W)
        ttk.Label(calc_frame, text="Preço venda (R$):").grid(row=0, column=2, sticky=tk.W)
        self.sold_price_var = tk.StringVar()
        ttk.Entry(calc_frame, textvariable=self.sold_price_var, width=12).grid(row=0, column=3, sticky=tk.W)
        ttk.Label(calc_frame, text="Markup % (sugestão):").grid(row=0, column=4, sticky=tk.W)
        self.cults_markup_var = tk.StringVar(value="25")
        ttk.Entry(calc_frame, textvariable=self.cults_markup_var, width=8).grid(row=0, column=5, sticky=tk.W)
        ttk.Button(calc_frame, text="Calcular margem", command=self.calc_cults_margin).grid(row=0, column=6, padx=6)

        self.cults_result_label = ttk.Label(calc_frame, text="")
        self.cults_result_label.grid(row=1, column=0, columnspan=7, sticky=tk.W, padx=6, pady=(0,6))

        self.refresh_finance_view()

    def add_finance_transaction(self):
        s = self.finance_amount_var.get().strip().replace(",", ".")
        desc = self.finance_desc_var.get().strip()
        if not s:
            messagebox.showwarning("Erro", "Informe um valor para registrar.")
            return
        try:
            amount = float(s)
        except Exception:
            messagebox.showwarning("Erro", "Valor inválido.")
            return

        split_half = bool(self.finance_split_half_var.get())
        if split_half:
            cofrinho_amt = round(amount / 2.0, 2)
            remaining = round(amount - cofrinho_amt, 2)
        else:
            cofrinho_amt = 0.0
            remaining = round(amount, 2)

        # calcular alocação para resina
        try:
            resina_alloc = float(self.finance_resina_alloc_var.get().strip().replace(",", ".")) if self.finance_resina_alloc_var.get().strip() else 0.0
        except Exception:
            resina_alloc = 0.0
        auto = bool(self.finance_auto_resina_var.get())
        resina_target = float(self.data.get("finance", {}).get("resina_target", 180.0))
        resina_saved = float(self.data.get("finance", {}).get("resina_saved", 0.0))
        remaining_needed = max(resina_target - resina_saved, 0.0)
        if auto:
            to_resina = round(min(remaining, remaining_needed), 2)
        else:
            to_resina = round(min(remaining, resina_alloc), 2)

        spending = round(remaining - to_resina, 2)

        # atualizar saldos
        f = self.data.setdefault("finance", {})
        f["cofrinho"] = round(float(f.get("cofrinho", 0.0)) + cofrinho_amt, 2)
        f["resina_saved"] = round(float(f.get("resina_saved", 0.0)) + to_resina, 2)
        tx = {
            "id": datetime.datetime.now().strftime("%Y%m%d%H%M%S%f"),
            "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "desc": desc,
            "amount": round(amount, 2),
            "cofrinho": cofrinho_amt,
            "resina": to_resina,
            "spending": spending,
        }
        f.setdefault("transactions", []).append(tx)
        self.save_data()
        self.refresh_finance_view()
        self.finance_amount_var.set("")
        self.finance_desc_var.set("")
        self.finance_resina_alloc_var.set("")

    def refresh_finance_view(self):
        f = self.data.setdefault("finance", {})
        cofrinho = float(f.get("cofrinho", 0.0))
        resina_saved = float(f.get("resina_saved", 0.0))
        resina_target = float(f.get("resina_target", 180.0))
        remaining = max(resina_target - resina_saved, 0.0)
        self.cofrinho_label.config(text=f"R$ {cofrinho:.2f}")
        self.resina_label.config(text=f"R$ {resina_saved:.2f}")
        self.resina_remaining_label.config(text=f"R$ {remaining:.2f}")

        # atualizar treeview
        try:
            self.finance_tree.delete(*self.finance_tree.get_children())
        except Exception:
            pass
        for tx in f.get("transactions", []):
            self.finance_tree.insert("", "end", iid=tx.get("id"), values=(tx.get("date"), tx.get("desc"), f"{tx.get('amount',0.0):.2f}", f"{tx.get('cofrinho',0.0):.2f}", f"{tx.get('resina',0.0):.2f}", f"{tx.get('spending',0.0):.2f}"))

    def remove_finance_transaction(self):
        sel = self.finance_tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Selecione uma transação para remover.")
            return
        if not messagebox.askyesno("Confirmar", "Remover a transação selecionada e reverter os saldos?"):
            return
        tid = sel[0]
        f = self.data.setdefault("finance", {})
        txs = f.get("transactions", [])
        tx = next((t for t in txs if t.get("id") == tid), None)
        if not tx:
            messagebox.showerror("Erro", "Transação não encontrada.")
            return
        # reverter saldos
        f["cofrinho"] = round(float(f.get("cofrinho", 0.0)) - float(tx.get("cofrinho", 0.0)), 2)
        f["resina_saved"] = round(float(f.get("resina_saved", 0.0)) - float(tx.get("resina", 0.0)), 2)
        # remover transação
        f["transactions"] = [t for t in txs if t.get("id") != tid]
        self.save_data()
        self.refresh_finance_view()

    def set_resina_target(self):
        s = self.finance_resina_target_var.get().strip().replace(",", ".")
        try:
            val = float(s)
        except Exception:
            messagebox.showwarning("Erro", "Valor da meta inválido.")
            return
        f = self.data.setdefault("finance", {})
        f["resina_target"] = round(val, 2)
        self.save_data()
        self.refresh_finance_view()

    def calc_cults_margin(self):
        s_cults = self.cults_price_var.get().strip().replace(",", ".")
        s_sold = self.sold_price_var.get().strip().replace(",", ".")
        s_markup = self.cults_markup_var.get().strip().replace(",", ".")
        try:
            cults = float(s_cults) if s_cults else 0.0
            sold = float(s_sold) if s_sold else 0.0
            markup = float(s_markup) if s_markup else 25.0
        except Exception:
            messagebox.showwarning("Erro", "Valores inválidos na calculadora Cults3D.")
            return
        suggested = cults * (1.0 + markup / 100.0)
        if sold > 0:
            profit = sold - cults
            margin = (profit / sold * 100.0) if sold else 0.0
            res = f"Lucro bruto: R$ {profit:.2f} — Margem: {margin:.1f}% — Sugestão de venda com markup {markup:.0f}%: R$ {suggested:.2f}"
        else:
            res = f"Sugestão de venda com markup {markup:.0f}%: R$ {suggested:.2f}"
        self.cults_result_label.config(text=res)


if __name__ == "__main__":
    app = OrdersApp()
    app.mainloop()
