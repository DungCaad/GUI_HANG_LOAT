import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
import os
from datetime import datetime
import subprocess
import unicodedata

from ui import theme
from core.map_data import GRAPH_DATA, POSITIONS, REGIONS
from config.paths import MAIN_PATH,DATA_DIR,ICON_PATH,TOOLTIP_ICON,FILTER_CHECK_DIR
from core.check_dup import check_double_app_ui

DEFAULT_CSV_LINK = "FU_final.csv"
RESULT_DIR = DATA_DIR
from pathlib import Path
import os

def find_modern_csv():
    candidates = [
        Path(os.environ.get("ProgramFiles", "")) / "Modern CSV" / "Modern CSV.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Modern CSV" / "Modern CSV.exe",
    ]

    for path in candidates:
        if path.exists():
            return path

    return None
def normalize_text(s):
        if pd.isna(s):
            return ""
        s = s.lower()
        s = unicodedata.normalize("NFD", s)
        s = "".join(c for c in s if unicodedata.category(c) != "Mn")
        return s

MODERN_CSV_PATH = find_modern_csv()



class CustomerFilterApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Customer Filter Tool")
        self.root.state("zoomed")
        self.root.configure(bg=theme.PRIMARY)

        self.df = None
        self.filtered_df = None
        self.file_saved = None
        self.current_source = DEFAULT_CSV_LINK
        self.age_df = None
        self.load_age_data()

        self.load_csv(self.current_source)
        self.build_ui()
        self.render_table(self.df)

    # ======================
    # CUSTOMERS DATA
    # ======================

    
    def load_csv(self, file_name):
        try:
            # file_name = source
            source = f"https://raw.githubusercontent.com/DungCaad/hope-tool-data/main/{file_name}"
            print(source)
            df = pd.read_csv(source, dtype=str).fillna("")
            df = df.drop_duplicates()
            if "name" in df.columns:
                df["name_norm"] = df["name"].apply(normalize_text)
            else:
                df["name_norm"] = ""
            bad_words = ["lien he sau", "xau","đa ket hon","da cuoi","khong lien he"]

            pattern = "|".join(bad_words)

            df = df[~df["name_norm"].str.contains(pattern, na=False)]
            if "marry" in df.columns:
                df = df[~df["marry"].isin(["Đã kết hôn", "Ly thân"])]
            if "short_name" not in df.columns:
                df["short_name"] = ""

            for c in ["image", "record", "file"]:
                if c in df.columns:
                    df[c] = df[c].astype(bool)
            if "birth" in df.columns:
                df["birth"] = pd.to_numeric(df["birth"], errors="coerce").round(0).astype("Int64")

            self.df = df
            self.filtered_df = df.copy()
            self.current_source = file_name

        except Exception as e:
            messagebox.showerror("Load CSV failed", str(e))
    
    # ======================
    # AGE DATA
    # ======================
    def load_age_data(self):
        try:
            url = "https://raw.githubusercontent.com/DungCaad/hope-tool-data/main/Age_final.csv"
            df = pd.read_csv(url)
            df["score"] = pd.to_numeric(df["score"], errors="coerce")
            df = df[df["score"] > 6]
            self.age_df = df
        except Exception as e:
            messagebox.showerror("Load Age Data Failed", str(e))

    # ======================
    # UI
    # ======================
    def build_ui(self):
        self.root.grid_rowconfigure(2, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.configure(bg=theme.BACKGROUND)
        self.build_top_buttons()
        self.build_filter_holder()
        self.build_table()
        self.build_footer()

    # ======================
    # TOP BUTTONS
    # ======================
    def build_top_buttons(self):
        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.configure(bg=theme.BACKGROUND)
        self.btn_frame.grid(row=0, column=0, sticky="w", padx=10, pady=10)

        self.panels = {}
        self.current_panel = None

        for txt, key in [
            ("Tỉnh/TP", "city"),
            ("Hôn nhân", "marry"),
            ("Giới tính", "gender"),
            ("Năm sinh", "birth"),
            ("Email / Phone", "contact"),
            ("Ảnh / File ghi âm / PTT", "bool"),
        ]:
            tk.Button(
                self.btn_frame,
                text=txt,
                command=lambda k=key: self.toggle_panel(k),
                bg= theme.PRIMARY,
                fg= theme.TEXT_LIGHT,
                activebackground=theme.PRIMARY_HOVER,
                font= theme.FONT_SMALL,
                width=18
            ).pack(side=tk.LEFT, padx=4)

        tk.Button(
            self.btn_frame,
            text="Tải dữ liệu",
            fg= theme.TEXT_LIGHT,
            bg= theme.PRIMARY,
            width=18,
            command=self.open_load_dialog
        ).pack(side=tk.LEFT, padx=8)

    # ======================
    # FILTER HOLDER
    # ======================
    def build_filter_holder(self):
        self.holder = tk.Frame(self.root, height=0)
        self.holder.grid(row=1, column=0, sticky="ew")
        # self.holder.grid_propagate(False)

        self.container = tk.Frame(self.holder, bd=1, relief="solid")
        self.container.configure(bg=theme.BACKGROUND)
        self.container.pack(fill=tk.X, padx=20, pady=5)

        self.build_panels()

    def toggle_panel(self, key):
        for p in self.panels.values():
            p.pack_forget()

        if self.current_panel == key:
            self.holder.grid_remove()
            self.current_panel = None
            return

        self.holder.grid()
        self.panels[key].pack(anchor="w", padx=10, pady=8)

        # set height nhưng không vượt quá max
        self.holder.update_idletasks()
        content_height = self.container.winfo_reqheight()
        self.holder.config(height=min(content_height, 120))

        self.current_panel = key


    # ======================
    # PANELS
    # ======================
    def build_panels(self):
        self.build_city_panel()
        self.build_marry_panel()
        self.build_gender_panel()
        self.build_birth_panel()
        self.build_contact_panel()
        self.build_bool_panel()

    # ---------- CITY ----------
    def build_city_panel(self):
        panel = tk.Frame(self.container)
        panel.configure(bg=theme.BACKGROUND)
        self.panels["city"] = panel
        self.selected_city = self.create_city_filter(
            panel, self.df, "city", GRAPH_DATA, POSITIONS
        )


    def create_city_filter(self, parent, df, column_name, graph_data, positions):

        wrapper = tk.Frame(parent,height=500,width=500)
        wrapper.pack(fill="both", expand=True)

        selected = set()

        # ===== STATE =====
        scale = 1.0
        offset_x = 0
        offset_y = 0
        drag_start = {"x": 0, "y": 0}

        CANVAS_W = 550
        CANVAS_H = 400
        NODE_R = 6

        canvas = tk.Canvas(wrapper, width=CANVAS_W, height=CANVAS_H, bg=theme.BACKGROUND)
        canvas.pack(side=tk.LEFT, fill="both", expand=True)

        right = tk.Frame(wrapper)
        right.pack(side=tk.RIGHT, fill="y", padx=8)

        region_frame = tk.LabelFrame(right, text="Chọn nhanh")
        region_frame.pack(fill="x", pady=5)

        tk.Label(right, text="Danh sách tỉnh").pack(anchor="w")
        lb = tk.Listbox(right, selectmode=tk.MULTIPLE, height=22, width=25,bg=theme.BACKGROUND)
        lb.pack(fill="y")

        city_list = sorted(df[column_name].dropna().unique())
        for c in city_list:
            lb.insert(tk.END, c)

        node_items = {}

        # ======================
        # COORD TRANSFORM
        # ======================
        def to_canvas(x, y):
            return (
                x * scale + offset_x,
                y * scale + offset_y
            )

        # ======================
        # DRAW
        # ======================
        def redraw():
            canvas.delete("all")
            node_items.clear()

            drawn = set()

            # ======================
            # DRAW EDGES
            # ======================
            for p, neighbors in graph_data.items():
                if p not in positions:
                    continue

                x1, y1 = to_canvas(*positions[p])

                for n in neighbors:
                    if n not in positions:
                        continue

                    key = tuple(sorted((p, n)))
                    if key in drawn:
                        continue

                    x2, y2 = to_canvas(*positions[n])

                    # highlight nếu 1 trong 2 node được chọn
                    if p in selected or n in selected:
                        line_color = theme.PRIMARY
                        line_width = 2
                    else:
                        line_color = "#ddd"
                        line_width = 1

                    canvas.create_line(
                        x1, y1, x2, y2,
                        fill=line_color,
                        width=line_width
                    )

                    drawn.add(key)

            # ======================
            # DRAW NODES
            # ======================
            for city, (x, y) in positions.items():
                if city not in city_list:
                    continue

                cx, cy = to_canvas(x, y)

                # Nếu chính nó được chọn
                if city in selected:
                    fill_color = theme.PRIMARY
                    outline_color = theme.PRIMARY
                    width = 2

                # Nếu là tỉnh kề với tỉnh được chọn
                elif any(nei in selected for nei in graph_data.get(city, [])):
                    fill_color = theme.BACKGROUND
                    outline_color = theme.PRIMARY
                    width = 2

                else:
                    fill_color = theme.BACKGROUND
                    outline_color = "black"
                    width = 1

                circle = canvas.create_oval(
                    cx - NODE_R, cy - NODE_R,
                    cx + NODE_R, cy + NODE_R,
                    fill=fill_color,
                    outline=outline_color,
                    width=width
                )

                canvas.tag_bind(circle, "<Button-1>",
                                lambda e, c=city: toggle_city(c))

                node_items[city] = circle


        # ======================
        # SELECT
        # ======================
        def toggle_city(city):
            if city in selected:
                selected.remove(city)
            else:
                selected.add(city)

            # sync listbox đúng cách
            lb.selection_clear(0, tk.END)
            for c in selected:
                idx = city_list.index(c)
                lb.selection_set(idx)

            redraw()


        def select_listbox(city):
            idx = city_list.index(city)
            if idx not in lb.curselection():
                lb.selection_set(idx)

        def deselect_listbox(city):
            idx = city_list.index(city)
            if idx in lb.curselection():
                lb.selection_clear(idx)

        def on_listbox_select(e):
            for i in lb.curselection():
                selected.add(city_list[i])
            redraw()

        lb.bind("<<ListboxSelect>>", on_listbox_select)

        # ======================
        # DRAG MAP (GG MAP STYLE)
        # ======================
        def on_press(e):
            drag_start["x"] = e.x
            drag_start["y"] = e.y

        def on_drag(e):
            nonlocal offset_x, offset_y
            dx = e.x - drag_start["x"]
            dy = e.y - drag_start["y"]
            offset_x += dx
            offset_y += dy
            drag_start["x"] = e.x
            drag_start["y"] = e.y
            redraw()

        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)

        # ======================
        # ZOOM (CTRL + WHEEL)
        # ======================
        def on_zoom(e):
            nonlocal scale, offset_x, offset_y

            if not (e.state & 0x0004):  # Ctrl
                return

            factor = 1.1 if e.delta > 0 else 0.9
            new_scale = scale * factor
            if not (0.4 <= new_scale <= 3):
                return

            mx, my = e.x, e.y
            offset_x = mx - (mx - offset_x) * factor
            offset_y = my - (my - offset_y) * factor
            scale = new_scale
            redraw()

        canvas.bind("<MouseWheel>", on_zoom)

        # ======================
        # REGIONS
        # ======================
        def apply_region(name):
            lb.selection_clear(0, tk.END)
            selected.clear()
            for c in REGIONS[name]:
                if c in city_list:
                    idx = city_list.index(c)
                    lb.selection_set(idx)
                    selected.add(c)
            redraw()

        for r in REGIONS:
            tk.Button(region_frame, text=r,
                    command=lambda x=r: apply_region(x)
                    ).pack(fill="x", pady=1)

        # ======================
        # CENTER QUẢNG NAM
        # ======================
        if "Quảng Nam" in positions:
            qx, qy = positions["Quảng Nam"]
            cx, cy = to_canvas(qx, qy)
            offset_x += CANVAS_W / 2 - cx
            offset_y += CANVAS_H / 2 - cy

        redraw()
        return selected

    # ---------- MARRY ----------
    def build_marry_panel(self):
        panel = tk.Frame(self.container,height=500)
        panel.configure(bg=theme.BACKGROUND)
        self.panels["marry"] = panel

        self.marry_list = sorted(self.df["marry"].dropna().unique())
        self.marry_lb = tk.Listbox(panel, selectmode=tk.EXTENDED, height=5,bg= theme.BACKGROUND,exportselection=False)
        for m in self.marry_list:
            self.marry_lb.insert(tk.END, m)
        self.marry_lb.pack(anchor="w")

    # ---------- GENDER ----------
    def build_gender_panel(self):
        panel = tk.Frame(self.container)
        panel.configure(bg=theme.BACKGROUND)
        self.panels["gender"] = panel
        
        self.gender_cb = ttk.Combobox(
            panel,
            values=["", *sorted(self.df["gender"].dropna().unique())],
            state=theme.BACKGROUND,
            width=15
        )
        self.gender_cb.pack(anchor="w")

    # ---------- BIRTH ----------
    def clear_birth_selection(self):
        self.birth_lb.selection_clear(0, tk.END)
        self.birth_input.delete(0, tk.END)

    def highlight_compatible_ages(self):

        if self.age_df is None:
            return

        try:
            base_year = int(self.birth_input.get())
        except:
            messagebox.showwarning("Lỗi", "Nhập năm hợp lệ")
            return

        gender = self.gender_var.get()

        if gender == "Male":
            matches = self.age_df[self.age_df["Male"] == base_year]
            compatible = set(matches["Female"])
        else:
            matches = self.age_df[self.age_df["Female"] == base_year]
            compatible = set(matches["Male"])

        # clear selection
        self.birth_lb.selection_clear(0, tk.END)

        # chọn lại những năm hợp
        for i, y in enumerate(self.birth_years):
            if y in compatible:
                self.birth_lb.selection_set(i)

    def build_birth_panel(self):
        panel = tk.Frame(self.container)
        panel.configure(bg=theme.BACKGROUND)
        self.panels["birth"] = panel

        # ======================
        # INPUT + BUTTON ROW
        # ======================
        top = tk.Frame(panel, bg=theme.BACKGROUND)
        top.pack(anchor="w", pady=5)

        tk.Label(top, text="Nhập năm sinh DT:", bg=theme.BACKGROUND).pack(side=tk.LEFT, padx=5)

        self.birth_input = tk.Entry(top, width=8, bg=theme.BACKGROUND)
        self.birth_input.pack(side=tk.LEFT)

        self.gender_var = tk.StringVar(value="Male")

        tk.Radiobutton(
            top, text="Nam",
            variable=self.gender_var,
            value="Male",
            bg=theme.BACKGROUND
        ).pack(side=tk.LEFT, padx=5)

        tk.Radiobutton(
            top, text="Nữ",
            variable=self.gender_var,
            value="Female",
            bg=theme.BACKGROUND
        ).pack(side=tk.LEFT)

        tk.Button(
            top,
            text="Tuổi hợp",
            bg=theme.PRIMARY,
            command=self.highlight_compatible_ages
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            top,
            text="Xóa",
            bg=theme.PRIMARY,
            command=self.clear_birth_selection
        ).pack(side=tk.LEFT, padx=5)

        # ======================
        # LISTBOX YEAR
        # ======================
        self.birth_lb = tk.Listbox(
            panel,
            selectmode=tk.EXTENDED,
            height=8,
            width=40,
            exportselection=False,
            bg=theme.BACKGROUND
        )
        self.birth_lb.pack(fill="x", padx=10, pady=5)

        # ===== Populate year an toàn =====
        years = (
            self.df["birth"]
            .dropna()
            .astype(int)
            .unique()
        )

        self.birth_years = sorted(years)

        for y in self.birth_years:
            self.birth_lb.insert(tk.END, str(y))
    # ---------- CONTACT ----------
    def build_contact_panel(self):
        panel = tk.Frame(self.container)
        panel.configure(bg=theme.BACKGROUND)
        self.panels["contact"] = panel

        self.email_var = tk.BooleanVar()
        self.phone_var = tk.BooleanVar()

        tk.Checkbutton(panel, text="Có email", variable=self.email_var,bg=theme.BACKGROUND).pack(anchor="w")
        tk.Checkbutton(panel, text="Có SĐT", variable=self.phone_var,bg=theme.BACKGROUND).pack(anchor="w")

    # ---------- BOOL ----------
    # def build_bool_panel(self):
    #     panel = tk.Frame(self.container)
    #     panel.configure(bg=theme.BACKGROUND)
    #     self.panels["bool"] = panel

    #     def cb(label):
    #         display_values = ["", "Có", "Không"]

    #         value_map = {
    #             "": "",
    #             "Có": "True",
    #             "Không": "False"
    #         }
    #         tk.Label(panel, text=label,bg= theme.BACKGROUND).pack(side=tk.LEFT)
    #         # c = ttk.Combobox(panel, values=["", "True", "False"], width=7,background=theme.BACKGROUND)
    #         c = ttk.Combobox(panel, values=display_values, width=7, state="readonly")
    #         c.pack(side=tk.LEFT, padx=5)
    #         return c

    #     self.image_cb = cb("Ảnh")
    #     self.record_cb = cb("File ghi âm")
    #     self.file_cb = cb("Phiếu thông tin")
    def build_bool_panel(self):
        panel = tk.Frame(self.container)
        panel.configure(bg=theme.BACKGROUND)
        self.panels["bool"] = panel

        def cb(label):
            tk.Label(panel, text=label, bg=theme.BACKGROUND).pack(side=tk.LEFT)

            c = ttk.Combobox(
                panel,
                values=["", "Có", "Không"],
                width=7,
                state="readonly"
            )
            c.pack(side=tk.LEFT, padx=5)

            return c

        self.image_cb = cb("Ảnh")
        self.record_cb = cb("File ghi âm")
        self.file_cb = cb("Phiếu thông tin")
    # ======================
    # TABLE
    # ======================
    def build_table(self):
        frame = tk.Frame(self.root)
        frame.configure(bg=theme.BACKGROUND)
        frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)

        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # ======================
        # STYLE ĐƠN SẮC
        # ======================
        style = ttk.Style()
        style.theme_use("clam")  # bắt buộc

        style.configure(
            "Custom.Treeview",
            background=theme.BACKGROUND,
            foreground=theme.TEXT_DARK,
            fieldbackground=theme.BACKGROUND,
            borderwidth=0,
            rowheight=25
        )

        style.map(
            "Custom.Treeview",
            background=[("selected", theme.BACKGROUND)],
            foreground=[("selected", theme.TEXT_DARK)]
        )

        style.configure(
            "Custom.Treeview.Heading",
            background=theme.BACKGROUND,
            foreground=theme.TEXT_DARK,
            borderwidth=0
        )

        # ======================
        # TREEVIEW
        # ======================
        self.tree = ttk.Treeview(
            frame,
            columns=self.df.columns.tolist(),
            show="headings",
            style="Custom.Treeview"
        )

        for c in self.df.columns:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=120)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")


            
        
        

        # self.tree = ttk.Treeview(frame, columns=self.df.columns.tolist(), show="headings")
        # for c in self.df.columns:
        #     self.tree.heading(c, text=c)
        #     self.tree.column(c, width=120)

        # vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        # self.tree.configure(yscrollcommand=vsb.set)

        # self.tree.grid(row=0, column=0, sticky="nsew")
        # vsb.grid(row=0, column=1, sticky="ns")

    # ======================
    # FILTER LOGIC (GIỐNG 100%)
    # ======================
    def apply_filter(self):
        result = self.df.copy()

        if self.selected_city:
            result = result[result["city"].isin(self.selected_city)]

        marry_sel = [self.marry_list[i] for i in self.marry_lb.curselection()]
        if marry_sel:
            result = result[result["marry"].isin(marry_sel)]

        if self.gender_cb.get():
            result = result[result["gender"] == self.gender_cb.get()]

        if self.email_var.get():
            result = result[result["email"].notna() & (result["email"] != "")]
        if self.phone_var.get():
            result = result[result["phone"].notna() & (result["phone"] != "")]

        # if self.birth_list.get():
        #     try:
        #         lst = [int(x.strip()) for x in self.birth_list.get().split(",")]
        #         result = result[result["birth"].astype(int).isin(lst)]
        #     except:
        #         messagebox.showerror("Error", "Birth list sai định dạng")
        #         return
        # else:
        #     if self.birth_min.get():
        #         result = result[result["birth"].astype(int) >= int(self.birth_min.get())]
        #     if self.birth_max.get():
        #         result = result[result["birth"].astype(int) <= int(self.birth_max.get())]
        # selected_years = [
        #     int(self.birth_lb.get(i))
        #     for i in self.birth_lb.curselection()
        # ]

        # if selected_years:
        #     result = result[result["birth"].astype(int).isin(selected_years)]
        selected_years = [
            int(self.birth_lb.get(i))
            for i in self.birth_lb.curselection()
        ]

        if selected_years:
            result = result[result["birth"].isin(selected_years)]

        # for col, cb in {
        #     "image": self.image_cb,
        #     "record": self.record_cb,
        #     "file": self.file_cb
        # }.items():
        #     if cb.get():
        #         result = result[result[col] == (cb.get() == "True")]
        bool_map = {
            "Có": True,
            "Không": False
        }

        for col, cb in {
            "image": self.image_cb,
            "record": self.record_cb,
            "file": self.file_cb
        }.items():

            val = cb.get()

            if val in bool_map:
                result = result[result[col] == bool_map[val]]

        self.filtered_df = result
        self.render_table(result)

    # ======================
    # RENDER
    # ======================

    # def render_table(self, df):
    #     self.tree.delete(*self.tree.get_children())
    #     for _, r in df.iterrows():
    #         self.tree.insert("", tk.END, values=list(r))
    
    def render_table(self, df):
        self.tree.delete(*self.tree.get_children())

        for _, r in df.iterrows():
            self.tree.insert("", tk.END, values=list(r))



    # ======================
    # FOOTER
    # ======================
    def build_footer(self):
        footer = tk.Frame(self.root, bd=1, relief="ridge")
        footer.configure(bg=theme.BACKGROUND)
        footer.grid(row=3, column=0, sticky="ew", padx=10, pady=8)
        

        tk.Button(footer, text="Apply Filter", width=15,bg=theme.PRIMARY,
                  command=self.apply_filter).pack(side=tk.LEFT, padx=5)

        tk.Button(footer, text="Xuất file", width=15,bg=theme.PRIMARY,
                  command=self.export_csv).pack(side=tk.LEFT, padx=5)

        tk.Button(footer, text="Kiểm tra", width=15,bg=theme.PRIMARY,
                  command=lambda: check_double_app_ui(
                    profile_dir= FILTER_CHECK_DIR,
                    file_saved=self.file_saved)
                  ).pack(side=tk.LEFT, padx=5)

        tk.Button(footer, text="Tiếp tục >>", width=15,bg=theme.PRIMARY,
                  command=self.on_continue).pack(side=tk.RIGHT, padx=5)

    # ======================
    # ACTIONS
    # ======================
    def export_csv(self):
        if not os.path.exists(RESULT_DIR):
            os.makedirs(RESULT_DIR)

        name = datetime.now().strftime("ketqua%d%m%Y_%H%M%S.csv")
        path = os.path.join(RESULT_DIR, name)

        out = self.filtered_df[
            ["id", "name", "gender", "short_name", "email", "phone", "rank"]
        ].copy()

        out["link"] = out["id"].apply(
            lambda x: f"http://lac.lac.io.vn/index.php?r=customer/view&id={x}"
        )

        out = out.astype(str)
        out.to_csv(path, index=False, encoding="utf-8-sig")

        self.file_saved = path
        messagebox.showinfo("Xuất file", f"Đã lưu:\n{path}",parent=self.root)

    def open_saved_file(self):
        if not self.file_saved or not os.path.exists(self.file_saved):
            messagebox.showwarning("Mở file", "Chưa có file nào được xuất",parent=self.root)
            return

        subprocess.Popen([MODERN_CSV_PATH, self.file_saved])

    def open_load_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Tải dữ liệu")
        win.geometry("520x140")
        try:
            win.iconbitmap(TOOLTIP_ICON)
        except:
            pass
        var = tk.StringVar(value=self.current_source)
        ttk.Entry(win, textvariable=var).pack(fill="x", padx=10, pady=10)

        def confirm():
            self.load_csv(var.get())
            self.render_table(self.df)
            win.destroy()

        ttk.Button(win, text="Load", command=confirm).pack(pady=5)
    
    def on_continue(self):
        if not self.file_saved:
            messagebox.showwarning(
                "Chưa có file",
                "Bạn cần Xuất CSV trước khi tiếp tục"
                ,parent=self.root
            )
            return
        self.root.destroy()



# ======================
# RUN
# ======================
def run_filter():
    root = tk.Tk()
    root.iconbitmap(ICON_PATH)
    app = CustomerFilterApp(root)
    root.mainloop()
    return app.file_saved
