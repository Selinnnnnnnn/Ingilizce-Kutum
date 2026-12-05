# Ingilizce-Kutum
Program sana İngilizce bir kelime soracak, sen Türkçesini yazacaksın. Yanlış cevapladığın kelime kutuya girecek. “Yanlışlarımı çalış” seçeneğinde o kelimeyi tekrar göreceksin. Doğru bilirsen kutudan çıkacak.
Örneğin borrow sorusuna ödünç vermek yazdığını düşün. Program sana doğru cevabın ödünç almak olduğunu gösterecek ve borrow kelimesini kaydedecek. Ertesi gün programı açtığında aynı kelimeyi tekrar çalışabileceksin.
Kodun mantığı:
- 'kelimeler' bir sözlük. İngilizce kelimeyi kullanarak kabul edilen cevaplara ulaşıyoruz. Örneğin improve için hem geliştirmek hem iyileştirmek doğru sayılıyor.
- 'if kelime not in kutu' aynı kelimeyi üç kez yanlış bilsen bile kutuya yalnızca bir kez ekliyor.
- 'kutu.copy()' tekrar turunun başındaki soru listesini kopyalıyor. Böylece doğru bildiğin kelime asıl kutudan silinirken sıradaki soru atlanmıyor.
- 'yanlislar.json' her cevaptan sonra güncelleniyor. Turun ortasında çıksan bile o ana kadarki ilerlemen kaydediliyor.
