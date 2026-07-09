#!/usr/bin/env python3
"""
qr_kiosk_designer.py
Kiosk-friendly QR designer with live preview, gradients, logo, rename-before-save,
transparent-background option, and dark minimal UI.

Requires:
    pip install pillow qrcode
"""

import io
import os
import math
import qrcode
import tkinter as tk
from tkinter import ttk, filedialog, colorchooser, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageOps

# Choose the best resample constant across Pillow versions
try:
    RESAMPLE = Image.Resampling.LANCZOS  # Pillow >= 9.1
except AttributeError:
    try:
        RESAMPLE = Image.LANCZOS
    except AttributeError:
        RESAMPLE = Image.ANTIALIAS  # fallback (older Pillow)


class QRKioskDesigner(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QR Generator by GVP")
        self.configure(bg="#0b0f14")
        self.geometry("980x660")
        self.minsize(900, 620)

        # State
        self.qr_size = 600  # preview canvas size (square)
        self.logo_img = None
        self.logo_path = None

        # Default options
        self.url_var = tk.StringVar(value="Paste your link or text here")
        self.fg_start = "#000000"    # QR primary color start (or solid)
        self.fg_end = "#000000"      # end for gradient
        self.bg_color = "#ffffff"    # background color when not transparent
        self.gradient_var = tk.StringVar(value="None")  # None, Horizontal, Vertical, Radial
        self.transparent_var = tk.BooleanVar(value=False)
        self.filename_var = tk.StringVar(value="my_qr.png")
        self.quick_size_var = tk.IntVar(value=500)

        # Build UI (simplified)
        self._build_ui()
        # Initial render
        self._render_preview()

    def _build_ui(self):
        # Top container: left controls, right preview
        main = tk.Frame(self, bg="#0b0f14")
        main.pack(fill="both", expand=True, padx=14, pady=12)

        controls = tk.Frame(main, bg="#0b0f14")
        controls.pack(side="left", fill="y", padx=(0,14))

        preview_frame = tk.Frame(main, bg="#08121a", bd=0)
        preview_frame.pack(side="right", fill="both", expand=True)

        # Controls (stacked, minimal)
        # URL
        tk.Label(controls, text="Link / Text", fg="#ffffff", bg="#0b0f14", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        url_entry = tk.Entry(controls, textvariable=self.url_var, width=50, font=("Segoe UI", 11))
        url_entry.pack(pady=(2,8))
        url_entry.bind("<KeyRelease>", lambda e: self._render_preview_debounced())

        # Gradient mode
        tk.Label(controls, text="Gradient", fg="#ffffff", bg="#0b0f14" , font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6,0))
        gmenu = ttk.Combobox(controls, values=["None", "Horizontal", "Vertical", "Radial"],
                             textvariable=self.gradient_var, state="readonly", width=54)
        gmenu.pack(pady=(2,6))
        gmenu.bind("<<ComboboxSelected>>", lambda e: self._render_preview())

        # Color pickers
        btn_fg = tk.Button(controls, text="QR Color (Start)", width=20, command=self._pick_fg_start,
                           bg="#002555", fg="#e6eef6", font=("Segoe UI", 10, "bold"))
        btn_fg.pack(pady=4)
        btn_fg2 = tk.Button(controls, text="QR Color (End)", width=20, command=self._pick_fg_end,
                            bg="#002555", fg="#e6eef6", font=("Segoe UI", 10, "bold"))
        btn_fg2.pack(pady=4)

        btn_bg = tk.Button(controls, text="Background Color", width=20, command=self._pick_bg,
                           bg="#002555", fg="#e6eef6", font=("Segoe UI", 10, "bold"))
        btn_bg.pack(pady=6)

        # Logo
        tk.Label(controls, text="Logo (optional)", fg="#ffffff", bg="#0b0f14", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        lframe = tk.Frame(controls, bg="#0b0f14")
        lframe.pack(pady=(2,6))
        tk.Button(lframe, text="Load Logo", width=12, command=self._load_logo, bg="#00ff48", fg="#000000").pack(side="left")
        tk.Button(lframe, text="Clear", width=8, command=self._clear_logo, bg="#ff0000", fg="#fff").pack(side="left", padx=(6,0))

        # Size quickpicker (keeps UI minimal)
        tk.Label(controls, text="Preview Size", fg="#ffffff", bg="#0b0f14", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(6,0))
        size_spin = tk.Spinbox(controls, from_=300, to=1200, increment=50, textvariable=self.quick_size_var, width=8,
                               command=self._on_size_change)
        size_spin.pack(pady=(2,6))

        # Filename & Save
        tk.Label(controls, text="Filename", fg="#ffffff", bg="#0b0f14", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        fname = tk.Entry(controls, textvariable=self.filename_var, width=50, font=("Segoe UI", 11))
        fname.pack(pady=(2,8))

        # Transparent background checkbox
        tk.Checkbutton(controls, text="Transparent Background" , font=("Segoe UI", 10, "bold"), variable=self.transparent_var,
                       command=self._on_transparent_toggle, bg="#0b0f14", fg="#ffffff", selectcolor="#000000",
                       activebackground="#0b0f14").pack(anchor="w", pady=(6,8))

        save_btn = tk.Button(controls, text="Save QR", width=22, command=self._save_qr, bg="#008cff", fg="white", font=("Segoe UI", 11, "bold"))
        save_btn.pack(pady=(4,10))

        # Status small
        self.status = tk.Label(controls, text="Ready", fg="#9fb0c8", bg="#0b0f14", font=("Segoe UI", 9))
        self.status.pack(anchor="w", pady=(8,0))

        # Preview area (canvas)
        preview_inner = tk.Frame(preview_frame, bg="#08121a")
        preview_inner.pack(fill="both", expand=True, padx=8, pady=8)
        self.preview_label = tk.Label(preview_inner, text="● Live Preview", fg="#dff1ff", bg="#08121a", font=("Segoe UI", 10, "bold"))
        self.preview_label.pack(anchor="nw", padx=6, pady=(4,0))

        self.canvas_holder = tk.Frame(preview_inner, bg="#101520")
        self.canvas_holder.pack(expand=True, fill="both", padx=12, pady=12)

        # use a Label to show the PIL image (keeps it simple)
        self.img_label = tk.Label(self.canvas_holder, bg="#101520")
        self.img_label.pack(expand=True)

        # Bind quick keys: Ctrl+S save
        self.bind_all("<Control-s>", lambda e: self._save_qr())

        # Debounce timer id
        self._after_id = None

    # ---------- UI callbacks ----------
    def _pick_fg_start(self):
        c = colorchooser.askcolor(title="Choose QR start color", initialcolor=self.fg_start)
        if c and c[1]:
            self.fg_start = c[1]
            self._render_preview()

    def _pick_fg_end(self):
        c = colorchooser.askcolor(title="Choose QR end color", initialcolor=self.fg_end)
        if c and c[1]:
            self.fg_end = c[1]
            self._render_preview()

    def _pick_bg(self):
        c = colorchooser.askcolor(title="Choose background color", initialcolor=self.bg_color)
        if c and c[1]:
            self.bg_color = c[1]
            self._render_preview()

    def _on_transparent_toggle(self):
        # if transparent selected, background color is irrelevant for save; still preview (we'll show transparency)
        self._render_preview()

    def _load_logo(self):
        path = filedialog.askopenfilename(title="Select logo image",
                                          filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.webp;*.bmp"), ("All files", "*.*")])
        if not path:
            return
        try:
            img = Image.open(path).convert("RGBA")
            self.logo_img = img
            self.logo_path = path
            self.status.config(text=f"Loaded logo: {os.path.basename(path)}")
            self._render_preview()
        except Exception as e:
            messagebox.showerror("Logo error", f"Could not load logo: {e}")

    def _clear_logo(self):
        self.logo_img = None
        self.logo_path = None
        self.status.config(text="Logo cleared")
        self._render_preview()

    def _on_size_change(self):
        try:
            s = int(self.quick_size_var.get())
            if s < 200: s = 200
            if s > 1200: s = 1200
            self.qr_size = s
            self._render_preview()
        except Exception:
            pass

    # ---------- QR generation & preview ----------
    def _render_preview_debounced(self, delay=250):
        """Call when typing rapidly; debounce to avoid heavy re-rendering"""
        if self._after_id:
            self.after_cancel(self._after_id)
        self._after_id = self.after(delay, self._render_preview)

    def _render_preview(self):
        self._after_id = None
        try:
            data = self.url_var.get().strip()
            if not data:
                data = " "  # qrcode lib wants non-empty; show blank QR otherwise
            size = int(self.quick_size_var.get())
            img = self._generate_qr_image(data, size)
            # convert to Tk image and display
            tk_img = ImageTk.PhotoImage(img.resize((min(size, self.qr_size), min(size, self.qr_size)), RESAMPLE))
            self.img_label.configure(image=tk_img)
            self.img_label.image = tk_img
            self.status.config(text="Preview updated")
        except Exception as e:
            # show error in status but continue
            self.status.config(text=f"Preview error: {e}")

    def _generate_qr_image(self, data, px_size=600):
        """
        Returns a PIL RGBA image (px_size x px_size).
        If transparent checkbox is off, background will be opaque using bg_color.
        Applies gradient fill for QR modules, and places logo if present.
        """
        # 1) create QrCode (monochrome) as an image (white background, black modules)
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        base_qr = qr.make_image(fill_color="black", back_color="white").convert("L")  # single channel mask

        # scale QR to requested px_size
        # compute scale to keep crisp modules - resize using nearest
        orig_w, orig_h = base_qr.size
        scale = px_size / max(orig_w, orig_h)
        new_w = max(1, int(orig_w * scale))
        qr_img = base_qr.resize((new_w, new_w), Image.NEAREST)  # keep blocks crisp

        # create colored foreground (gradient or solid)
        fg_img = Image.new("RGBA", qr_img.size, (0, 0, 0, 0))
        gradient_mode = self.gradient_var.get()

        if gradient_mode == "None":
            # solid fill = fg_start
            fg_color = self._hex_to_rgba(self.fg_start)
            draw = ImageDraw.Draw(fg_img)
            draw.rectangle([0, 0, qr_img.size[0], qr_img.size[1]], fill=fg_color)
        else:
            # create gradient image
            fg_img = self._create_gradient(qr_img.size, self.fg_start, self.fg_end, gradient_mode)

        # prepare background
        if self.transparent_var.get():
            out = Image.new("RGBA", qr_img.size, (0, 0, 0, 0))
        else:
            out = Image.new("RGBA", qr_img.size, self._hex_to_rgba(self.bg_color))

        # Use QR mask to composite: where mask is black (modules), show fg_img; where mask is white, show background
        # qr_img is L with black modules => pixels with low value denote modules
        mask = Image.eval(qr_img, lambda x: 255 - x)  # now mask is 255 where modules exist
        out.paste(fg_img, (0, 0), mask)

        # Optionally paste logo centered
        if self.logo_img is not None:
            logo = self.logo_img.copy()
            # scale logo to about 18% of QR width (adjust to taste)
            max_logo_w = int(qr_img.size[0] * 0.18)
            w, h = logo.size
            ratio = max_logo_w / max(w, h)
            new_logo_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
            logo = logo.resize(new_logo_size, RESAMPLE)
            # if logo has no alpha, convert to RGBA
            if logo.mode != "RGBA":
                logo = logo.convert("RGBA")
            lx = (qr_img.size[0] - logo.size[0]) // 2
            ly = (qr_img.size[1] - logo.size[1]) // 2
            # paste with alpha
            out.alpha_composite(logo, (lx, ly))

        # return final image (RGBA)
        return out

    def _create_gradient(self, size, hex1, hex2, mode):
        w, h = size
        r1, g1, b1 = self._hex_to_rgb(hex1)
        r2, g2, b2 = self._hex_to_rgb(hex2)

        gradient = Image.new("RGBA", (w, h))
        pix = gradient.load()

        if mode == "Horizontal":
            for x in range(w):
                t = x / max(1, w - 1)
                r = int(r1 + (r2 - r1) * t)
                g = int(g1 + (g2 - g1) * t)
                b = int(b1 + (b2 - b1) * t)
                for y in range(h):
                    pix[x, y] = (r, g, b, 255)
        elif mode == "Vertical":
            for y in range(h):
                t = y / max(1, h - 1)
                r = int(r1 + (r2 - r1) * t)
                g = int(g1 + (g2 - g1) * t)
                b = int(b1 + (b2 - b1) * t)
                for x in range(w):
                    pix[x, y] = (r, g, b, 255)
        else:  # Radial
            cx = w / 2.0
            cy = h / 2.0
            maxd = math.hypot(cx, cy)
            for y in range(h):
                for x in range(w):
                    d = math.hypot(x - cx, y - cy)
                    t = min(1.0, d / maxd)
                    r = int(r1 + (r2 - r1) * t)
                    g = int(g1 + (g2 - g1) * t)
                    b = int(b1 + (b2 - b1) * t)
                    pix[x, y] = (r, g, b, 255)
        return gradient

    # ---------- Save ----------
    def _save_qr(self):
        # Generate final image at larger size for saving (use spinner size)
        try:
            data = self.url_var.get().strip() or " "
            s = int(self.quick_size_var.get())
            final = self._generate_qr_image(data, s)

            # Ask filename (pre-fill with filename_var)
            default_name = self.filename_var.get().strip() or "my_qr.png"
            fpath = filedialog.asksaveasfilename(defaultextension=".png",
                                                 filetypes=[("PNG image", "*.png")],
                                                 initialfile=default_name,
                                                 title="Save QR code as...")
            if not fpath:
                return

            # If transparent requested, ensure alpha preserved. Otherwise, convert to RGB and use bg color.
            if self.transparent_var.get():
                final.save(fpath, format="PNG")
            else:
                # flatten onto bg color to avoid alpha
                bg = Image.new("RGBA", final.size, self._hex_to_rgba(self.bg_color))
                bg.alpha_composite(final)
                # save as PNG (no alpha) or keep PNG; user asked to remove separate transparent button, so keep PNG
                bg.convert("RGB").save(fpath, format="PNG")
            self.status.config(text=f"Saved: {os.path.basename(fpath)}")
            messagebox.showinfo("Saved", f"QR code saved as:\n{fpath}")
        except Exception as e:
            messagebox.showerror("Save error", f"Could not save QR: {e}")

    # ---------- Utilities ----------
    @staticmethod
    def _hex_to_rgb(hexc):
        hexc = hexc.lstrip("#")
        lv = len(hexc)
        if lv == 3:
            hexc = ''.join([c*2 for c in hexc])
        return tuple(int(hexc[i:i+2], 16) for i in (0, 2, 4))

    @staticmethod
    def _hex_to_rgba(hexc, alpha=255):
        r, g, b = QRKioskDesigner._hex_to_rgb(hexc)
        return (r, g, b, alpha)


if __name__ == "__main__":
    app = QRKioskDesigner()
    app.mainloop()
