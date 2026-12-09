import json
import os
import datetime
import uuid
from typing import Dict, List, Optional


class Produk:
    """Merepresentasikan satu item barang di dalam inventaris toko."""

    def __init__(self, kode: str, nama: str, harga: float, stok: int, kategori: str):
        self.kode = kode.upper()
        self.nama = nama
        self.harga = float(harga)
        self.stok = int(stok)
        self.kategori = kategori

    def to_dict(self) -> Dict:
        return {
            "kode": self.kode,
            "nama": self.nama,
            "harga": self.harga,
            "stok": self.stok,
            "kategori": self.kategori,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "Produk":
        return cls(
            kode=data["kode"],
            nama=data["nama"],
            harga=data["harga"],
            stok=data["stok"],
            kategori=data["kategori"],
        )


class Transaksi:
    """Mencatat detail transaksi penjualan."""

    def __init__(self, items: List[Dict], total_bayar: float, uang_tunai: float):
        self.id_transaksi = str(uuid.uuid4())[:8].upper()
        self.waktu = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.items = items
        self.total_bayar = total_bayar
        self.uang_tunai = uang_tunai
        self.kembalian = uang_tunai - total_bayar

    def to_dict(self) -> Dict:
        return {
            "id_transaksi": self.id_transaksi,
            "waktu": self.waktu,
            "items": self.items,
            "total_bayar": self.total_bayar,
            "uang_tunai": self.uang_tunai,
            "kembalian": self.kembalian,
        }


class SistemToko:
    """Mengelola inventaris produk, penyimpanan data, dan proses kasir."""

    def __init__(self, file_db: str = "database_toko.json"):
        self.file_db = file_db
        self.inventaris: Dict[str, Produk] = {}
        self.riwayat_transaksi: List[Dict] = []
        self.muat_data()

    def muat_data(self) -> None:
        if not os.path.exists(self.file_db):
            self._inisialisasi_data_awal()
            return
        try:
            with open(self.file_db, "r", encoding="utf-8") as f:
                data = json.load(f)
                for kode, p_data in data.get("inventaris", {}).items():
                    self.inventaris[kode] = Produk.from_dict(p_data)
                self.riwayat_transaksi = data.get("transaksi", [])
        except (json.JSONDecodeError, KeyError):
            print("[PERINGATAN] File database rusak. Membuat database baru...")
            self._inisialisasi_data_awal()

    def _inisialisasi_data_awal(self) -> None:
        contoh_produk = [
            Produk("BRG01", "Kopi Arabika 250g", 65000, 20, "Minuman"),
            Produk("BRG02", "Teh Hijau Celup", 22000, 35, "Minuman"),
            Produk("BRG03", "Roti Gandum Utuh", 18500, 15, "Makanan"),
            Produk("BRG04", "Susu UHT Full Cream 1L", 21000, 25, "Minuman"),
            Produk("BRG05", "Selai Kacang Organik", 34000, 12, "Makanan"),
        ]
        for produk in contoh_produk:
            self.inventaris[produk.kode] = produk
        self.simpan_data()

    def simpan_data(self) -> None:
        data_simpan = {
            "inventaris": {k: v.to_dict() for k, v in self.inventaris.items()},
            "transaksi": self.riwayat_transaksi,
        }
        with open(self.file_db, "w", encoding="utf-8") as f:
            json.dump(data_simpan, f, indent=4)

    def tambah_atau_update_produk(self, kode: str, nama: str, harga: float, stok: int, kategori: str) -> None:
        kode = kode.upper()
        if kode in self.inventaris:
            self.inventaris[kode].stok += stok
            self.inventaris[kode].harga = harga
            print(f"[SUKSES] Stok '{nama}' diperbarui menjadi {self.inventaris[kode].stok}.")
        else:
            self.inventaris[kode] = Produk(kode, nama, harga, stok, kategori)
            print(f"[SUKSES] Produk baru '{nama}' berhasil ditambahkan.")
        self.simpan_data()

    def hapus_produk(self, kode: str) -> bool:
        kode = kode.upper()
        if kode in self.inventaris:
            nama = self.inventaris[kode].nama
            del self.inventaris[kode]
            self.simpan_data()
            print(f"[SUKSES] Produk '{nama}' telah dihapus.")
            return True
        print("[ERROR] Kode produk tidak ditemukan.")
        return False

    def tampilkan_inventaris(self) -> None:
        print("\n" + "=" * 72)
        print(f"{'KODE':<8} | {'NAMA PRODUK':<25} | {'KATEGORI':<12} | {'HARGA':>10} | {'STOK':>5}")
        print("-" * 72)
        if not self.inventaris:
            print("Inventaris masih kosong.")
        else:
            for p in sorted(self.inventaris.values(), key=lambda x: x.kode):
                print(f"{p.kode:<8} | {p.nama:<25} | {p.kategori:<12} | Rp{p.harga:>8,.0f} | {p.stok:>5}")
        print("=" * 72 + "\n")

    def proses_kasir(self) -> None:
        keranjang: List[Dict] = []
        while True:
            self.tampilkan_inventaris()
            kode = input("Masukkan KODE barang (atau ketik 'SELESAI' untuk bayar): ").strip().upper()
            if kode == "SELESAI":
                break
            if kode not in self.inventaris:
                print("[ERROR] Kode barang tidak valid!")
                continue
            produk = self.inventaris[kode]
            if produk.stok <= 0:
                print(f"[ERROR] Stok {produk.nama} habis!")
                continue
            try:
                qty = int(input(f"Jumlah beli '{produk.nama}' (Stok: {produk.stok}): "))
                if qty <= 0 or qty > produk.stok:
                    print("[ERROR] Jumlah tidak valid atau melebihi stok.")
                    continue
            except ValueError:
                print("[ERROR] Masukkan angka yang valid.")
                continue

            subtotal = produk.harga * qty
            keranjang.append({"kode": produk.kode, "nama": produk.nama, "harga": produk.harga, "qty": qty, "subtotal": subtotal})
            produk.stok -= qty
            print(f"-> Ditambahkan: {produk.nama} x{qty} = Rp{subtotal:,.0f}")

        if not keranjang:
            print("[INFO] Transaksi dibatalkan karena keranjang kosong.")
            return

        total = sum(item["subtotal"] for item in keranjang)
        print(f"\nTOTAL BELANJA: Rp{total:,.0f}")
        while True:
            try:
                tunai = float(input("Masukkan uang tunai pembayaran: Rp"))
                if tunai < total:
                    print(f"[ERROR] Uang kurang Rp{total - tunai:,.0f}!")
                    continue
                break
            except ValueError:
                print("[ERROR] Nominal tidak valid.")

        transaksi_baru = Transaksi(keranjang, total, tunai)
        self.riwayat_transaksi.append(transaksi_baru.to_dict())
        self.simpan_data()
        self.cetak_struk(transaksi_baru)

    def cetak_struk(self, trx: Transaksi) -> None:
        print("\n" + "*" * 42)
        print("           STRUK PEMBAYARAN TOKO          ")
        print("*" * 42)
        print(f"ID Transaksi : {trx.id_transaksi}")
        print(f"Waktu        : {trx.waktu}")
        print("-" * 42)
        for item in trx.items:
            print(f"{item['nama']} ({item['qty']}x)")
            print(f"   @Rp{item['harga']:,.0f} -> Rp{item['subtotal']:,.0f}")
        print("-" * 42)
        print(f"TOTAL        : Rp{trx.total_bayar:,.0f}")
        print(f"TUNAI        : Rp{trx.uang_tunai:,.0f}")
        print(f"KEMBALIAN    : Rp{trx.kembalian:,.0f}")
        print("*" * 42)
        print("      TERIMA KASIH TELAH BERBELANJA!      \n")


def jalankan_aplikasi() -> None:
    sistem = SistemToko()
    while True:
        print("=== MENU UTAMA SISTEM TOKO ===")
        print("1. Lihat Daftar Inventaris")
        print("2. Transaksi Kasir Baru")
        print("3. Tambah / Update Stok Produk")
        print("4. Hapus Produk")
        print("5. Laporan Total Pendapatan")
        print("6. Keluar")
        pilihan = input("Pilih menu (1-6): ").strip()

        if pilihan == "1":
            sistem.tampilkan_inventaris()
        elif pilihan == "2":
            sistem.proses_kasir()
        elif pilihan == "3":
            kode = input("Kode Produk (misal BRG06): ").strip()
            nama = input("Nama Produk: ").strip()
            kategori = input("Kategori: ").strip()
            try:
                harga = float(input("Harga Satuan: "))
                stok = int(input("Jumlah Stok Masuk: "))
                sistem.tambah_atau_update_produk(kode, nama, harga, stok, kategori)
            except ValueError:
                print("[ERROR] Harga dan stok harus berupa angka.")
        elif pilihan == "4":
            kode = input("Masukkan Kode Produk yang akan dihapus: ").strip()
            sistem.hapus_produk(kode)
        elif pilihan == "5":
            total_omzet = sum(t["total_bayar"] for t in sistem.riwayat_transaksi)
            print(f"\n[LAPORAN] Total Transaksi: {len(sistem.riwayat_transaksi)} | Total Omzet: Rp{total_omzet:,.0f}\n")
        elif pilihan == "6":
            print("Menyimpan data dan keluar dari program. Sampai jumpa!")
            break
        else:
            print("[ERROR] Pilihan tidak tersedia.\n")


if __name__ == "__main__":
    jalankan_aplikasi()
