import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import math
import os

root = tk.Tk()
root.title("Form1 - Variant 4")
root.geometry("650x450")

img_orig = None
img_affine = None
img_inverse = None
img_nonlinear = None

def show_image(img, lbl, max_w=200, max_h=150):
    if img is None:
        lbl.config(image='', bg='white')
        lbl.image = None
        return
    w, h = img.size
    scale = min(max_w / w, max_h / h, 1.0)
    im_r = img.resize((int(w * scale), int(h * scale)))
    tk_img = ImageTk.PhotoImage(im_r)
    lbl.config(image=tk_img)
    lbl.image = tk_img

def open_image():
    global img_orig
    path = filedialog.askopenfilename(filetypes=[("Images", "*.bmp;*.jpg;*.png;*.jpeg")])
    if not path:
        return
    try:
        img_orig = Image.open(path).convert("RGB")
        show_image(img_orig, lbl_orig)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to open file:\n{e}")

def save_image(img):
    if img is None:
        messagebox.showwarning("Warning", "No image to save")
        return
    path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
    if not path:
        return
    img.save(path)
    messagebox.showinfo("Saved", "Image saved successfully")

def affine_transform():
    global img_affine
    if img_orig is None:
        messagebox.showwarning("Error", "Load image first")
        return
    
    w, h = img_orig.size
    kx, ky = 1.5, 1.5
    nw, nh = int(w * kx), int(h * ky)
    
    result = Image.new("RGB", (nw, nh), (255, 255, 255))
    src = img_orig.load()
    dst = result.load()
    
    for i in range(nw):
        for j in range(nh):
            xi = int(i / kx)
            yi = int(j / ky)
            xi_reflected = w - 1 - xi
            
            if 0 <= xi_reflected < w and 0 <= yi < h:
                dst[i, j] = src[xi_reflected, yi]
    
    img_affine = result
    show_image(img_affine, lbl_affine)

def inverse_button_action():
    global img_inverse, img_orig
    if img_affine is None:
        messagebox.showwarning("Error", "Run affine transform first")
        return
    
    w_final, h_final = img_orig.size
    w_aff, h_aff = img_affine.size
    kx, ky = 1.5, 1.5
    
    result = Image.new("RGB", (w_final, h_final), (255, 255, 255))
    src = img_affine.load()
    dst = result.load()
    
    for i in range(w_final):
        for j in range(h_final):
            i_reflected = w_final - 1 - i
            xi = int(i_reflected * kx)
            yi = int(j * ky)
            
            if 0 <= xi < w_aff and 0 <= yi < h_aff:
                dst[i, j] = src[xi, yi]
                
    img_inverse = result
    show_image(img_inverse, lbl_inverse)

def nonlinear_transform():
    global img_nonlinear
    if img_orig is None:
        messagebox.showwarning("Error", "Load image first")
        return

    w, h = img_orig.size
    result = Image.new("RGB", (w, h), (255, 255, 255))
    src = img_orig.load()
    dst = result.load()
    
    scale_ln = (w - 1) / math.log(w) if w > 1 else 1

    for i in range(w):
        for j in range(h):
            if i > 0:
                xi = int(math.log(i) * scale_ln)
                yi = j
                if 0 <= xi < w and 0 <= yi < h:
                    dst[i, j] = src[xi, yi]

    img_nonlinear = result
    show_image(img_nonlinear, lbl_nonlinear, max_w=400, max_h=120)

btn_open = tk.Button(root, text="Open", command=open_image)
btn_open.place(x=10, y=10, width=80)

btn_aff = tk.Button(root, text="Direct", command=affine_transform)
btn_aff.place(x=100, y=10, width=80)

btn_save_aff = tk.Button(root, text="Save", command=lambda: save_image(img_affine))
btn_save_aff.place(x=190, y=10, width=80)

btn_inv = tk.Button(root, text="Inverse", command=inverse_button_action)
btn_inv.place(x=280, y=10, width=80)

btn_save_inv = tk.Button(root, text="Save", command=lambda: save_image(img_inverse))
btn_save_inv.place(x=370, y=10, width=80)

lbl_orig = tk.Label(root, bg="white", relief="solid", text="Original")
lbl_orig.place(x=10, y=50, width=200, height=150)

lbl_affine = tk.Label(root, bg="white", relief="solid", text="Scale+Reflect")
lbl_affine.place(x=220, y=50, width=200, height=150)

lbl_inverse = tk.Label(root, bg="white", relief="solid", text="Back to Orig")
lbl_inverse.place(x=430, y=50, width=200, height=150)

btn_nl = tk.Button(root, text="Nonlinear", command=nonlinear_transform)
btn_nl.place(x=10, y=230, width=80)

btn_save_nl = tk.Button(root, text="Save", command=lambda: save_image(img_nonlinear))
btn_save_nl.place(x=100, y=230, width=80)

lbl_nonlinear = tk.Label(root, bg="white", relief="solid", text="i = exp(x')")
lbl_nonlinear.place(x=10, y=260, width=400, height=120)

root.mainloop()