"""İngilizce Kutum — Python ile çevrimdışı kelime pratiği."""
import gzip
import json
from http.client import HTTPException
from urllib.request import urlopen
import random
import re
from pathlib import Path
from urllib.parse import urlsplit

KLASOR = Path(__file__).resolve().parent
# Türkçe karşılıklar İngilizce Wiktionary'den, alıştırma cümleleri yapay zekadandır.
BASLANGIC = {
    "borrow": ("ödünç almak", "Can I ___ your pen? I'll give it back after class."),
    "lend": ("ödünç vermek", "Could you ___ me your pen until tomorrow?"),
    "notice": ("farkına varmak", "Did you ___ the tiny crack in the glass?"),
    "avoid": ("kaçınmak", "We left early to ___ the rush-hour traffic."),
    "suggest": ("tavsiye etmek", "Which book would you ___ to a beginner?"),
    "improve": ("iyileştirmek", "Daily practice can ___ your pronunciation."),
    "accept": ("kabul etmek", "Will you ___ my invitation to dinner?"),
    "refuse": ("reddetmek", "You can politely ___ the offer if you don't want it."),
    "compare": ("karşılaştırmak", "Let's ___ the two prices to see which is lower."),
    "choose": ("seçmek", "You may ___ one dessert from the menu."),
    "forget": ("unutmak", "Write down the password so you don't ___ it."),
    "remember": ("hatırlamak", "Do you ___ where we first met?"),
    "translate": ("çevirmek", "Can you ___ this email from English into Turkish?"),
    "repair": ("tamir etmek", "The mechanic will ___ the broken engine."),
    "measure": ("ölçmek", "Use a ruler to ___ the length of the line."),
    "weigh": ("tartmak", "Please ___ the parcel on the scales."),
    "pour": ("dökmek", "Please ___ the milk from the jug into my glass."),
    "stir": ("karıştırmak", "Use a spoon to ___ the soup in slow circles."),
    "freeze": ("donmak", "Water will ___ at zero degrees Celsius."),
    "melt": ("erimek", "The ice cubes will ___ in the hot sun."),
    "whisper": ("fısıldamak", "The baby is asleep, so please ___ instead of speaking loudly."),
    "shout": ("bağırmak", "The music was so loud I had to ___ to be heard."),
    "sew": ("dikmek", "Can you ___ this loose button back onto my coat?"),
    "swim": ("yüzmek", "Can you ___ from one side of the pool to the other?"),
    "climb": ("tırmanmak", "We used a ladder to ___ onto the roof."),
    "dig": ("kazmak", "Use this spade to ___ a hole for the tree."),
    "sweep": ("süpürmek", "Please use the broom to ___ the floor."),
    "fold": ("katlamak", "Please ___ the paper in half to make a card."),
    "peel": ("soymak", "Use a knife to ___ the orange before eating it."),
}


def oku(ad, varsayilan):
    yol = KLASOR / ad
    if yol.exists():
        try:
            veri = json.loads(yol.read_text(encoding="utf-8"))
            if ad == "karismalar.json":
                if isinstance(veri, dict) and all(type(n) is int and n > 0 for n in veri.values()):
                    return veri
            elif isinstance(varsayilan, list):
                if isinstance(veri, list) and all(isinstance(k, str) for k in veri):
                    return veri
            elif isinstance(veri, dict) and all(isinstance(v, list) and len(v) == 3
                    and all(isinstance(x, str) for x in v) for v in veri.values()):
                return veri
        except (ValueError, UnicodeError):
            pass
        from uuid import uuid4
        yedek = yol.with_name(yol.name + "." + uuid4().hex[:8] + ".bak")
        yol.rename(yedek)
        print("Bozuk kayıt yedeklendi:", yedek.name)
    return varsayilan


def kaydet(ad, veri):
    yol = KLASOR / ad
    gecici = yol.with_suffix(".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf-8")
    gecici.replace(yol)


VERI_URL = "https://kaikki.org/dictionary/downloads/tr/tr-extract.jsonl.gz"


def sozluk_oku(satirlar):
    # Türkçe Vikisözlük katkıcıları, Kaikki / Wiktextract. CC BY-SA 4.0.
    havuz = {}
    for satir in satirlar:
        kayit = json.loads(satir)
        kelime = kayit.get("word", "")
        if kayit.get("lang_code") != "en" or kayit.get("pos") != "verb":
            continue
        if not (kelime.isascii() and kelime.isalpha() and kelime.islower()):
            continue
        for duyu in kayit.get("senses", []):
            for tanim in duyu.get("glosses", []):
                for parca in re.split(r"[,;/]", tanim):
                    anlam = parca.strip(" .").lower()
                    if len(anlam.split()) <= 4 and anlam.endswith(("mak", "mek")):
                        havuz.setdefault(kelime, {})
                        havuz[kelime][anlam] = None
    # Eski kayıtlarla aynı üç alan: anlamlar, örnek cümle, kaynak.
    return {k: ["; ".join(anlamlar), "", "https://tr.wiktionary.org/wiki/" + k]
            for k, anlamlar in havuz.items()}


def sozluk_guncelle():
    print("Türkçe Vikisözlük verisi indiriliyor (yaklaşık 44 MB)...")
    try:
        with urlopen(VERI_URL, timeout=30) as yanit:
            with gzip.GzipFile(fileobj=yanit) as veri:
                havuz = sozluk_oku(veri)
        if not havuz:
            print("Uygun fiil bulunamadı.")
            return {}
        kaydet("vikisozluk.json", havuz)
        print(f"{len(havuz)} fiil çevrimdışı çalışmaya hazır.")
        return havuz
    except (OSError, EOFError, ValueError, HTTPException) as hata:
        print("Sözlük güncellenemedi:", hata)
        return {}


def kelime_ekle(kelimeler, ekler):
    kelime = input("İngilizce kelime: ").strip().lower()
    anlam = input("Türkçe karşılığı: ").strip().lower()
    if not kelime or not anlam or kelime in kelimeler:
        print("Yeni bir kelime ve Türkçe karşılığını gir.")
        return
    kaynak = input("Sözlük maddesinin bağlantısı: ").strip()
    baglanti = urlsplit(kaynak)
    if baglanti.scheme not in ("https", "http") or not baglanti.netloc:
        print("Geçerli bir sözlük bağlantısı gerekli.")
        return
    cumle = input("Bir ___ içeren İngilizce cümle (atlamak için Enter): ").strip()
    if cumle and cumle.count("___") != 1:
        print("Cümlede kelimenin yerine bir kez ___ yazmalısın.")
        return
    ekler[kelime] = [anlam, cumle, kaynak]
    kaydet("kelimelerim.json", ekler)
    print("Kelime eklendi.")


def sozlugu_hazirla(indirilen, ekler):
    baslangic = {k: [anlam, cumle, "https://en.wiktionary.org/wiki/" + k]
                 for k, (anlam, cumle) in BASLANGIC.items()}
    kelimeler = {}
    anlamlar = {}
    for kaynak in (indirilen, baslangic, ekler):
        for kelime, (metin, cumle, adres) in kaynak.items():
            karsiliklar = [a.strip() for a in re.split(r"[,;/]", metin) if a.strip()]
            if karsiliklar:
                kelimeler[kelime] = [karsiliklar[0], cumle, adres]
                anlamlar.setdefault(kelime, set()).update(a.lower() for a in karsiliklar)
    # Başlangıç sözlüğünde de bu iki karşılık birbirinin yerine kullanılabilir.
    for anlam_kumesi in anlamlar.values():
        if anlam_kumesi.intersection({"onarmak", "tamir etmek"}):
            anlam_kumesi.update({"onarmak", "tamir etmek"})
    return kelimeler, anlamlar


def soru_sor(kelime, mod, kelimeler, anlamlar):
    farkli = [k for k in kelimeler if anlamlar[k].isdisjoint(anlamlar[kelime])]
    anlam, cumle, kaynak = kelimeler[kelime]
    if mod == "1":
        soru = f"{kelime} Türkçede ne demek?"
        dogru = anlam
        adaylar = {kelimeler[k][0] for k in farkli}
    else:
        soru = cumle if mod == "3" else f"“{anlam}” hangi İngilizce kelime?"
        dogru = kelime
        adaylar = set(farkli)

    if mod == "3":
        # Cümleye birden fazla fiil uyabilir. Hedef anlamı da göster.
        soru += f" (Hedef anlam: {anlam})"
    if len(adaylar) < 3:
        print("Bu soru için yeterli farklı seçenek yok.")
        return None
    liste = random.sample(sorted(adaylar), 3) + [dogru]
    random.shuffle(liste)
    siklar = dict(zip("ABCD", liste))
    ipucu = False
    print("\n" + soru)
    while True:
        for harf, metin in siklar.items():
            print(f"{harf}) {metin}")
        secim = input("Şıkkın (? ipucu, 0 bilmiyorum): ").strip().upper()
        if secim == "?" and not ipucu:
            yanlislar = [h for h in siklar if siklar[h] != dogru]
            for harf in random.sample(yanlislar, 2):
                del siklar[harf]
            print(f"İpucu: {dogru[0]}…, {len(dogru)} karakter")
            ipucu = True
        elif secim == "0":
            print(f"{kelime} = {anlam}  ({kaynak})")
            return "Bilmiyorum", None
        elif secim in siklar:
            bildi = siklar[secim] == dogru
            print("Doğru!" if bildi else f"Doğru cevap: {dogru}")
            print("Kaynak:", kaynak)
            if bildi:
                return ("İpucuyla doğru" if ipucu else "Kendi başına doğru"), None
            secilen = siklar[secim]
            if mod == "1":
                eslesen = [k for k, veri in kelimeler.items() if veri[0] == secilen]
                if len(eslesen) == 1:
                    secilen = f"{eslesen[0]} = {secilen}"
            else:
                secilen = f"{secilen} = {kelimeler[secilen][0]}"
            return "Yanlış", f"{kelime} = {anlam}  |  Seçtiğin: {secilen}"
        else:
            print("Görünen şıklardan birini seç.")


def tur_oyna(mod, kelimeler, anlamlar, kutu, karismalar):
    sorular = list(kelimeler)
    if mod == "4":
        sorular = [k for k in kutu if k in kelimeler]
        mod = "1"
    elif mod == "3":
        sorular = [k for k in kelimeler if kelimeler[k][1]]
    if not sorular:
        print("Bu turda çalışılacak kelime yok.")
        return
    random.shuffle(sorular)
    sorular = sorular[:10]
    sayac = dict.fromkeys(("Kendi başına doğru", "İpucuyla doğru", "Yanlış", "Bilmiyorum"), 0)
    for kelime in sorular:
        sonuc = soru_sor(kelime, mod, kelimeler, anlamlar)
        if sonuc is None:
            continue
        durum, cift = sonuc
        sayac[durum] += 1
        if cift:
            karismalar[cift] = karismalar.get(cift, 0) + 1
            kaydet("karismalar.json", karismalar)
        if durum == "Kendi başına doğru":
            if kelime in kutu:
                kutu.remove(kelime)
        else:
            if kelime not in kutu:
                kutu.append(kelime)
            print("Bu kelime tekrar kutunda.")
        kaydet("yanlislar.json", kutu)
    print(f"Tur sonucu ({sum(sayac.values())} soru)")
    for durum, adet in sayac.items():
        print(f"{durum}: {adet}")



def main():
    print("İngilizce Kutum")
    ekler = oku("kelimelerim.json", {})
    indirilen = oku("vikisozluk.json", {})
    kelimeler, anlamlar = sozlugu_hazirla(indirilen, ekler)
    karismalar = oku("karismalar.json", {})
    kutu = oku("yanlislar.json", [])
    kutu = list(dict.fromkeys(k for k in kutu if k in kelimeler))
    while True:
        print(f"\n1. İngilizce → Türkçe\n2. Ters test\n3. Cümlede bul"
              f"\n4. Yanlışlarımı çalış ({len(kutu)})\n5. Kelime ekle\n6. Vikisözlük fiillerini indir / güncelle\n7. Karıştırdığım kelimeler\n0. Çıkış")
        mod = input("Seçimin: ").strip()
        if mod == "0":
            break
        if mod == "7":
            if not karismalar:
                print("Henüz karıştırılan kelime yok.")
            for cift in sorted(karismalar, key=karismalar.get, reverse=True):
                print(f"{cift}  ({karismalar[cift]} kez)")
            continue
        if mod == "6":
            yeni = sozluk_guncelle()
            if yeni:
                indirilen = yeni
                kelimeler, anlamlar = sozlugu_hazirla(indirilen, ekler)
                kutu = [k for k in kutu if k in kelimeler]
            continue
        if mod == "5":
            kelime_ekle(kelimeler, ekler)
            kelimeler, anlamlar = sozlugu_hazirla(indirilen, ekler)
            continue
        if mod not in ("1", "2", "3", "4"):
            continue
        tur_oyna(mod, kelimeler, anlamlar, kutu, karismalar)


if __name__ == "__main__":
    main()

