# V1.1 · Dört yoklamayla rakam görevlerini ayırma

[Sürüm dizini](../) · [Deney kodu](FPR_deney_v1_1.py) · [Ölçümler](FPR_sonuclar_v1_1.csv) · [Sonraki deney](../v1.2/)

Split Digits görüntülerini 0–1, 2–3, 4–5, 6–7 ve 8–9 olarak beş göreve ayırdık. Görüntünün tamamında ve dört bölgesinde aynı matematiksel işlemleri uyguladık. Temiz görüntülerde tek ortalamayla %22,78, dört tepkiyle %25,74, bölgesel profille %41,74 doğru yönlendirme elde ettik.

Depo kökünden çalıştırıldığında bu sürümün sonuç dosyası yeniden yazılır.

~~~bash
python -B experiments/fpr/v1.1/FPR_deney_v1_1.py
~~~
