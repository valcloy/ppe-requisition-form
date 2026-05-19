# 📋 PPE Replacement Requisition Form — PT. Kalimantan Alumina Nusantara

Form digital untuk pengisian **PPE Replacement Requisition** (PTKAN/FRM/ADMIN/2025/001) yang menghasilkan PDF identik dengan form asli.

---

## 📁 Isi Repository

| File | Fungsi |
|------|--------|
| `ppe_form.html` | Form web untuk mengisi data (buka di browser) |
| `generate_pdf.py` | Script Python untuk generate PDF dari data JSON |
| `PPE_Requisition_CONTOH.pdf` | Contoh hasil output PDF |

---

## 🚀 Cara Pakai

### Langkah 1 — Isi Form
1. Download `ppe_form.html`
2. Buka di browser (Chrome / Edge direkomendasikan)
3. Isi semua data:
   - Departemen & Tanggal
   - Nama dan E.E. No. setiap karyawan (maks. 8)
   - Item PPE yang diminta (Qty, Ukuran, Tanggal, Paraf)
   - Nama penandatangan (Requested / Approved / Reviewed)
4. Klik **Download PDF Data** → file `.json` akan terunduh

### Langkah 2 — Generate PDF
1. Siapkan satu folder yang berisi:
   - `generate_pdf.py`
   - `5__Uniform_-_PPE_Request_Form.pdf` ← PDF asli (form kosong)
   - File `.json` hasil dari form HTML
2. Install dependencies (cukup sekali):
   ```bash
   pip install pypdf reportlab
   ```
3. Jalankan script:
   ```bash
   python generate_pdf.py PPE_Data_NamaDept_2025-05-19.json
   ```
4. PDF hasil akan muncul di folder yang sama, contoh: `PPE_Requisition_Production_2025-05-19.pdf`

---

## 📅 Jadwal Pengiriman

> - **Submission:** Setiap **Jumat pukul 16.00**
> - **Pengambilan PPE:** **Senin minggu berikutnya pukul 10.00**
> - Penggantian dilakukan atas dasar **1 : 1** (satu item diganti satu item)

---

## ⚙️ Requirements

- Python 3.7+
- Library: `pypdf`, `reportlab`
- PDF asli form kosong: `5__Uniform_-_PPE_Request_Form.pdf`

---

## 📌 Catatan

- Form mendukung hingga **8 karyawan** per submission
- PDF output **identik** dengan form asli — teks dioverlay langsung di atas template
- Format tanggal otomatis: `DD/MM/YYYY`

---

*PT. Kalimantan Alumina Nusantara — General Admin*
