# دليل الاستخدام

## الفحص الأساسي

### هدف واحد

```bash
python backup_hunter.py -u https://example.com
```

### فحص أهداف متعددة

فحص قائمة من المواقع من ملف نصي:

```bash
python backup_hunter.py -L targets.txt
```

### صيغ الإخراج المتعددة

```bash
# JSON
python backup_hunter.py -u https://example.com -o report.json

# لوحة HTML تفاعلية
python backup_hunter.py -u https://example.com -o report.html -f html

# CSV
python backup_hunter.py -u https://example.com -o report.csv -f csv
```

## الاكتشاف المتقدم

### الفحص المتكرر (Recursive)

البحث تلقائياً داخل المجلدات المكتشفة:

```bash
python backup_hunter.py -u https://example.com -r
```

### تحليل المحتوى العميق

التحقق من نوع الملفات باستخدام Magic Numbers لتقليل النتائج المزيفة:

```bash
python backup_hunter.py -u https://example.com -da
```

### استخراج الأسرار (Secrets)

استخراج مفاتيح API وكلمات المرور تلقائياً من الملفات المكتشفة:

```bash
python backup_hunter.py -u https://example.com -es
```

### لوحة تحكم حية (Dashboard)

متابعة تقدم الفحص والنتائج عبر واجهة ويب حديثة:

```bash
python backup_hunter.py -u https://example.com -db
```

## الإعدادات المتقدمة

### أداء عالي

```bash
python backup_hunter.py -u https://example.com -t 200 -T 5
```

### وضع التخفي (Stealth)

```bash
# استخدام وضع التخفي المتكامل
python backup_hunter.py -u https://example.com -sl -ra

# إعداد التخفي يدوياً
python backup_hunter.py -u https://example.com \
  -p http://127.0.0.1:8080 \
  -d 1.5 \
  -a "Mozilla/5.0 ..."
```

## وضع Bug Bounty

### تقرير HackerOne

```bash
python backup_hunter.py -u https://example.com \
  -b \
  -bp hackerone \
  -o report.md
```

## الصيانة

### تحديث قوائم الكلمات

تحديث قوائم الكلمات من المستودع الرسمي:

```bash
python backup_hunter.py -up
```

## استخدام Docker

```bash
docker run -it rootx/backup-hunter -u https://example.com
```
