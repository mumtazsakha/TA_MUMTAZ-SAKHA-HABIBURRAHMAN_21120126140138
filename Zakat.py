import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageOps

# 1. Modul 1 ygy tipe data dan variabel
NISAB_GRAM = 85          # nisab emas (gram)
TARIF = 0.025            # 2,5%
TAKARAN_BERAS = 2.5      # kg per jiwa (bisa diubah sesuai ketetapan daerah)


# 2. Modul 4 yagesya Function
def rupiah(angka):
    return "Rp" + f"{angka:,.0f}".replace(",", ".")


def ke_angka(teks, nama):
    """Ubah teks input jadi float, validasi kosong/negatif/bukan angka.
    Format Indonesia: titik = pemisah ribuan, koma = desimal."""
    teks = teks.strip().replace("Rp", "").replace(" ", "")
    teks = teks.replace(".", "").replace(",", ".")
    if teks == "":
        raise ValueError(f"{nama} tidak boleh kosong.")
    try:
        nilai = float(teks)
    except ValueError:
        raise ValueError(f"{nama} harus berupa angka.")
    if nilai <= 0:
        raise ValueError(f"{nama} harus lebih dari 0.")
    return nilai
def format_ribuan(event):
    """Otomatis tampilkan titik ribuan saat mengetik (1000000 -> 1.000.000)."""
    entry = event.widget
    teks = entry.get()
    pos = entry.index(tk.INSERT)
    digit_sebelum = sum(c.isdigit() for c in teks[:pos])  # jumlah angka sebelum kursor

    angka = "".join(c for c in teks if c.isdigit())
    if angka == "":
        entry.delete(0, tk.END)
        return

    baru = f"{int(angka):,}".replace(",", ".")
    entry.delete(0, tk.END)
    entry.insert(0, baru)
    posisi = 0
    hitung = 0
    if digit_sebelum > 0:
        for i, c in enumerate(baru):
            if c.isdigit():
                hitung += 1
            if hitung == digit_sebelum:
                posisi = i + 1
                break
    entry.icursor(posisi)

# 3.4 Modul 5 dan Modul 6 ya ges ya OOP
class Zakat:
    def __init__(self, jenis):
        self.jenis = jenis

    def hitung(self):
        raise NotImplementedError("Harus diisi di class turunan")

    def buat_hasil(self, wajib, nisab, zakat, ringkasan):
        return {"wajib": wajib, "nisab": nisab, "zakat": zakat, "ringkasan": ringkasan}


class ZakatPenghasilan(Zakat):
    def __init__(self, penghasilan, harga_emas):
        super().__init__("Penghasilan")
        self.penghasilan = penghasilan
        self.harga_emas = harga_emas

    def hitung(self):
        nisab_bulanan = (NISAB_GRAM * self.harga_emas) / 12
        if self.penghasilan >= nisab_bulanan:
            zakat = self.penghasilan * TARIF
            return self.buat_hasil(True, nisab_bulanan, zakat,
                                   f"Penghasilan {rupiah(self.penghasilan)}")
        return self.buat_hasil(False, nisab_bulanan, 0,
                               f"Penghasilan {rupiah(self.penghasilan)}")


class ZakatEmas(Zakat):
    def __init__(self, berat_gram, harga_emas):
        super().__init__("Emas")
        self.berat = berat_gram
        self.harga_emas = harga_emas

    def hitung(self):
        nilai = self.berat * self.harga_emas
        if self.berat >= NISAB_GRAM:
            zakat = nilai * TARIF
            return self.buat_hasil(True, NISAB_GRAM, zakat, f"Emas {self.berat:g} gram")
        return self.buat_hasil(False, NISAB_GRAM, 0, f"Emas {self.berat:g} gram")


class ZakatFitrah(Zakat):
    def __init__(self, jiwa, harga_beras):
        super().__init__("Fitrah")
        self.jiwa = jiwa
        self.harga_beras = harga_beras

    def hitung(self):
        total_beras = self.jiwa * TAKARAN_BERAS
        zakat = total_beras * self.harga_beras
        # Fitrah tidak punya nisab, selalu wajib
        return self.buat_hasil(True, None, zakat,
                               f"Fitrah {self.jiwa} jiwa ({total_beras:g} kg beras)")


# 5. modul 8 GUI ygy
FIELD = {
    "Penghasilan": [("penghasilan", "Penghasilan per bulan (Rp)"),
                    ("harga_emas", "Harga emas per gram (Rp)")],
    "Emas": [("berat", "Berat emas yang dimiliki (gram)"),
             ("harga_emas", "Harga emas per gram (Rp)")],
    "Fitrah": [("jiwa", "Jumlah jiwa"),
               ("harga_beras", "Harga beras per kg (Rp)")],
}
FIELD_UANG = {"penghasilan", "harga_emas", "harga_beras"}

class AplikasiZakat:
    def __init__(self, root):
        self.root = root
        self.root.title("ZakatKu - Kalkulator Zakat")
        self.root.geometry("980x560")
        self.entries = {}
        self.riwayat = []  # dipakai sebagai STACK (append = push, pop = undo)

        # my latar bekaang gw
        folder = os.path.dirname(os.path.abspath(__file__))
        gambar = Image.open(os.path.join(folder, "latarbelakang.jpg"))
        gambar = ImageOps.fit(gambar, (1920, 1080))
        self.bg_img = ImageTk.PhotoImage(gambar)

        # Canvas sebagai latar, semua tulisan digambar langsung di atasnya
        self.canvas = tk.Canvas(root, highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.create_image(0, 0, image=self.bg_img, anchor="nw")
        self.lebar = 0
        self.canvas.bind("<Configure>", self.pusatkan)
        c = self.canvas
        warna = "black"   

        c.create_text(0, 30, text="Mykalzakat", font=("Arial", 18, "bold"),
                      fill=warna, tags="isi")
        c.create_text(0, 62, text="Membantu menghitung zakat anda",
                      font=("Arial", 10), fill=warna, tags="isi")

        c.create_text(-10, 100, text="Jenis zakat:", anchor="e",
                      font=("Arial", 10), fill=warna, tags="isi")
        self.jenis_var = tk.StringVar(value="Penghasilan")
        combo = ttk.Combobox(c, textvariable=self.jenis_var,
                             values=list(FIELD.keys()), state="readonly", width=15)
        c.create_window(0, 100, window=combo, anchor="w", tags="isi")
        combo.bind("<<ComboboxSelected>>", lambda e: self.buat_form())

        self.buat_form()

        gaya = dict(fg="white", font=("Arial", 10, "bold"), relief="flat",
                    bd=0, padx=12, pady=5, cursor="hand2", width=14,
                    highlightthickness=2, highlightbackground="white",
                    highlightcolor="white")
        b1 = tk.Button(c, text="Hitung", command=self.hitung,
                       bg="#2e7d32", activebackground="#1b5e20",
                       activeforeground="white", **gaya)
        b2 = tk.Button(c, text="Hapus Terakhir", command=self.hapus_terakhir,
                       bg="#f9a825", activebackground="#c17900",
                       activeforeground="white", **gaya)
        b3 = tk.Button(c, text="Hapus Semua", command=self.hapus_semua,
                       bg="#c62828", activebackground="#8e0000",
                       activeforeground="white", **gaya)
        c.create_window(-160, 250, window=b1, tags="isi")
        c.create_window(0, 250, window=b2, tags="isi")
        c.create_window(160, 250, window=b3, tags="isi")

        self.teks_hasil = c.create_text(0, 305, text="Hasil kamu ditampilin di sini",
                                        width=480, justify="center",
                                        font=("Arial", 11), fill=warna, tags="isi")

        c.create_text(0, 350, text="Riwayat perhitungan kamu:",
                      font=("Arial", 10, "bold"), fill=warna, tags="isi")
        self.listbox = tk.Listbox(c, height=10, width=65)
        c.create_window(0, 455, window=self.listbox, tags="isi")

        c.create_text(0, 580, text="Kalkulator Penghitung Zakat",
                      font=("Arial", 8), fill=warna, tags="isi")

    def pusatkan(self, event):
        """Jaga semua isi tetap di tengah saat ukuran jendela berubah."""
        self.canvas.move("isi", (event.width - self.lebar) / 2, 0)
        self.lebar = event.width

    def buat_form(self):
        for e in self.entries.values():
            e.destroy()
        self.canvas.delete("form")
        self.entries = {}
        for baris, (kunci, label) in enumerate(FIELD[self.jenis_var.get()]):
            y = 150 + baris * 40
            self.canvas.create_text(-10, y, text=label, anchor="e",
                                    font=("Arial", 10), fill="black",
                                    tags=("isi", "form"))
            entry = ttk.Entry(self.canvas, width=22)
            self.canvas.create_window(10, y, window=entry, anchor="w",
                                      tags=("isi", "form"))
            if kunci in FIELD_UANG:
                entry.bind("<KeyRelease>", format_ribuan)
            self.entries[kunci] = entry
        self.canvas.move("form", self.lebar / 2, 0)

    def ambil(self, kunci, nama):
        return ke_angka(self.entries[kunci].get(), nama)

    def hitung(self):
        jenis = self.jenis_var.get()
        try:
            if jenis == "Penghasilan":
                zakat = ZakatPenghasilan(self.ambil("penghasilan", "Penghasilan"),
                                         self.ambil("harga_emas", "Harga emas"))
            elif jenis == "Emas":
                zakat = ZakatEmas(self.ambil("berat", "Berat emas"),
                                  self.ambil("harga_emas", "Harga emas"))
            else:
                jiwa = self.ambil("jiwa", "Jumlah jiwa")
                if jiwa != int(jiwa):
                    raise ValueError("Jumlah jiwa harus bilangan bulat.")
                zakat = ZakatFitrah(int(jiwa), self.ambil("harga_beras", "Harga beras"))
        except ValueError as err:
            messagebox.showwarning("Input tidak valid", str(err))
            return

        hasil = zakat.hitung()
        if hasil["wajib"]:
            teks = f"Wajib zakat {jenis}: {rupiah(hasil['zakat'])}"
            if hasil["nisab"] is not None:
                if jenis == "Emas":
                    teks += f"\n(Sudah mencapai nisab {NISAB_GRAM} gram)"
                else:
                    teks += f"\n(Sudah mencapai nisab bulanan {rupiah(hasil['nisab'])})"
        else:
            if jenis == "Emas":
                teks = f"Belum wajib zakat.\nNisab emas {NISAB_GRAM} gram, Anda baru memiliki kurang dari itu."
            else:
                teks = f"Belum wajib zakat.\nNisab bulanan {rupiah(hasil['nisab'])}."
        self.canvas.itemconfig(self.teks_hasil, text=teks)

        catatan = f"{hasil['ringkasan']} -> " + (rupiah(hasil["zakat"]) if hasil["wajib"] else "Belum wajib")
        self.riwayat.append(catatan)  # push ke stack
        self.tampilkan_riwayat()

    def hapus_terakhir(self):
        """Undo: pop elemen teratas stack."""
        if self.riwayat:
            self.riwayat.pop()
            self.tampilkan_riwayat()
        else:
            messagebox.showinfo("Info", "Riwayat masih kosong.")

    def hapus_semua(self):
        self.riwayat.clear()
        self.tampilkan_riwayat()
        self.canvas.itemconfig(self.teks_hasil, text="Hasil akan tampil di sini")

    def tampilkan_riwayat(self):
        self.listbox.delete(0, tk.END)
        for no, item in enumerate(self.riwayat, start=1):  
            self.listbox.insert(tk.END, f"{no}. {item}")


if __name__ == "__main__":
    root = tk.Tk()
    AplikasiZakat(root)
    root.mainloop()