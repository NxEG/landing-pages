# صفحات البيع — Products & services landing pages

مجلد صفحات هبوط احترافية لكل منتج وخدمة، كل صفحة بنسختين عربي وإنجليزي
(عرضا اليوم الوطني بالعربي فقط). المنشور: https://nxeg.github.io/landing-pages/

## الأسعار
كل الأسعار في ملف واحد: `catalog.json`.
- `usd` = السعر الإنجليزي، `sar` = السعر العربي.
- `anchor_*` = السعر المشطوب، `note_*` = السطر تحت السعر.
- لتغيير سعر: عدّل الرقم في `catalog.json` ثم `python3 build.py` ثم انشر.

## البناء
    python3 build.py          # يبني docs/ من catalog.json + content/
    # النشر: push لمجلد docs على main (GitHub Pages يخدم docs/)

## البنية
- `content/*.py` — نصوص كل صفحة (عربي/إنجليزي) في قاموس `PAGES`.
- `build.py` — يبني HTML، ويدرج زر PayPal بالمبلغ والعملة حسب لغة الصفحة.
- `docs/` — الموقع المنشور.
- `docs/p/<slug>/` صفحة عربية، `docs/p/<slug>/en/` إنجليزية، `docs/o/<slug>/` عروض.

## الدفع
PayPal إلى sales700m@gmail.com. صفحة الشكر: /thank-you/.
ملاحظة: PayPal لا يدعم الدفع بالريال السعودي، فالصفحة العربية تعرض السعر بالريال
ويُحصَّل المبلغ بالدولار عبر PayPal بما يعادله (مذكور تحت الزر).
