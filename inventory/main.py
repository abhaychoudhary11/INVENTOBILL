import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import simpledialog
from datetime import datetime, timedelta
import os
import mysql.connector
from mysql.connector import Error
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as pdf_canvas
import pandas as pd
from PIL import Image, ImageTk, ImageDraw


INVOICES_DIR = "invoices"
REPORTS_DIR = "reports"
SHOP_NAME = "Abhay Traders"
SHOP_ADDRESS = "123 Ujjain"
SHOP_PHONE = "+91-9407185994"
TAX_PERCENT_DEFAULT = 0.0
BACKGROUND_IMAGE = os.path.join("assets", "bg1.jpg")  

def get_connection():
    return mysql.connector.connect(
        host= "localhost",
        user= "root",
        password= "Sona0807",
        database= "shop_inventory",
        autocommit=True,
    )

def ensure_sample_background():
    try:
        assets_dir = os.path.dirname(BACKGROUND_IMAGE)
        if assets_dir and not os.path.exists(assets_dir):
            os.makedirs(assets_dir, exist_ok=True)
        if not os.path.exists(BACKGROUND_IMAGE):
            w, h = 1600, 1000
            img = Image.new("RGB", (w, h), "#000")
            draw = ImageDraw.Draw(img)
            start = (32, 201, 151)
            end = (88, 86, 214)
            for y in range(h):
                r = int(start[0] + (end[0] - start[0]) * y / h)
                g = int(start[1] + (end[1] - start[1]) * y / h)
                b = int(start[2] + (end[2] - start[2]) * y / h)
                draw.line([(0, y), (w, y)], fill=(r, g, b))
            
            for i in range(12):
                radius = 60 + i * 20
                color = (255 - i*12, 255 - i*8, 220)
                draw.ellipse([(w*0.75 - radius, h*0.3 - radius), (w*0.75 + radius, h*0.3 + radius)], outline=color, width=2)
            img.save(BACKGROUND_IMAGE, quality=90)
    except Exception:
        pass
class BackgroundFrame(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.bg_image_tk = None
        self.content_window = None
        self.bind("<Configure>", self._redraw)
        self._load_bg_image()

    def _load_bg_image(self):
        try:
            if os.path.exists(BACKGROUND_IMAGE):
                self.bg_image = Image.open(BACKGROUND_IMAGE)
            else:
                self.bg_image = None
        except Exception:
            self.bg_image = None

    def _draw_gradient(self, w, h):
        
        start = (32, 201, 151)
        end = (88, 86, 214)
        steps = max(1, h)
        for i in range(steps):
            r = int(start[0] + (end[0] - start[0]) * i / steps)
            g = int(start[1] + (end[1] - start[1]) * i / steps)
            b = int(start[2] + (end[2] - start[2]) * i / steps)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_line(0, i, w, i, fill=color, tags=("bg",))

    def _redraw(self, event=None):
        
        self.canvas.delete("bg")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 2 or h < 2:
            return
        if self.bg_image is not None:
            img = self.bg_image.resize((w, h), Image.LANCZOS)
            self.bg_image_tk = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_image_tk, tags=("bg",))
        
            self.canvas.create_rectangle(0, 0, w, h, fill="#000000", stipple="gray25", outline="", tags=("bg",))
        else:
            self._draw_gradient(w, h)
        
        if self.content_window is not None:
            self.canvas.coords(self.content_window, w/2, h/2)
            self.canvas.itemconfig(self.content_window, width=int(w*0.96), height=int(h*0.96))

    def place_widget(self, widget, **kwargs):
        
        if self.content_window is not None:
            try:
                self.canvas.delete(self.content_window)
            except Exception:
                pass
        w = max(100, self.winfo_width())
        h = max(100, self.winfo_height())
        self.content_window = self.canvas.create_window(
            w/2, h/2, anchor=tk.CENTER, window=widget, width=int(w*0.96), height=int(h*0.96)
        )


def apply_theme(root):
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    primary = "#4f46e5"  # indigo-600
    accent = "#06b6d4"   # cyan-500
    bg = "#0f172a"       # slate-900
    fg = "#e2e8f0"       # slate-200

    root.configure(bg=bg)
    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 10))
    style.configure("TButton", background=primary, foreground="#ffffff", font=("Segoe UI", 10, "bold"), padding=6)
    style.map("TButton", background=[("active", accent)])
    style.configure("TEntry", padding=4)
    style.configure("Treeview", background="#1a1f2e", fieldbackground="#1a1f2e", foreground=fg, rowheight=26)
    style.configure("Treeview.Heading", background=primary, foreground="#ffffff", font=("Segoe UI", 10, "bold"))
    style.configure("TNotebook", background=bg, tabposition="n")
    style.configure("TNotebook.Tab", padding=(16, 8), font=("Segoe UI", 10, "bold"))
    style.map("TNotebook.Tab", background=[("selected", primary)], foreground=[("selected", "#ffffff")])


class InventoryManager(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build_ui()
        self._load_all()

    def _get_categories(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT DISTINCT category FROM product WHERE category IS NOT NULL AND category != '' ORDER BY category")
            categories = [row[0] for row in cur.fetchall()]
            cur.close(); conn.close()
            return categories
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load categories: {e}")
            return []

    def _on_category_select(self, event=None):
        # This method is called when a category is selected from the dropdown
        pass

    def _on_category_typing(self, event):
        # This method allows typing in the combobox
        value = event.widget.get()
        if value == "+ Add New Category":
            self.cat_combobox.set('')
            self.cat_combobox.focus()
            return
            
        # Filter categories based on input
        categories = self._get_categories()
        filtered = [cat for cat in categories if value.lower() in cat.lower()]
        
        # Update combobox values
        if value and value not in categories:
            filtered = [value] + filtered  # Show current input at top if not in categories
        if filtered or value:
            filtered.append("+ Add New Category")
        self.cat_combobox['values'] = filtered
        
        # Keep the text and set the cursor position
        self.cat_combobox.set(value)
        self.cat_combobox.icursor(tk.END)

    def _build_ui(self):    
        outer = ttk.Frame(self)
        outer.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        card = ttk.Frame(outer)
        card.pack(fill=tk.X, pady=(0, 10))
        title = ttk.Label(card, text="Inventory Management", font=("Segoe UI", 14, "bold"))
        title.pack(side=tk.LEFT)

        form = ttk.Frame(outer)
        form.pack(fill=tk.X, pady=5)
        self.name_var = tk.StringVar()
        self.cat_var = tk.StringVar()
        self.qty_var = tk.IntVar()
        self.price_var = tk.DoubleVar()

        ttk.Label(form, text="Product Name").grid(row=0, column=0, padx=5, pady=2, sticky=tk.W)
        ttk.Entry(form, textvariable=self.name_var, width=25).grid(row=0, column=1, padx=5, sticky=tk.W)
        ttk.Label(form, text="Category").grid(row=0, column=2, padx=5, pady=2, sticky=tk.W)
        
        # Create combobox for categories
        categories = self._get_categories()
        if categories:  # Only add "Add New Category" if there are existing categories
            categories.append("+ Add New Category")
        
        self.cat_combobox = ttk.Combobox(
            form, 
            textvariable=self.cat_var, 
            values=categories,
            width=20,
            postcommand=lambda: self.cat_combobox.config(values=self._get_categories() + ["+ Add New Category"])
        )
        self.cat_combobox.grid(row=0, column=3, padx=5, sticky=tk.W)
        self.cat_combobox.bind('<KeyRelease>', self._on_category_typing)
        self.cat_combobox.bind('<<ComboboxSelected>>', self._on_category_typing)
        
        ttk.Label(form, text="Quantity").grid(row=1, column=0, padx=5, pady=2, sticky=tk.W)
        ttk.Entry(form, textvariable=self.qty_var, width=10).grid(row=1, column=1, padx=5, sticky=tk.W)
        ttk.Label(form, text="Price").grid(row=1, column=2, padx=5, pady=2, sticky=tk.W)
        ttk.Entry(form, textvariable=self.price_var, width=10).grid(row=1, column=3, padx=5, sticky=tk.W)

        btns = ttk.Frame(outer)
        btns.pack(fill=tk.X, pady=5)
        ttk.Button(btns, text="Add", command=self.add_product).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Update", command=self.update_product).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Delete", command=self.delete_product).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Search", command=self.search_product).pack(side=tk.LEFT, padx=4)
        ttk.Button(btns, text="Refresh", command=self._load_all).pack(side=tk.LEFT, padx=4)

        self.tree = ttk.Treeview(outer, columns=("id","name","category","quantity","price"), show="headings", height=14)
        for col, txt, w in [("id","ID",60),("name","Product Name",240),("category","Category",180),("quantity","Qty",80),("price","Price",120)]:
            self.tree.heading(col, text=txt)
            self.tree.column(col, width=w, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True)

    def _load_all(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT product_id, name, category, quantity, price FROM product ORDER BY product_id DESC")
            for row in cur.fetchall():
                self.tree.insert("", tk.END, values=row)
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load products: {e}")

    def add_product(self):
        name = self.name_var.get().strip()
        category = self.cat_var.get().strip()
        try:
            qty = int(self.qty_var.get())
            price = float(self.price_var.get())
        except Exception:
            messagebox.showwarning("Validation", "Quantity and price must be numeric")
            return
        if not name:
            messagebox.showwarning("Validation", "Name is required")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM product WHERE name=%s", (name,))
            if cur.fetchone():
                messagebox.showwarning("Validation", "Product with same name exists")
            else:
                cur.execute("INSERT INTO product(name, category, quantity, price) VALUES(%s,%s,%s,%s)", (name, category, qty, price))
                conn.commit()
                self._load_all()
                self._clear_form()
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add product: {e}")

    def update_product(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showinfo("Select", "Select a product to update")
            return
        vals = self.tree.item(sel, "values")
        pid = vals[0]
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "UPDATE product SET name=%s, category=%s, quantity=%s, price=%s WHERE product_id=%s",
                (self.name_var.get().strip(), self.cat_var.get().strip(), int(self.qty_var.get()), float(self.price_var.get()), pid),
            )
            conn.commit()
            self._load_all()
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update: {e}")

    def delete_product(self):
        sel = self.tree.focus()
        if not sel:
            messagebox.showinfo("Select", "Select a product to delete")
            return
        vals = self.tree.item(sel, "values")
        pid = vals[0]
        if not messagebox.askyesno("Confirm", "Delete selected product?"):
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM product WHERE product_id=%s", (pid,))
            conn.commit()
            self._load_all()
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete: {e}")

    def search_product(self):
        q = simpledialog.askstring("Search", "Enter product ID or name contains:")
        if q is None:
            return
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            conn = get_connection()
            cur = conn.cursor()
            if q.isdigit():
                cur.execute("SELECT product_id,name,category,quantity,price FROM product WHERE product_id=%s", (int(q),))
            else:
                cur.execute("SELECT product_id,name,category,quantity,price FROM product WHERE name LIKE %s", (f"%{q}%",))
            for row in cur.fetchall():
                self.tree.insert("", tk.END, values=row)
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Search failed: {e}")

    def _clear_form(self):
        self.name_var.set("")
        self.cat_var.set("")
        self.qty_var.set(0)
        self.price_var.set(0.0)
        self.price_var.set(0.0)


class BillingSystem(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.cart = []
        self._build_ui()

    def _build_ui(self):
        outer = ttk.Frame(self)
        outer.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        title = ttk.Label(outer, text="Billing System", font=("Segoe UI", 14, "bold"))
        title.pack(anchor=tk.W, pady=(0, 6))

        top = ttk.Frame(outer)
        top.pack(fill=tk.X, pady=5)
        self.search_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.search_var, width=30).pack(side=tk.LEFT, padx=5)
        ttk.Button(top, text="Search & Add", command=self.search_and_add).pack(side=tk.LEFT)
        ttk.Label(top, text="Qty").pack(side=tk.LEFT, padx=(15,5))
        self.qty_var = tk.IntVar(value=1)
        ttk.Entry(top, textvariable=self.qty_var, width=6).pack(side=tk.LEFT)

        mid = ttk.Frame(outer)
        mid.pack(fill=tk.BOTH, expand=True)
        self.cart_tree = ttk.Treeview(mid, columns=("pid","name","price","qty","subtotal"), show="headings", height=10)
        for c, h, w in [("pid","ID",60),("name","Product Name",320),("price","Price",120),("qty","Qty",80),("subtotal","Subtotal",140)]:
            self.cart_tree.heading(c, text=h)
            self.cart_tree.column(c, width=w, anchor=tk.CENTER)
        self.cart_tree.pack(fill=tk.BOTH, expand=True)

        bottom = ttk.Frame(outer)
        bottom.pack(fill=tk.X, pady=6)
        self.tax_var = tk.DoubleVar(value=TAX_PERCENT_DEFAULT)
        self.discount_var = tk.DoubleVar(value=0.0)
        ttk.Label(bottom, text="Tax %").pack(side=tk.LEFT)
        ttk.Entry(bottom, textvariable=self.tax_var, width=6).pack(side=tk.LEFT, padx=(0,10))
        ttk.Label(bottom, text="Discount %").pack(side=tk.LEFT)
        ttk.Entry(bottom, textvariable=self.discount_var, width=6).pack(side=tk.LEFT, padx=(0,20))
        ttk.Button(bottom, text="Remove Selected", command=self.remove_selected).pack(side=tk.LEFT)
        ttk.Button(bottom, text="Clear Cart", command=self.clear_cart).pack(side=tk.LEFT, padx=5)
        ttk.Button(bottom, text="Checkout", command=self.checkout).pack(side=tk.RIGHT)
        self.total_lbl = ttk.Label(bottom, text="Total: 0.00")
        self.total_lbl.pack(side=tk.RIGHT, padx=15)

    def search_and_add(self):
        q = self.search_var.get().strip()
        if not q:
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            if q.isdigit():
                cur.execute("SELECT product_id, name, price, quantity FROM product WHERE product_id=%s", (int(q),))
            else:
                cur.execute("SELECT product_id, name, price, quantity FROM product WHERE name LIKE %s LIMIT 1", (f"%{q}%",))
            row = cur.fetchone()
            cur.close(); conn.close()
            if not row:
                messagebox.showinfo("Not found", "Product not found")
                return
            pid, name, price, stock = row
            qty = max(1, int(self.qty_var.get()))
            if qty > stock:
                messagebox.showwarning("Stock", f"Only {stock} in stock")
                return
            for i, it in enumerate(self.cart):
                if it[0] == pid:
                    new_qty = it[3] + qty
                    if new_qty > stock:
                        messagebox.showwarning("Stock", f"Only {stock} in stock")
                        return
                    self.cart[i] = (pid, name, price, new_qty, price*new_qty)
                    break
            else:
                self.cart.append((pid, name, price, qty, price*qty))
            self._refresh_cart()
        except Exception as e:
            messagebox.showerror("Error", f"Search failed: {e}")

    def _refresh_cart(self):
        for i in self.cart_tree.get_children():
            self.cart_tree.delete(i)
        for it in self.cart:
            self.cart_tree.insert("", tk.END, values=it)
        self._update_total()

    def _update_total(self):
        subtotal = sum(it[4] for it in self.cart)
        tax = subtotal * (float(self.tax_var.get())/100.0)
        disc = subtotal * (float(self.discount_var.get())/100.0)
        total = max(0.0, subtotal + tax - disc)
        self.total_lbl.config(text=f"Total: {total:.2f}")
        return subtotal, tax, disc, total

    def remove_selected(self):
        sel = self.cart_tree.focus()
        if not sel:
            return
        pid = int(self.cart_tree.item(sel, "values")[0])
        self.cart = [c for c in self.cart if c[0] != pid]
        self._refresh_cart()

    def clear_cart(self):
        self.cart = []
        self._refresh_cart()

    def checkout(self):
        if not self.cart:
            messagebox.showinfo("Cart", "Cart is empty")
            return
        cust = simpledialog.askstring("Customer", "Enter customer name:")
        if cust is None:
            return
        try:
            subtotal, tax, disc, total = self._update_total()
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO bills(customer_name, date, total) VALUES(%s,%s,%s)", (cust, datetime.now(), total))
            bill_id = cur.lastrowid
            for pid, name, price, qty, st in self.cart:
                cur.execute("INSERT INTO bill_items(bill_id, product_id, quantity, subtotal) VALUES(%s,%s,%s,%s)", (bill_id, pid, qty, st))
                cur.execute("UPDATE product SET quantity = quantity - %s WHERE product_id=%s", (qty, pid))
            conn.commit()
            cur.close(); conn.close()
            pdf_path = self._generate_invoice_pdf(bill_id, cust, subtotal, tax, disc, total)
            self._export_bill_excel(bill_id)
            messagebox.showinfo("Success", f"Bill saved. Invoice: {pdf_path}")
            self.clear_cart()
        except Exception as e:
            messagebox.showerror("Error", f"Checkout failed: {e}")

    def _generate_invoice_pdf(self, bill_id, customer, subtotal, tax, disc, total):
        os.makedirs(INVOICES_DIR, exist_ok=True)
        filename = os.path.join(INVOICES_DIR, f"invoice_{bill_id}.pdf")
        c = pdf_canvas.Canvas(filename, pagesize=A4)
        w, h = A4
        y = h - 40
        c.setFont("Helvetica-Bold", 16)
        c.drawString(40, y, SHOP_NAME)
        c.setFont("Helvetica", 10)
        c.drawString(40, y-16, SHOP_ADDRESS)
        c.drawString(40, y-30, SHOP_PHONE)
        c.drawRightString(w-40, y, datetime.now().strftime("%Y-%m-%d %H:%M"))
        y -= 60
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, f"Invoice #{bill_id}")
        c.setFont("Helvetica", 11)
        c.drawString(40, y-18, f"Customer: {customer}")
        y -= 40
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, y, "ID")
        c.drawString(90, y, "Name")
        c.drawRightString(360, y, "Price")
        c.drawRightString(440, y, "Qty")
        c.drawRightString(w-40, y, "Subtotal")
        y -= 12
        c.line(40, y, w-40, y)
        y -= 16
        c.setFont("Helvetica", 10)
        for pid, name, price, qty, st in self.cart:
            if y < 100:
                c.showPage(); y = h - 60
            c.drawString(40, y, str(pid))
            c.drawString(90, y, name[:40])
            c.drawRightString(360, y, f"{price:.2f}")
            c.drawRightString(440, y, str(qty))
            c.drawRightString(w-40, y, f"{st:.2f}")
            y -= 18
        y -= 10
        c.line(40, y, w-40, y)
        y -= 20
        c.drawRightString(500, y, "Subtotal:"); c.drawRightString(w-40, y, f"{subtotal:.2f}"); y -= 16
        c.drawRightString(500, y, f"Tax ({self.tax_var.get():.2f}%):"); c.drawRightString(w-40, y, f"{tax:.2f}"); y -= 16
        c.drawRightString(500, y, f"Discount ({self.discount_var.get():.2f}%):"); c.drawRightString(w-40, y, f"{disc:.2f}"); y -= 16
        c.setFont("Helvetica-Bold", 12)
        c.drawRightString(500, y, "Total:"); c.drawRightString(w-40, y, f"{total:.2f}")
        c.save()
        return filename

    def _export_bill_excel(self, bill_id):
        os.makedirs(REPORTS_DIR, exist_ok=True)
        try:
            conn = get_connection()
            q = (
                "SELECT bi.item_id, bi.bill_id, bi.product_id, p.name, bi.quantity, bi.subtotal "
                "FROM bill_items bi JOIN product p ON p.product_id = bi.product_id WHERE bi.bill_id = %s"
            )
            df = pd.read_sql(q, conn, params=(bill_id,))
            out = os.path.join(REPORTS_DIR, f"bill_{bill_id}.xlsx")
            df.to_excel(out, index=False)
            conn.close()
        except Exception:
            pass


class ReportGenerator(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build_ui()

    def _build_ui(self):
        outer = ttk.Frame(self)
        outer.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        title = ttk.Label(outer, text="Reporting", font=("Segoe UI", 14, "bold"))
        title.pack(anchor=tk.W, pady=(0, 6))

        top = ttk.Frame(outer)
        top.pack(fill=tk.X, pady=5)
        self.range_var = tk.StringVar(value="Daily")
        ttk.Label(top, text="Range").pack(side=tk.LEFT)
        ttk.Combobox(top, textvariable=self.range_var, values=["Daily","Weekly","Monthly"], width=10, state="readonly").pack(side=tk.LEFT, padx=5)
        ttk.Label(top, text="Category").pack(side=tk.LEFT, padx=(10,5))
        self.cat_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.cat_var, width=20).pack(side=tk.LEFT)
        ttk.Button(top, text="Load", command=self.load).pack(side=tk.LEFT, padx=10)
        ttk.Button(top, text="Export Excel", command=self.export_excel).pack(side=tk.LEFT)

        self.tree = ttk.Treeview(outer, columns=("bill_id","date","customer","total"), show="headings", height=14)
        for c, h, w in [("bill_id","Bill ID",100),("date","Date",220),("customer","Customer",220),("total","Total",120)]:
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True)

    def _date_bounds(self):
        now = datetime.now()
        r = self.range_var.get()
        if r == "Daily":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif r == "Weekly":
            start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
        else:
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        return start, now

    def load(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            start, end = self._date_bounds()
            conn = get_connection()
            cur = conn.cursor()
            if self.cat_var.get().strip():
                cur.execute(
                    """
                    SELECT b.bill_id, b.date, b.customer_name, b.total
                    FROM bills b
                    WHERE b.date BETWEEN %s AND %s
                      AND EXISTS (
                        SELECT 1 FROM bill_items bi JOIN product p ON p.product_id=bi.product_id
                        WHERE bi.bill_id=b.bill_id AND p.category=%s
                      )
                    ORDER BY b.date DESC
                    """,
                    (start, end, self.cat_var.get().strip()),
                )
            else:
                cur.execute(
                    "SELECT bill_id, date, customer_name, total FROM bills WHERE date BETWEEN %s AND %s ORDER BY date DESC",
                    (start, end),
                )
            rows = cur.fetchall()
            for r in rows:
                self.tree.insert("", tk.END, values=r)
            cur.close(); conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load: {e}")

    def export_excel(self):
        os.makedirs(REPORTS_DIR, exist_ok=True)
        try:
            start, end = self._date_bounds()
            conn = get_connection()
            if self.cat_var.get().strip():
                q = (
                    "SELECT b.bill_id, b.date, b.customer_name, b.total "
                    "FROM bills b WHERE b.date BETWEEN %s AND %s AND EXISTS ("
                    "SELECT 1 FROM bill_items bi JOIN product p ON p.product_id=bi.product_id "
                    "WHERE bi.bill_id=b.bill_id AND p.category=%s) ORDER BY b.date DESC"
                )
                df = pd.read_sql(q, conn, params=(start, end, self.cat_var.get().strip()))
            else:
                q = "SELECT bill_id, date, customer_name, total FROM bills WHERE date BETWEEN %s AND %s ORDER BY date DESC"
                df = pd.read_sql(q, conn, params=(start, end))
            out = os.path.join(REPORTS_DIR, f"sales_{self.range_var.get().lower()}_{start.date()}_{end.date()}.xlsx")
            df.to_excel(out, index=False)
            conn.close()
            messagebox.showinfo("Export", f"Saved: {out}")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")


def main():
    root = tk.Tk()
    root.title("Shop Inventory Management and Billing System")
    root.geometry("1000x680")

    apply_theme(root)
    ensure_sample_background()

    bg = BackgroundFrame(root)
    bg.pack(fill=tk.BOTH, expand=True)

    nb_container = ttk.Frame(bg)
    nb = ttk.Notebook(nb_container)
    nb.pack(fill=tk.BOTH, expand=True)

    inv_tab = InventoryManager(nb)
    bill_tab = BillingSystem(nb)
    rep_tab = ReportGenerator(nb)

    nb.add(inv_tab, text="Inventory")
    nb.add(bill_tab, text="Billing")
    nb.add(rep_tab, text="Reporting")

    bg.place_widget(nb_container)

    root.mainloop()


if __name__ == "__main__":
    main()
