"""
generate_pdf.py — PT. KAN PPE Replacement Requisition
======================================================
Cara pakai:
  1. Taruh file ini, PDF asli, dan file .json di folder yang sama.
  2. Jalankan:
       python generate_pdf.py <nama_file.json>
  3. PDF hasil akan keluar di folder yang sama.

Requirements:
  pip install pypdf reportlab
"""

import sys, json, os
from datetime import datetime
from io import BytesIO

from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter


# ─────────────────────────────────────────────
# KONFIGURASI
# ─────────────────────────────────────────────
ORIGINAL_PDF = "5__Uniform_-_PPE_Request_Form.pdf"

PAGE_W = 841.89   # A4 landscape
PAGE_H = 595.276

# ─────────────────────────────────────────────
# KOORDINAT PRESISI (dari analisis pdfplumber)
# ─────────────────────────────────────────────

# X entry nama karyawan (tepat setelah label "Name:" berakhir)
EMP_NAME_X = [195.3, 281.5, 362.7, 443.8, 524.9, 606.0, 690.4, 771.5]

# X entry E.E. No. (tepat setelah label "No.:" berakhir)
EE_ENTRY_X = [201.6, 287.9, 369.0, 450.1, 531.2, 612.4, 696.7, 777.8]

# Center X sub-kolom Qty, Size, Date, Sign per karyawan
QTY_CX  = [186.8, 270.4, 351.6, 432.7, 513.8, 595.0, 679.3, 760.4]
SIZE_CX = [209.6, 290.8, 371.9, 453.0, 534.1, 615.2, 699.6, 780.7]
DATE_CX = [229.9, 310.9, 392.1, 473.2, 554.3, 635.5, 719.8, 800.9]
SIGN_CX = [250.2, 331.4, 412.5, 493.6, 574.7, 657.4, 740.2, 821.3]

# Y center tiap baris PPE (sistem koordinat ReportLab: y=0 di bawah)
PPE_ROW_Y = [
    326.28,  # 1  PT-KAN Polo Shirt
    317.18,  # 2  Strap/Chin Strap Helmet
    308.08,  # 3  Safety Helmet White
    298.88,  # 4  Safety Helmet Yellow
    289.78,  # 5  Safety Helmet Grey
    280.68,  # 6  Safety Helmet Blue
    271.58,  # 7  Safety Helmet Red
    262.48,  # 8  T-shirt Grey Inner
    253.28,  # 9  Production Uniform
    244.18,  # 10 Production Pants
    235.08,  # 11 Safety Uniform
    225.98,  # 12 Safety Pants
    216.88,  # 13 Safety Shoes Low Cut
    207.68,  # 14 Safety Shoes High Cut
]

# Y baris header karyawan
NAME_ROW_Y = 356.9   # baris "Name:"
EE_ROW_Y   = 349.0   # baris "E.E. No.:"

# Department & Date (baris atas)
DEPT_ENTRY_X = 100.0   # setelah kata "Department:"
DEPT_Y       = 405.9
DATE_ENTRY_X = 710.0   # setelah label "Date:" (x1=708.6)
DATE_Y       = 405.9

# Signatory X start per kolom
SIG_X      = [10.9, 342.5, 646.7]
SIG_NAME_Y = 149.8
SIG_DATE_Y = 141.1
SIG_NAME_OFFSET = 22   # px setelah "Name:" label


# ─────────────────────────────────────────────
# UTIL
# ─────────────────────────────────────────────

def fmt_date(date_str):
    """YYYY-MM-DD → DD/MM/YY (pendek agar muat di kolom sempit)"""
    if not date_str:
        return ""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        return d.strftime("%d/%m/%y")
    except Exception:
        return date_str

def fmt_date_full(date_str):
    """YYYY-MM-DD → DD/MM/YYYY (untuk field yang lebar)"""
    if not date_str:
        return ""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        return d.strftime("%d/%m/%Y")
    except Exception:
        return date_str

def trunc(text, n):
    t = str(text or "").strip()
    return t[:n] if len(t) > n else t


# ─────────────────────────────────────────────
# OVERLAY
# ─────────────────────────────────────────────

def build_overlay(data: dict) -> bytes:
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(PAGE_W, PAGE_H))

    FONT      = "Helvetica"
    FONT_BOLD = "Helvetica-Bold"

    def left(text, x, y, fs, font=FONT, max_c=99):
        t = trunc(text, max_c)
        if not t: return
        c.setFont(font, fs)
        c.drawString(x, y, t)

    def center(text, cx, y, fs, font=FONT, max_c=99):
        t = trunc(text, max_c)
        if not t: return
        c.setFont(font, fs)
        c.drawCentredString(cx, y, t)

    # ── DEPARTMENT ──
    left(data.get("department",""), DEPT_ENTRY_X, DEPT_Y, fs=7.5, max_c=30)

    # ── DATE (kanan atas) ──
    left(fmt_date_full(data.get("date","")), DATE_ENTRY_X, DATE_Y, fs=7.5, max_c=12)

    # ── EMPLOYEES ──
    for i, emp in enumerate(data.get("employees",[])[:8]):
        if not str(emp.get("name","")).strip():
            continue

        # Nama karyawan — tulis setelah "Name:" label
        left(emp.get("name",""), EMP_NAME_X[i], NAME_ROW_Y, fs=6.2, max_c=16)

        # EE No — tulis setelah "No.:" label
        left(emp.get("eeNo",""), EE_ENTRY_X[i], EE_ROW_Y, fs=5.8, max_c=12)

        # PPE rows
        for pi, row_y in enumerate(PPE_ROW_Y):
            ppe_list = emp.get("ppe", [])
            if pi >= len(ppe_list):
                break
            ppe = ppe_list[pi]

            qty = str(ppe.get("qty","")).strip()
            if qty and qty != "0":
                center(qty, QTY_CX[i], row_y, fs=6.5, max_c=3)

            size = str(ppe.get("size","")).strip()
            center(size, SIZE_CX[i], row_y, fs=6.5, max_c=5)

            date_val = fmt_date(ppe.get("date",""))
            center(date_val, DATE_CX[i], row_y, fs=5.8, max_c=8)

            sign = str(ppe.get("sign","")).strip()
            center(sign, SIGN_CX[i], row_y, fs=6.5, max_c=6)

    # ── SIGNATORIES ──
    for si, sig in enumerate(data.get("signatories",[{},{},{}])[:3]):
        sx = SIG_X[si]
        left(sig.get("name",""), sx + SIG_NAME_OFFSET, SIG_NAME_Y, fs=7.0, max_c=25)
        left(fmt_date_full(sig.get("date","")), sx + SIG_NAME_OFFSET, SIG_DATE_Y, fs=7.0, max_c=12)

    c.save()
    buf.seek(0)
    return buf.read()


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Penggunaan: python generate_pdf.py <data.json>")
        sys.exit(1)

    json_path = sys.argv[1]
    if not os.path.exists(json_path):
        print(f"Error: '{json_path}' tidak ditemukan.")
        sys.exit(1)
    if not os.path.exists(ORIGINAL_PDF):
        print(f"Error: PDF asli '{ORIGINAL_PDF}' tidak ditemukan.")
        sys.exit(1)

    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)

    n_emp = sum(1 for e in data.get("employees",[]) if str(e.get("name","")).strip())
    print(f"✓ Membaca: {json_path}")
    print(f"  Departemen : {data.get('department','-')}")
    print(f"  Tanggal    : {data.get('date','-')}")
    print(f"  Karyawan   : {n_emp}")

    overlay_bytes = build_overlay(data)

    reader  = PdfReader(ORIGINAL_PDF)
    overlay = PdfReader(BytesIO(overlay_bytes))
    writer  = PdfWriter()

    page = reader.pages[0]
    page.merge_page(overlay.pages[0])
    writer.add_page(page)

    dept  = data.get("department","Unknown").replace(" ","_")
    date  = data.get("date","nodate")
    out   = f"PPE_Requisition_{dept}_{date}.pdf"

    with open(out,"wb") as f:
        writer.write(f)

    print(f"\n✓ PDF selesai: {out}")


if __name__ == "__main__":
    main()
