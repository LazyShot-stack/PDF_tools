import os
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from pypdf import PdfReader, PdfWriter
from pdf2image import convert_from_path
import img2pdf
from PIL import Image
import pikepdf
import fitz  # PyMuPDF


# ----------------- Core Functions -----------------
def merge_pdfs():
    files = filedialog.askopenfilenames(title="Select PDFs to merge", filetypes=[("PDF files", "*.pdf")])
    if not files:
        return
    out_path = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save merged PDF as")
    if not out_path:
        return

    merger = PdfWriter()
    for f in files:
        merger.append(f)
    merger.write(out_path)
    merger.close()
    messagebox.showinfo("Done", f"Merged {len(files)} PDFs into:\n{out_path}")


def split_pdf():
    file = filedialog.askopenfilename(title="Select PDF to split", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    out_dir = filedialog.askdirectory(title="Select output folder")
    if not out_dir:
        return
    reader = PdfReader(file)
    for i, page in enumerate(reader.pages):
        writer = PdfWriter()
        writer.add_page(page)
        out_file = os.path.join(out_dir, f"page_{i+1}.pdf")
        with open(out_file, "wb") as f:
            writer.write(f)
    messagebox.showinfo("Done", f"Split into {len(reader.pages)} pages.")


def compress_pdf():
    file = filedialog.askopenfilename(title="Select PDF to compress", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    out_path = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save compressed PDF as")
    if not out_path:
        return
    try:
        subprocess.run([
            "gswin64c", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4",
            "-dPDFSETTINGS=/ebook", "-dNOPAUSE", "-dQUIET", "-dBATCH",
            f"-sOutputFile={out_path}", file
        ], check=True)
        messagebox.showinfo("Done", f"Compressed PDF saved as:\n{out_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Ghostscript not found or failed:\n{e}")


def pdf_to_images():
    file = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    out_dir = filedialog.askdirectory(title="Select output folder")
    if not out_dir:
        return
    images = convert_from_path(file, dpi=200)
    for i, img in enumerate(images):
        img.save(os.path.join(out_dir, f"page_{i+1}.jpg"), "JPEG")
    messagebox.showinfo("Done", f"Saved {len(images)} pages as JPGs.")


def images_to_pdf():
    files = filedialog.askopenfilenames(title="Select images", filetypes=[("Image files", "*.jpg;*.png")])
    if not files:
        return
    out_pdf = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save PDF as")
    if not out_pdf:
        return
    with open(out_pdf, "wb") as f:
        f.write(img2pdf.convert(files))
    messagebox.showinfo("Done", f"Created PDF:\n{out_pdf}")


def extract_text():
    file = filedialog.askopenfilename(title="Select PDF to extract text", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    out_txt = filedialog.asksaveasfilename(defaultextension=".txt", title="Save text file as")
    if not out_txt:
        return
    doc = fitz.open(file)
    text = ""
    for page in doc:
        text += page.get_text()
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(text)
    messagebox.showinfo("Done", f"Text saved to:\n{out_txt}")


def add_watermark():
    pdf_file = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
    if not pdf_file:
        return
    watermark_text = simpledialog.askstring("Watermark", "Enter watermark text:")
    if not watermark_text:
        return
    out_pdf = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save watermarked PDF as")
    if not out_pdf:
        return

    reader = PdfReader(pdf_file)
    writer = PdfWriter()

    for page in reader.pages:
        page_obj = page
        # overlay text using PyMuPDF
        with fitz.open() as temp_doc:
            temp_page = temp_doc.new_page(width=page.mediabox.width, height=page.mediabox.height)
            temp_page.insert_text((72, 72), watermark_text, fontsize=30, color=(0.5, 0.5, 0.5), rotate=45)
            temp_doc.save("temp_watermark.pdf")

        watermark = PdfReader("temp_watermark.pdf")
        page_obj.merge_page(watermark.pages[0])
        writer.add_page(page_obj)

    writer.write(out_pdf)
    os.remove("temp_watermark.pdf")
    messagebox.showinfo("Done", f"Watermark added:\n{out_pdf}")


def protect_pdf():
    file = filedialog.askopenfilename(title="Select PDF to protect", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    pwd = simpledialog.askstring("Password", "Enter password:")
    if not pwd:
        return
    out_pdf = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save protected PDF as")
    if not out_pdf:
        return
    reader = PdfReader(file)
    writer = PdfWriter()
    for p in reader.pages:
        writer.add_page(p)
    writer.encrypt(pwd)
    with open(out_pdf, "wb") as f:
        writer.write(f)
    messagebox.showinfo("Done", f"Protected PDF saved:\n{out_pdf}")


def unlock_pdf():
    file = filedialog.askopenfilename(title="Select locked PDF", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    pwd = simpledialog.askstring("Password", "Enter current password:")
    if not pwd:
        return
    out_pdf = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save unlocked PDF as")
    if not out_pdf:
        return
    try:
        with pikepdf.open(file, password=pwd) as pdf:
            pdf.save(out_pdf)
        messagebox.showinfo("Done", f"Unlocked PDF saved:\n{out_pdf}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to unlock:\n{e}")


def rotate_pdf():
    file = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
    if not file:
        return
    degrees = simpledialog.askinteger("Rotate", "Enter rotation (90, 180, 270):")
    if degrees not in [90, 180, 270]:
        messagebox.showerror("Error", "Invalid rotation value.")
        return
    out_pdf = filedialog.asksaveasfilename(defaultextension=".pdf", title="Save rotated PDF as")
    if not out_pdf:
        return
    reader = PdfReader(file)
    writer = PdfWriter()
    for page in reader.pages:
        page.rotate(degrees)
        writer.add_page(page)
    with open(out_pdf, "wb") as f:
        writer.write(f)
    messagebox.showinfo("Done", f"Rotated PDF saved:\n{out_pdf}")


# ----------------- GUI -----------------
root = tk.Tk()
root.title("PDF Toolbox (Offline iLovePDF Alternative)")
root.geometry("480x600")
root.resizable(False, False)

tk.Label(root, text="PDF Toolbox", font=("Segoe UI", 18, "bold"), fg="#222").pack(pady=10)
tk.Label(root, text="Offline, Free, and Simple PDF Utility", font=("Segoe UI", 10), fg="#555").pack(pady=5)

frame = tk.Frame(root)
frame.pack(pady=10)

buttons = [
    ("Merge PDFs", merge_pdfs),
    ("Split PDF", split_pdf),
    ("Compress PDF", compress_pdf),
    ("PDF → Images", pdf_to_images),
    ("Images → PDF", images_to_pdf),
    ("Extract Text", extract_text),
    ("Add Watermark", add_watermark),
    ("Protect PDF", protect_pdf),
    ("Unlock PDF", unlock_pdf),
    ("Rotate PDF", rotate_pdf),
]

for text, cmd in buttons:
    tk.Button(frame, text=text, command=cmd, width=25, height=1, font=("Segoe UI", 10), bg="#e0e0e0").pack(pady=5)

tk.Label(root, text="Made with ❤️ using Python + Tkinter", font=("Segoe UI", 8), fg="#777").pack(side="bottom", pady=10)

root.mainloop()
