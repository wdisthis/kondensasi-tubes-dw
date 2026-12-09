def kalkulator():
    print("=== Kalkulator Sederhana ===")
    print("Pilih operasi: +, -, *, /")

    try:
        angka1 = float(input("Masukkan angka pertama: "))
        operator = input("Masukkan operator (+, -, *, /): ").strip()
        angka2 = float(input("Masukkan angka kedua: "))

        if operator == "+":
            hasil = angka1 + angka2
        elif operator == "-":
            hasil = angka1 - angka2
        elif operator == "*":
            hasil = angka1 * angka2
        elif operator == "/":
            if angka2 == 0:
                print("Error: Tidak bisa membagi dengan nol.")
                return
            hasil = angka1 / angka2
        else:
            print("Operator tidak valid.")
            return

        print(f"Hasil: {angka1} {operator} {angka2} = {hasil}")
    except ValueError:
        print("Input harus berupa angka.")

if __name__ == "__main__":
    kalkulator()
