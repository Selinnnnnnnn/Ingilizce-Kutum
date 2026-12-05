import json
import random
from pathlib import Path

# Her kelime için kabul edilen Türkçe cevaplar
kelimeler = {
    "borrow": ["ödünç almak"],
    "lend": ["ödünç vermek"],
    "notice": ["fark etmek"],
    "improve": ["geliştirmek", "iyileştirmek"],
    "avoid": ["kaçınmak", "sakınmak"],
    "suggest": ["önermek", "tavsiye etmek"],
}

# Kayıt dosyası, Python dosyasıyla aynı klasörde tutulur.
dosya = Path(__file__).with_name("yanlislar.json")


def kutuyu_kaydet(kutu):
    dosya.write_text(json.dumps(kutu, ensure_ascii=False), encoding="utf-8")


def tur_oyna(sorular, kutu):
    random.shuffle(sorular)
    dogru_sayisi = 0

    for kelime in sorular:
        cevap = input(f"\n'{kelime}' Türkçede ne demek? ").strip().lower()

        if cevap in kelimeler[kelime]:
            print("Doğru!")
            dogru_sayisi += 1

            if kelime in kutu:
                kutu.remove(kelime)
                print("Bu kelime yanlış kutundan çıktı.")
        else:
            print("Doğru cevap:", " / ".join(kelimeler[kelime]))

            if kelime not in kutu:
                kutu.append(kelime)
                print("Kelime yanlış kutuna eklendi.")

        kutuyu_kaydet(kutu)

    print(f"\nTur sonucu: {dogru_sayisi}/{len(sorular)} doğru.")
    print(f"Yanlış kutunda {len(kutu)} kelime var.")


def main():
    kutu = []
    if dosya.exists():
        kutu = json.loads(dosya.read_text(encoding="utf-8"))

    while True:
        print("\n--- YANLIŞ KUTUM ---")
        print("1. Kelime testi")
        print(f"2. Yanlışlarımı çalış ({len(kutu)} kelime)")
        print("3. Çıkış")

        secim = input("Seçimin: ").strip()

        if secim == "1":
            tur_oyna(list(kelimeler), kutu)
        elif secim == "2":
            if kutu:
                tur_oyna(kutu.copy(), kutu)
            else:
                print("Kutun boş. Kelime testiyle başlayabilirsin.")
        elif secim == "3":
            break
        else:
            print("Lütfen 1, 2 veya 3 gir.")


if __name__ == "__main__":
    main()
