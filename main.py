# -*- coding: utf-8 -*-
"""
TharGyi POS & Stock Suite - Android APK Edition (Kivy + Firebase Realtime DB)
"""
import os
import json
import hashlib
import datetime
import threading
import urllib.request
import urllib.parse

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty, BooleanProperty, ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem

Window.softinput_mode = "below_target"

DEFAULT_SHOP_NAME = "THARGYI IT & ELECTRONIC"
DEFAULT_SHOP_PHONE = "09253074653"
DEFAULT_SHOP_ADDR = "No. 877, 18th St, Ward 7, Bogale"


def hash_pw(raw):
    return hashlib.sha256(str(raw).encode("utf-8")).hexdigest()


KV = """
<HeaderBar@BoxLayout>:
    size_hint_y: None
    height: dp(54)
    padding: [dp(12), dp(6)]
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: 0.06, 0.09, 0.16, 1
        Rectangle:
            pos: self.pos
            size: self.size

<CardBox@BoxLayout>:
    orientation: "vertical"
    padding: dp(10)
    spacing: dp(6)
    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(8)]

<PosRoot>:
    orientation: "vertical"
    canvas.before:
        Color:
            rgba: 0.94, 0.96, 0.98, 1
        Rectangle:
            pos: self.pos
            size: self.size

    HeaderBar:
        Label:
            text: app.shop_name
            bold: True
            font_size: "16sp"
            color: 0.22, 0.74, 0.97, 1
            halign: "left"
            valign: "middle"
            text_size: self.size
        Label:
            text: app.cloud_status
            font_size: "11sp"
            color: 0.8, 0.9, 1, 1
            size_hint_x: 0.45
            halign: "right"
            valign: "middle"
            text_size: self.size

    TabbedPanel:
        do_default_tab: False
        tab_width: root.width / 4.0
        tab_height: dp(42)
        background_color: 0.94, 0.96, 0.98, 1

        TabbedPanelItem:
            text: "POS Billing"
            BoxLayout:
                orientation: "vertical"
                padding: dp(8)
                spacing: dp(8)

                BoxLayout:
                    size_hint_y: None
                    height: dp(44)
                    spacing: dp(6)
                    TextInput:
                        id: pos_search
                        hint_text: "Scan QR/Code or Search Product..."
                        multiline: False
                        font_size: "14sp"
                        on_text: app.filter_products(self.text)
                        on_text_validate: app.quick_scan_add(self.text)
                    Button:
                        text: "Clear"
                        size_hint_x: None
                        width: dp(64)
                        background_normal: ""
                        background_color: 0.39, 0.45, 0.55, 1
                        on_release:
                            pos_search.text = ""
                            app.filter_products("")

                Label:
                    text: "Products (Tap to Add to Cart)"
                    size_hint_y: None
                    height: dp(22)
                    bold: True
                    color: 0.1, 0.15, 0.25, 1
                    halign: "left"
                    text_size: self.size

                ScrollView:
                    size_hint_y: 0.44
                    GridLayout:
                        id: prod_grid
                        cols: 1
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(4)

                CardBox:
                    size_hint_y: 0.56
                    BoxLayout:
                        size_hint_y: None
                        height: dp(26)
                        Label:
                            text: "Current Cart"
                            bold: True
                            color: 0.02, 0.37, 0.27, 1
                            halign: "left"
                            text_size: self.size
                        Button:
                            text: "Clear Cart"
                            size_hint_x: None
                            width: dp(84)
                            font_size: "12sp"
                            background_normal: ""
                            background_color: 0.86, 0.15, 0.15, 1
                            on_release: app.clear_cart()

                    ScrollView:
                        GridLayout:
                            id: cart_grid
                            cols: 1
                            size_hint_y: None
                            height: self.minimum_height
                            spacing: dp(4)

                    BoxLayout:
                        size_hint_y: None
                        height: dp(36)
                        spacing: dp(6)
                        TextInput:
                            id: cust_input
                            text: "Walk-in Customer"
                            hint_text: "Customer Name"
                            multiline: False
                            font_size: "13sp"
                        TextInput:
                            id: disc_input
                            text: "0"
                            hint_text: "Discount"
                            input_filter: "float"
                            multiline: False
                            size_hint_x: 0.35
                            font_size: "13sp"
                            on_text: app.recalc_cart()

                    BoxLayout:
                        size_hint_y: None
                        height: dp(36)
                        spacing: dp(6)
                        Button:
                            id: pay_mode_btn
                            text: "Cash"
                            size_hint_x: 0.42
                            bold: True
                            background_normal: ""
                            background_color: 0.01, 0.52, 0.78, 1
                            on_release: app.toggle_pay_mode()
                        TextInput:
                            id: paid_input
                            text: "0"
                            hint_text: "Paid Ks"
                            input_filter: "float"
                            multiline: False
                            font_size: "14sp"
                            on_text: app.recalc_cart()

                    BoxLayout:
                        size_hint_y: None
                        height: dp(28)
                        Label:
                            text: app.net_total_label
                            bold: True
                            font_size: "15sp"
                            color: 0.02, 0.59, 0.41, 1
                            halign: "left"
                            text_size: self.size
                        Label:
                            text: app.balance_label
                            bold: True
                            font_size: "13sp"
                            color: 0.88, 0.11, 0.28, 1
                            halign: "right"
                            text_size: self.size

                    Button:
                        text: "COMPLETE SALE"
                        size_hint_y: None
                        height: dp(44)
                        bold: True
                        font_size: "15sp"
                        background_normal: ""
                        background_color: 0.02, 0.59, 0.41, 1
                        on_release: app.complete_sale()

        TabbedPanelItem:
            text: "Stock"
            BoxLayout:
                orientation: "vertical"
                padding: dp(8)
                spacing: dp(6)

                CardBox:
                    size_hint_y: None
                    height: dp(215)
                    Label:
                        text: "Add / Update Stock Item"
                        bold: True
                        size_hint_y: None
                        height: dp(22)
                        color: 0.01, 0.41, 0.63, 1
                    BoxLayout:
                        size_hint_y: None
                        height: dp(38)
                        spacing: dp(6)
                        TextInput:
                            id: stk_code
                            hint_text: "QR / Code (e.g. TG-1009)"
                            multiline: False
                        Button:
                            text: "Auto Code"
                            size_hint_x: 0.35
                            background_normal: ""
                            background_color: 0.2, 0.25, 0.33, 1
                            on_release: app.gen_stock_code()
                    TextInput:
                        id: stk_name
                        hint_text: "Item Name"
                        multiline: False
                        size_hint_y: None
                        height: dp(38)
                    BoxLayout:
                        size_hint_y: None
                        height: dp(38)
                        spacing: dp(6)
                        TextInput:
                            id: stk_qty
                            hint_text: "Qty"
                            input_filter: "int"
                            multiline: False
                        TextInput:
                            id: stk_buy
                            hint_text: "Buy Price"
                            input_filter: "float"
                            multiline: False
                        TextInput:
                            id: stk_profit
                            text: "35"
                            hint_text: "Profit %"
                            input_filter: "float"
                            multiline: False
                    Button:
                        text: "Save Stock Item"
                        size_hint_y: None
                        height: dp(40)
                        bold: True
                        background_normal: ""
                        background_color: 0.02, 0.59, 0.41, 1
                        on_release: app.save_stock_item()

                ScrollView:
                    GridLayout:
                        id: stk_list_grid
                        cols: 1
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(4)

        TabbedPanelItem:
            text: "Sales/Credit"
            BoxLayout:
                orientation: "vertical"
                padding: dp(8)
                spacing: dp(6)
                Label:
                    text: app.report_summary
                    size_hint_y: None
                    height: dp(34)
                    bold: True
                    font_size: "13sp"
                    color: 0.06, 0.09, 0.16, 1
                ScrollView:
                    GridLayout:
                        id: sales_grid
                        cols: 1
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(5)

        TabbedPanelItem:
            text: "Cloud/Settings"
            ScrollView:
                BoxLayout:
                    orientation: "vertical"
                    padding: dp(10)
                    spacing: dp(8)
                    size_hint_y: None
                    height: self.minimum_height

                    CardBox:
                        size_hint_y: None
                        height: dp(210)
                        Label:
                            text: "Shop Profile"
                            bold: True
                            color: 0.01, 0.41, 0.63, 1
                            size_hint_y: None
                            height: dp(24)
                        TextInput:
                            id: set_shop
                            text: app.shop_name
                            hint_text: "Shop Name"
                            multiline: False
                            size_hint_y: None
                            height: dp(38)
                        TextInput:
                            id: set_phone
                            text: app.shop_phone
                            hint_text: "Shop Phone"
                            multiline: False
                            size_hint_y: None
                            height: dp(38)
                        TextInput:
                            id: set_addr
                            text: app.shop_addr
                            hint_text: "Shop Address"
                            multiline: False
                            size_hint_y: None
                            height: dp(38)
                        Button:
                            text: "Save Shop Info"
                            size_hint_y: None
                            height: dp(40)
                            background_normal: ""
                            background_color: 0.02, 0.59, 0.41, 1
                            on_release: app.save_shop_settings()

                    CardBox:
                        size_hint_y: None
                        height: dp(270)
                        Label:
                            text: "Online Cloud Database (Firebase Realtime DB)"
                            bold: True
                            color: 0.01, 0.41, 0.63, 1
                            size_hint_y: None
                            height: dp(24)
                        TextInput:
                            id: set_cloud_url
                            text: app.cloud_url
                            hint_text: "https://your-project-default-rtdb.firebaseio.com"
                            multiline: False
                            size_hint_y: None
                            height: dp(38)
                        TextInput:
                            id: set_branch
                            text: app.cloud_branch
                            hint_text: "Shop/Branch ID (e.g. thargyi_main)"
                            multiline: False
                            size_hint_y: None
                            height: dp(38)
                        TextInput:
                            id: set_secret
                            text: app.cloud_secret
                            hint_text: "Database Secret (Optional)"
                            password: True
                            multiline: False
                            size_hint_y: None
                            height: dp(38)
                        BoxLayout:
                            size_hint_y: None
                            height: dp(42)
                            spacing: dp(6)
                            Button:
                                text: "Save & Push Cloud"
                                bold: True
                                background_normal: ""
                                background_color: 0.01, 0.52, 0.78, 1
                                on_release: app.save_and_push_cloud()
                            Button:
                                text: "Pull from Cloud"
                                bold: True
                                background_normal: ""
                                background_color: 0.05, 0.58, 0.53, 1
                                on_release: app.pull_cloud()
                        Label:
                            text: app.cloud_status
                            size_hint_y: None
                            height: dp(26)
                            font_size: "12sp"
                            color: 0.02, 0.45, 0.25, 1
"""


class PosRoot(BoxLayout):
    pass


class TharGyiPosApkApp(App):
    shop_name = StringProperty(DEFAULT_SHOP_NAME)
    shop_phone = StringProperty(DEFAULT_SHOP_PHONE)
    shop_addr = StringProperty(DEFAULT_SHOP_ADDR)
    cloud_url = StringProperty("")
    cloud_branch = StringProperty("thargyi_main")
    cloud_secret = StringProperty("")
    cloud_status = StringProperty("Local Mode")
    net_total_label = StringProperty("Net: 0 Ks")
    balance_label = StringProperty("Change: 0 Ks")
    report_summary = StringProperty("Sales: 0 Ks | Credit Due: 0 Ks")

    def build(self):
        self.title = "TharGyi POS & Stock"
        Builder.load_string(KV)
        self.root_widget = PosRoot()
        self.pay_modes = ["Cash", "Credit (အကြွေး)", "KBZPay", "WavePay"]
        self.pay_idx = 0
        self.cart = []
        self.items = []
        self.sales_history = []
        self._load_local_data()
        Clock.schedule_once(lambda dt: self.refresh_all(), 0.1)
        if self.cloud_url:
            Clock.schedule_once(lambda dt: self.pull_cloud(silent=True), 0.5)
        return self.root_widget

    @property
    def data_file(self):
        return os.path.join(self.user_data_dir, "thargyi_pos_mobile.json")

    def _load_local_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    d = json.load(f)
                self.shop_name = d.get("shop_name", DEFAULT_SHOP_NAME)
                self.shop_phone = d.get("shop_phone", DEFAULT_SHOP_PHONE)
                self.shop_addr = d.get("shop_addr", DEFAULT_SHOP_ADDR)
                self.cloud_url = d.get("cloud_url", "")
                self.cloud_branch = d.get("cloud_branch", "thargyi_main")
                self.cloud_secret = d.get("cloud_secret", "")
                self.items = d.get("items", [])
                self.sales_history = d.get("sales_history", [])
                return
            except Exception:
                pass
        self.items = [
            {"code": "TG-1001", "item": "IMOU 4G Solar Camera", "qty": 10, "buy_price": 185000, "profit_pct": 25},
            {"code": "TG-1002", "item": "IMOU Cruiser 2C 3MP Camera", "qty": 15, "buy_price": 95000, "profit_pct": 30},
            {"code": "TG-1003", "item": "SanDisk 64GB MicroSD", "qty": 30, "buy_price": 18500, "profit_pct": 35},
            {"code": "TG-1004", "item": "UPS Mini DC 12V Backup", "qty": 12, "buy_price": 45000, "profit_pct": 35},
        ]
        self._save_local_data(sync_cloud=False)

    def _save_local_data(self, sync_cloud=True):
        payload = {
            "shop_name": self.shop_name,
            "shop_phone": self.shop_phone,
            "shop_addr": self.shop_addr,
            "cloud_url": self.cloud_url,
            "cloud_branch": self.cloud_branch,
            "cloud_secret": self.cloud_secret,
            "items": self.items,
            "sales_history": self.sales_history,
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
        if sync_cloud and self.cloud_url.strip():
            self.push_cloud(silent=True)

    def sale_price(self, rec):
        return round(float(rec.get("buy_price", 0)) * (1.0 + float(rec.get("profit_pct", 35)) / 100.0))

    def show_msg(self, title, msg):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        box.add_widget(Label(text=msg, halign="center", valign="middle"))
        btn = Button(text="OK", size_hint_y=None, height=dp(40))
        pop = Popup(title=title, content=box, size_hint=(0.85, 0.35))
        btn.bind(on_release=pop.dismiss)
        box.add_widget(btn)
        pop.open()

    def refresh_all(self):
        self.filter_products(self.root_widget.ids.pos_search.text)
        self.refresh_cart_ui()
        self.refresh_stock_ui()
        self.refresh_report_ui()

    def filter_products(self, query):
        q = (query or "").strip().lower()
        grid = self.root_widget.ids.prod_grid
        grid.clear_widgets()
        for rec in self.items:
            if q and q not in rec["code"].lower() and q not in rec["item"].lower():
                continue
            sp = self.sale_price(rec)
            btn = Button(
                text=f"[{rec['code']}] {rec['item']}  |  Stock: {rec['qty']}  |  {sp:,.0f} Ks",
                size_hint_y=None,
                height=dp(40),
                font_size="12sp",
                background_normal="",
                background_color=(0.98, 0.99, 1, 1) if rec["qty"] > 0 else (0.9, 0.9, 0.9, 1),
                color=(0.06, 0.09, 0.16, 1),
            )
            btn.bind(on_release=lambda inst, r=rec: self.add_to_cart(r))
            grid.add_widget(btn)

    def quick_scan_add(self, code_txt):
        q = (code_txt or "").strip().lower()
        if not q:
            return
        for rec in self.items:
            if rec["code"].lower() == q:
                self.add_to_cart(rec)
                self.root_widget.ids.pos_search.text = ""
                return

    def add_to_cart(self, rec):
        if int(rec["qty"]) <= 0:
            self.show_msg("Out of Stock", f"{rec['item']} လက်ကျန်မရှိပါ။")
            return
        sp = self.sale_price(rec)
        for c in self.cart:
            if c["code"] == rec["code"]:
                if c["qty"] + 1 > int(rec["qty"]):
                    self.show_msg("Stock Limit", f"လက်ကျန် {rec['qty']} ခုသာ ရှိပါသည်။")
                    return
                c["qty"] += 1
                self.refresh_cart_ui()
                return
        self.cart.append({
            "code": rec["code"],
            "item": rec["item"],
            "qty": 1,
            "buy_price": float(rec["buy_price"]),
            "unit_price": float(sp),
        })
        self.refresh_cart_ui()

    def refresh_cart_ui(self):
        grid = self.root_widget.ids.cart_grid
        grid.clear_widgets()
        for idx, c in enumerate(self.cart):
            row = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(4))
            sub = c["qty"] * c["unit_price"]
            row.add_widget(Label(
                text=f"{c['item'][:22]} x{c['qty']} = {sub:,.0f}",
                font_size="12sp",
                color=(0.06, 0.09, 0.16, 1),
                halign="left",
                text_size=(dp(210), dp(34)),
            ))
            b_plus = Button(text="+", size_hint_x=None, width=dp(34), on_release=lambda i, x=idx: self.change_cart_qty(x, 1))
            b_minus = Button(text="-", size_hint_x=None, width=dp(34), on_release=lambda i, x=idx: self.change_cart_qty(x, -1))
            row.add_widget(b_plus)
            row.add_widget(b_minus)
            grid.add_widget(row)

        sub_tot = sum(x["qty"] * x["unit_price"] for x in self.cart)
        try:
            disc = float(self.root_widget.ids.disc_input.text or 0)
        except ValueError:
            disc = 0.0
        net = max(0.0, sub_tot - disc)
        if "Credit" not in self.pay_modes[self.pay_idx]:
            self.root_widget.ids.paid_input.text = str(int(round(net)))
        self.recalc_cart()

    def change_cart_qty(self, idx, delta):
        c = self.cart[idx]
        rec = next((x for x in self.items if x["code"] == c["code"]), None)
        avail = int(rec["qty"]) if rec else c["qty"]
        nq = c["qty"] + delta
        if nq <= 0:
            self.cart.pop(idx)
        elif nq <= avail:
            c["qty"] = nq
        self.refresh_cart_ui()

    def clear_cart(self):
        self.cart = []
        self.root_widget.ids.disc_input.text = "0"
        self.root_widget.ids.paid_input.text = "0"
        self.refresh_cart_ui()

    def toggle_pay_mode(self):
        self.pay_idx = (self.pay_idx + 1) % len(self.pay_modes)
        mode = self.pay_modes[self.pay_idx]
        self.root_widget.ids.pay_mode_btn.text = mode
        if "Credit" in mode:
            self.root_widget.ids.paid_input.text = "0"
        self.recalc_cart()

    def recalc_cart(self):
        sub_tot = sum(x["qty"] * x["unit_price"] for x in self.cart)
        try:
            disc = max(0.0, float(self.root_widget.ids.disc_input.text or 0))
        except ValueError:
            disc = 0.0
        net = max(0.0, sub_tot - disc)
        try:
            paid = max(0.0, float(self.root_widget.ids.paid_input.text or 0))
        except ValueError:
            paid = 0.0
        self.net_total_label = f"Net: {net:,.0f} Ks"
        if "Credit" in self.pay_modes[self.pay_idx] and paid < net:
            self.balance_label = f"Credit Due: {net - paid:,.0f} Ks"
        else:
            self.balance_label = f"Change: {max(0.0, paid - net):,.0f} Ks"

    def complete_sale(self):
        if not self.cart:
            self.show_msg("Empty Cart", "ပစ္စည်းအရင်ရွေးချယ်ပါ။")
            return
        sub_tot = sum(x["qty"] * x["unit_price"] for x in self.cart)
        try:
            disc = max(0.0, float(self.root_widget.ids.disc_input.text or 0))
        except ValueError:
            disc = 0.0
        net = max(0.0, sub_tot - disc)
        try:
            paid = max(0.0, float(self.root_widget.ids.paid_input.text or 0))
        except ValueError:
            paid = 0.0
        mode = self.pay_modes[self.pay_idx]
        is_credit = "Credit" in mode
        if not is_credit and paid < net:
            self.show_msg("Insufficient Paid", "ငွေပေးချေမှု မလုံလောက်ပါ။ အကြွေးဖြစ်ပါက Credit ရွေးပါ။")
            return

        profit = -disc
        for c in self.cart:
            profit += (c["unit_price"] - c["buy_price"]) * c["qty"]
            for s in self.items:
                if s["code"] == c["code"]:
                    s["qty"] = max(0, int(s["qty"]) - int(c["qty"]))
                    break

        inv = f"TG-{datetime.datetime.now().strftime('%y%m%d-%H%M%S')}"
        applied_paid = min(net, paid) if is_credit else net
        credit_due = max(0.0, net - applied_paid) if is_credit else 0.0

        self.sales_history.append({
            "invoice": inv,
            "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "customer": self.root_widget.ids.cust_input.text.strip() or "Walk-in Customer",
            "cashier": "mobile",
            "payment": mode,
            "subtotal": sub_tot,
            "discount": disc,
            "net_total": net,
            "paid": applied_paid,
            "credit_due": credit_due,
            "profit": profit,
            "returned": False,
            "items": [dict(x) for x in self.cart],
        })
        self._save_local_data(sync_cloud=True)
        self.clear_cart()
        self.refresh_all()
        self.show_msg("Sale Completed", f"Invoice #{inv}\nNet: {net:,.0f} Ks\nCredit Due: {credit_due:,.0f} Ks")

    def gen_stock_code(self):
        codes = {x["code"].upper() for x in self.items}
        n = 1001
        while f"TG-{n}" in codes:
            n += 1
        self.root_widget.ids.stk_code.text = f"TG-{n}"

    def save_stock_item(self):
        code = self.root_widget.ids.stk_code.text.strip()
        if not code:
            self.gen_stock_code()
            code = self.root_widget.ids.stk_code.text.strip()
        name = self.root_widget.ids.stk_name.text.strip()
        if not name:
            self.show_msg("Missing Name", "ပစ္စည်းအမည် ထည့်ပါ။")
            return
        try:
            qty = int(self.root_widget.ids.stk_qty.text or 0)
            buy = float(self.root_widget.ids.stk_buy.text or 0)
            prof = float(self.root_widget.ids.stk_profit.text or 35)
        except ValueError:
            self.show_msg("Invalid Number", "Qty, Buy Price, Profit % မှန်ကန်စွာ ထည့်ပါ။")
            return

        for rec in self.items:
            if rec["code"].lower() == code.lower():
                rec.update({"item": name, "qty": qty, "buy_price": buy, "profit_pct": prof})
                break
        else:
            self.items.append({"code": code, "item": name, "qty": qty, "buy_price": buy, "profit_pct": prof})

        self.root_widget.ids.stk_code.text = ""
        self.root_widget.ids.stk_name.text = ""
        self.root_widget.ids.stk_qty.text = ""
        self.root_widget.ids.stk_buy.text = ""
        self._save_local_data(sync_cloud=True)
        self.refresh_all()
        self.show_msg("Saved", f"[{code}] {name} သိမ်းဆည်းပြီးပါပြီ။")

    def refresh_stock_ui(self):
        grid = self.root_widget.ids.stk_list_grid
        grid.clear_widgets()
        for rec in self.items:
            sp = self.sale_price(rec)
            lbl = Button(
                text=f"[{rec['code']}] {rec['item']} | Qty:{rec['qty']} | Buy:{rec['buy_price']:,.0f} | Sale:{sp:,.0f}",
                size_hint_y=None,
                height=dp(38),
                font_size="11sp",
                background_normal="",
                background_color=(1, 1, 1, 1),
                color=(0.06, 0.09, 0.16, 1),
            )
            lbl.bind(on_release=lambda inst, r=rec: self._fill_stock_form(r))
            grid.add_widget(lbl)

    def _fill_stock_form(self, rec):
        self.root_widget.ids.stk_code.text = rec["code"]
        self.root_widget.ids.stk_name.text = rec["item"]
        self.root_widget.ids.stk_qty.text = str(rec["qty"])
        self.root_widget.ids.stk_buy.text = str(int(rec["buy_price"]))
        self.root_widget.ids.stk_profit.text = str(rec.get("profit_pct", 35))

    def refresh_report_ui(self):
        grid = self.root_widget.ids.sales_grid
        grid.clear_widgets()
        tot_sales = 0.0
        tot_credit = 0.0
        for s in reversed(self.sales_history):
            if s.get("returned"):
                continue
            net = float(s.get("net_total", 0))
            due = float(s.get("credit_due", 0))
            tot_sales += net
            tot_credit += due
            row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(4))
            row.add_widget(Label(
                text=f"#{s['invoice']} | {s['customer']}\nNet: {net:,.0f} Ks | Due: {due:,.0f} Ks",
                font_size="11sp",
                color=(0.6, 0.07, 0.22, 1) if due > 0 else (0.06, 0.09, 0.16, 1),
                halign="left",
                text_size=(dp(230), dp(44)),
            ))
            if due > 0:
                b_pay = Button(
                    text="Settle Credit",
                    size_hint_x=None,
                    width=dp(96),
                    font_size="11sp",
                    background_normal="",
                    background_color=(0.01, 0.52, 0.78, 1),
                    on_release=lambda i, rec=s: self.settle_credit(rec),
                )
                row.add_widget(b_pay)
            grid.add_widget(row)
        self.report_summary = f"Total Sales: {tot_sales:,.0f} Ks  |  Credit Due: {tot_credit:,.0f} Ks"

    def settle_credit(self, rec):
        due = float(rec.get("credit_due", 0))
        if due <= 0:
            return
        rec["paid"] = float(rec.get("paid", 0)) + due
        rec["credit_due"] = 0.0
        rec["payment"] = "Credit Paid (Mobile)"
        self._save_local_data(sync_cloud=True)
        self.refresh_all()
        self.show_msg("Credit Settled", f"Invoice #{rec['invoice']} အကြွေး {due:,.0f} Ks ရှင်းလင်းပြီးပါပြီ။")

    def save_shop_settings(self):
        self.shop_name = self.root_widget.ids.set_shop.text.strip() or DEFAULT_SHOP_NAME
        self.shop_phone = self.root_widget.ids.set_phone.text.strip()
        self.shop_addr = self.root_widget.ids.set_addr.text.strip()
        self._save_local_data(sync_cloud=True)
        self.show_msg("Saved", "ဆိုင်အချက်အလက်များ သိမ်းဆည်းပြီးပါပြီ။")

    def _endpoint(self):
        base = self.cloud_url.strip().rstrip("/")
        if not base:
            return ""
        if not base.startswith(("http://", "https://")):
            base = "https://" + base
        br = urllib.parse.quote(self.cloud_branch.strip() or "thargyi_main", safe="")
        url = f"{base}/{br}/pos_state.json"
        if self.cloud_secret.strip():
            url += f"?auth={urllib.parse.quote(self.cloud_secret.strip(), safe='')}"
        return url

    def save_and_push_cloud(self):
        self.cloud_url = self.root_widget.ids.set_cloud_url.text.strip()
        self.cloud_branch = self.root_widget.ids.set_branch.text.strip() or "thargyi_main"
        self.cloud_secret = self.root_widget.ids.set_secret.text.strip()
        self._save_local_data(sync_cloud=False)
        self.push_cloud(silent=False)

    def push_cloud(self, silent=True):
        url = self._endpoint()
        if not url:
            if not silent:
                self.show_msg("Missing URL", "Firebase Realtime Database URL ထည့်သွင်းပါ။")
            return
        snap = {
            "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_by": "android_apk",
            "items": list(self.items),
            "sales_history": list(self.sales_history),
        }

        def _work():
            Clock.schedule_once(lambda dt: setattr(self, "cloud_status", "Syncing..."), 0)
            try:
                data = json.dumps(snap, ensure_ascii=False).encode("utf-8")
                req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="PUT")
                with urllib.request.urlopen(req, timeout=12) as resp:
                    resp.read()
                ts = datetime.datetime.now().strftime("%H:%M:%S")
                Clock.schedule_once(lambda dt: setattr(self, "cloud_status", f"Synced {ts}"), 0)
                if not silent:
                    Clock.schedule_once(lambda dt: self.show_msg("Cloud Synced", "Online Cloud သို့ Data တင်ပြီးပါပြီ။"), 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: setattr(self, "cloud_status", "Cloud Error"), 0)
                if not silent:
                    Clock.schedule_once(lambda dt, err=str(e): self.show_msg("Sync Failed", err), 0)

        threading.Thread(target=_work, daemon=True).start()

    def pull_cloud(self, silent=False):
        url = self._endpoint()
        if not url:
            if not silent:
                self.show_msg("Missing URL", "Firebase Realtime Database URL ထည့်သွင်းပါ။")
            return

        def _work():
            Clock.schedule_once(lambda dt: setattr(self, "cloud_status", "Pulling..."), 0)
            try:
                req = urllib.request.Request(url, method="GET")
                with urllib.request.urlopen(req, timeout=12) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                remote = json.loads(raw) if raw.strip() else None
                if isinstance(remote, dict):
                    def _apply(dt):
                        if isinstance(remote.get("items"), list):
                            self.items = remote["items"]
                        if isinstance(remote.get("sales_history"), list):
                            self.sales_history = remote["sales_history"]
                        self._save_local_data(sync_cloud=False)
                        self.refresh_all()
                        self.cloud_status = "Cloud Pulled"
                        if not silent:
                            self.show_msg("Pulled", "Cloud မှ နောက်ဆုံး Data များကို ရယူပြီးပါပြီ။")
                    Clock.schedule_once(_apply, 0)
            except Exception as e:
                Clock.schedule_once(lambda dt: setattr(self, "cloud_status", "Pull Error"), 0)
                if not silent:
                    Clock.schedule_once(lambda dt, err=str(e): self.show_msg("Pull Failed", err), 0)

        threading.Thread(target=_work, daemon=True).start()


if __name__ == "__main__":
    TharGyiPosApkApp().run()
