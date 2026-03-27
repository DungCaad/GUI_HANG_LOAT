# shape.py
import tkinter as tk
import ui.theme as theme
import time
import threading

# =========================
# Rounded Rectangle helper
# =========================
def _create_rounded_rect(canvas, x1, y1, x2, y2, radius=25, **kwargs):
    points = [
        x1 + radius, y1,
        x2 - radius, y1,
        x2, y1,
        x2, y1 + radius,
        x2, y2 - radius,
        x2, y2,
        x2 - radius, y2,
        x1 + radius, y2,
        x1, y2,
        x1, y2 - radius,
        x1, y1 + radius,
        x1, y1
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


# =========================
# Base Rounded Button
# =========================
class RoundedCard(tk.Canvas):
    def __init__(self, parent,
                 width=320,
                 height=60,
                 bg_color=None,
                 radius=theme.BUTTON_RADIUS):

        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=parent["bg"]
        )

        self.width = width
        self.height = height
        self.radius = radius
        self.bg_color = bg_color or theme.SECONDARY

        self.draw()

    def draw(self):
        r = self.radius
        w = self.width
        h = self.height
        c = self.bg_color

        # vẽ rounded rectangle bằng polygon smooth
        self.create_polygon(
            r, 0,
            w-r, 0,
            w, 0,
            w, r,
            w, h-r,
            w, h,
            w-r, h,
            r, h,
            0, h,
            0, h-r,
            0, r,
            0, 0,
            smooth=True,
            fill=c,
            outline=c
        )
class RoundedButton(tk.Canvas):

    def __init__(self,
                 parent,
                 text="Button",
                 bg=theme.PRIMARY,
                 hover_color=theme.PRIMARY_HOVER,
                 fg=theme.TEXT_LIGHT,
                 font=theme.FONT_NORMAL,
                 radius=theme.BUTTON_RADIUS,
                 command=None,
                 fixed_width=None,
                 fixed_height=None,
                 **kwargs):

        super().__init__(
            parent,
            highlightthickness=0,
            bg=parent.cget("bg"),
            bd=0
        )

        self.command = command
        self.bg_color = bg
        self.hover_color = hover_color
        self.fg_color = fg
        self.font = font
        self.radius = radius
        self.text = text

        self.fixed_width = fixed_width
        self.fixed_height = fixed_height

        self.padding_x = theme.BUTTON_PADDING_X
        self.padding_y = theme.BUTTON_PADDING_Y

        self._draw()

        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    # =========================
    # Draw Button
    # =========================
    def _draw(self):
        self.delete("all")

        # đo kích thước text
        text_id = self.create_text(
            0, 0,
            text=self.text,
            font=self.font,
            anchor="nw"
        )

        bbox = self.bbox(text_id)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        width = text_width + self.padding_x * 2
        height = text_height + self.padding_y * 2

        # ưu tiên fixed size nếu có
        if self.fixed_width:
            width = self.fixed_width
        if self.fixed_height:
            height = self.fixed_height

        self.config(width=width, height=height)
        self.delete(text_id)

        _create_rounded_rect(
            self,
            0, 0,
            width, height,
            radius=self.radius,
            fill=self.bg_color,
            outline=""
        )

        self.create_text(
            width / 2,
            height / 2,
            text=self.text,
            font=self.font,
            fill=self.fg_color
        )

    # =========================
    # Events
    # =========================
    def _on_click(self, event):
        if self.command:
            self.command()

    def _on_enter(self, event):
        self._original_color = self.bg_color
        self.bg_color = self.hover_color
        self._draw()

    def _on_leave(self, event):
        self.bg_color = self._original_color
        self._draw()

    # =========================
    # Public API
    # =========================
    def set_text(self, new_text):
        self.text = new_text
        self._draw()

    def get_width(self):
        return self.winfo_width()

    def get_height(self):
        return self.winfo_height()
        # =========================
    # Update API
    # =========================
    def set_colors(self, bg=None, hover=None, fg=None):
        if bg is not None:
            self.bg_color = bg
        if hover is not None:
            self.hover_color = hover
        if fg is not None:
            self.fg_color = fg
        self._draw()

    def set_command(self, command):
        self.command = command

    def update_button(self, text=None, bg=None, hover=None, fg=None, command=None):
        if text is not None:
            self.text = text
        if bg is not None:
            self.bg_color = bg
        if hover is not None:
            self.hover_color = hover
        if fg is not None:
            self.fg_color = fg
        if command is not None:
            self.command = command
        self._draw()
class RoundedButton(tk.Canvas):

    def __init__(self,
                 parent,
                 text="Button",
                 bg=theme.PRIMARY,
                 hover_color=theme.PRIMARY_HOVER,
                 fg=theme.TEXT_LIGHT,
                 font=theme.FONT_NORMAL,
                 radius=theme.BUTTON_RADIUS,
                 command=None,
                 fixed_width=None,
                 fixed_height=None,
                 **kwargs):

        super().__init__(
            parent,
            highlightthickness=0,
            bg=parent.cget("bg"),
            bd=0
        )

        self.command = command
        self.bg_color = bg
        self.default_bg = bg          # giữ màu gốc
        self.hover_color = hover_color
        self.fg_color = fg
        self.font = font
        self.radius = radius
        self.text = text

        self.fixed_width = fixed_width
        self.fixed_height = fixed_height

        self.padding_x = theme.BUTTON_PADDING_X
        self.padding_y = theme.BUTTON_PADDING_Y

        self._draw()

        # bind toàn bộ canvas
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    # =========================
    # Draw Button
    # =========================
    def _draw(self):
        self.delete("all")

        # Đo kích thước text tạm
        text_id = self.create_text(
            0, 0,
            text=self.text,
            font=self.font,
            anchor="nw"
        )

        bbox = self.bbox(text_id)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        width = text_width + self.padding_x * 2
        height = text_height + self.padding_y * 2

        # Ưu tiên fixed size
        if self.fixed_width:
            width = self.fixed_width
        if self.fixed_height:
            height = self.fixed_height

        self.config(width=width, height=height)
        self.delete(text_id)

        # Vẽ nền
        _create_rounded_rect(
            self,
            0, 0,
            width, height,
            radius=min(self.radius, height // 2),
            fill=self.bg_color,
            outline=""
        )

        # Vẽ text ở giữa
        self.create_text(
            width / 2,
            height / 2,
            text=self.text,
            font=self.font,
            fill=self.fg_color
        )

    # =========================
    # Events
    # =========================
    def _on_click(self, event):
        if self.command:
            self.command()

    def _on_enter(self, event):
        self.bg_color = self.hover_color
        self._draw()

    def _on_leave(self, event):
        self.bg_color = self.default_bg
        self._draw()

    # =========================
    # Public API
    # =========================
    def set_text(self, new_text):
        self.text = new_text
        self._draw()

    def set_colors(self, bg=None, hover=None, fg=None):
        if bg is not None:
            self.default_bg = bg
            self.bg_color = bg
        if hover is not None:
            self.hover_color = hover
        if fg is not None:
            self.fg_color = fg
        self._draw()

    def set_command(self, command):
        self.command = command

    def update_button(self, text=None, bg=None, hover=None, fg=None, command=None):
        if text is not None:
            self.text = text
        if bg is not None:
            self.default_bg = bg
            self.bg_color = bg
        if hover is not None:
            self.hover_color = hover
        if fg is not None:
            self.fg_color = fg
        if command is not None:
            self.command = command
        self._draw()
# =========================
# Circle Button
# =========================
class CircleButton(tk.Canvas):

    def __init__(self,
                 parent,
                 diameter=60,
                 text="",
                 bg=theme.SECONDARY,
                 hover_color=theme.SECONDARY_HOVER,
                 fg=theme.TEXT_LIGHT,
                 font=theme.FONT_MEDIUM,
                 command=None,
                 **kwargs):

        super().__init__(parent,
                         width=diameter,
                         height=diameter,
                         highlightthickness=0,
                         **kwargs)

        self.diameter = diameter
        self.bg_color = bg
        self.hover_color = hover_color
        self.fg_color = fg
        self.font = font
        self.command = command
        self.text = text

        self._draw()

        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _draw(self):
        self.delete("all")

        self.create_oval(
            0, 0,
            self.diameter,
            self.diameter,
            fill=self.bg_color,
            outline=""
        )

        self.create_text(
            self.diameter / 2,
            self.diameter / 2,
            text=self.text,
            font=self.font,
            fill=self.fg_color
        )

    def _on_click(self, event):
        if self.command:
            self.command()

    def _on_enter(self, event):
        self._original_color = self.bg_color
        self.bg_color = self.hover_color
        self._draw()

    def _on_leave(self, event):
        self.bg_color = self._original_color
        self._draw()
    def set_color(self, bg=None, hover=None):
        if bg:
            self.bg_color = bg
        if hover:
            self.hover_color = hover
        self._draw()

    def set_command(self, command):
        self.command = command


# =========================
# Pill Button
# =========================
class PillButton(RoundedButton):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, radius=100, **kwargs)

# =========================
# Toggle Switch
# =========================

class ToggleSwitch(tk.Canvas):
    def __init__(self, parent,
                 width=52,
                 height=28,
                 initial=True,
                 bg_on=None,
                 bg_off=None,
                 command=None):   # 👈 thêm command):

        super().__init__(
            parent,
            width=width,
            height=height,
            highlightthickness=0,
            bg=parent["bg"]
        )

        self.width = width
        self.height = height
        self.state = initial
        self.command = command  # 👈 lưu callback

        self.bg_on = bg_on or theme.PRIMARY
        self.bg_off = bg_off or "#dcdcdc"

        self.border_color = "#888888"
        self.border_width = 1

        self.bind("<Button-1>", self.toggle)
        self.draw()

    def draw(self):
        self.delete("all")

        r = self.height // 2
        fill = self.bg_on if self.state else self.bg_off
        bw = self.border_width

        # ===== FILL (3 shape, NO outline) =====
        self.create_oval(0, 0, r*2, self.height,
                         fill=fill, outline="")

        self.create_oval(self.width-r*2, 0,
                         self.width, self.height,
                         fill=fill, outline="")

        self.create_rectangle(r, 0,
                              self.width-r, self.height,
                              fill=fill, outline="")

        # ===== BORDER (arc thật, không ghép outline) =====
        self.create_arc(0, 0, r*2, self.height,
                        start=90, extent=180,
                        style="arc",
                        outline=self.border_color,
                        width=bw)

        self.create_arc(self.width-r*2, 0,
                        self.width, self.height,
                        start=-90, extent=180,
                        style="arc",
                        outline=self.border_color,
                        width=bw)

        self.create_line(r, 0,
                         self.width-r, 0,
                         fill=self.border_color,
                         width=bw)

        self.create_line(r, self.height,
                         self.width-r, self.height,
                         fill=self.border_color,
                         width=bw)

        # ===== NÚT =====
        padding = 3

        if self.state:
            x = self.width - self.height + padding
        else:
            x = padding

        self.create_oval(
            x,
            padding,
            x + self.height - padding*2,
            self.height - padding,
            fill="white",
            outline="#bbbbbb",
            width=1
        )

    # def toggle(self, event=None):
    #     self.state = not self.state
    #     self.draw()
    def toggle(self, event=None):
        # 1️⃣ cập nhật state trước
        self.state = not self.state
        self.draw()

        # 2️⃣ rồi mới gọi hàm
        if self.command:
            self.command(self.state)

    def get(self):
        return self.state


overlay_window = None

import tkinter as tk

class OverlayManager:
    def __init__(self, root, target_widget):
        self.root = root
        self.target = target_widget
        self.overlay = None
        self.label = None
        self.running = False
    def _restore_overlay(self):
        if self.overlay:
            self.overlay.attributes("-topmost", True)
            self.overlay.lift(self.root)
    # ===============================
    # TẠO OVERLAY
    # ===============================
    def _create_overlay(self):
        self.target.update_idletasks()
        self.root.bind("<FocusIn>", lambda e: self._restore_overlay())

        x = self.target.winfo_rootx()
        y = self.target.winfo_rooty()
        w = self.target.winfo_width()
        h = self.target.winfo_height()

        self.overlay = tk.Toplevel(self.root)
        self.overlay.overrideredirect(True)
        self.overlay.geometry(f"{w}x{h}+{x}+{y}")
        self.overlay.configure(bg="gray")
        self.overlay.attributes("-alpha", 0.9)

        # ⭐ QUAN TRỌNG
        self.overlay.transient(self.root)
        self.overlay.attributes("-topmost", True)
        self.overlay.lift(self.root)

        self.label = tk.Label(
            self.overlay,
            text="",
            font=("Arial", 18, "bold"),
            bg="gray",
            fg="white"
        )
        self.label.place(relx=0.5, rely=0.5, anchor="center")

    # ===============================
    # START OVERLAY
    # ===============================
    def start(self, text="🚀 Đang chạy..."):
        if self.overlay:
            return

        self._create_overlay()
        self.running = True
        self.update(text)

    # ===============================
    # UPDATE TEXT
    # ===============================
    def update(self, text):
        if self.label:
            self.label.config(text=text)

    # ===============================
    # COUNTDOWN KHÔNG BLOCK
    # ===============================

    def countdown(self, seconds, message="Đang chờ...", stop_event=None):
        if not self.running:
            return

        done_event = threading.Event()
        end_time = time.time() + seconds

        def _tick():
            if not self.running:
                done_event.set()
                return

            remaining = int(end_time - time.time())

            if remaining <= 0:
                self.update("🚀 Đang chạy...")
                done_event.set()
                return

            # Hiển thị mỗi giây
            self.update(f"⏳ {message}\n\nTiếp tục sau {remaining} giây...")

            # ⭐ Mỗi 10 giây mới check stop_event
            if stop_event and remaining % 10 == 0:
                if stop_event.is_set():
                    done_event.set()
                    return

            self.root.after(1000, _tick)

        self.root.after(0, _tick)

        # Thread phụ chờ nhưng check mỗi 10 giây
        while not done_event.is_set():
            done_event.wait(10)
            if stop_event and stop_event.is_set():
                break
    def countdown(self, seconds, message="Đang chờ...", stop_event=None):

        if not self.running:
            return

        end_time = time.time() + seconds

        def _tick():

            if not self.running:
                return

            remaining = int(end_time - time.time())

            if remaining <= 0:
                self.update("🚀 Đang chạy...")
                return

            if stop_event and stop_event.is_set():
                return

            self.update(f"⏳ {message}\n\nTiếp tục sau {remaining} giây...")

            self.root.after(1000, _tick)

        self.root.after(0, _tick)
    # ===============================
    # STOP OVERLAY
    # ===============================
    def stop(self):
        self.running = False
        if self.overlay:
            self.overlay.destroy()
            self.overlay = None
            self.label = None