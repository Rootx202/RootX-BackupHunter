# دليل التثبيت

## متطلبات النظام

- Python 3.8 أو أعلى
- مدير الحزم pip
- 2GB ذاكرة RAM كحد أدنى
- اتصال بالإنترنت

## طرق التثبيت

### الطريقة 1: pip (موصى بها)

```bash
pip install rootx-backup-hunter
```

### الطريقة 2: من المصدر

```bash
git clone https://github.com/Rootx202/RootX-BackupHunter.git
cd RootX-BackupHunter
pip install -e .
```

### الطريقة 3: Docker

```bash
docker pull rootx/backup-hunter:latest
```

## التحقق من التثبيت

```bash
backup-hunter --version
```

## حل المشاكل

### خطأ في الصلاحيات

```bash
pip install --user rootx-backup-hunter
```

### الوحدة غير موجودة

```bash
pip install --upgrade pip
pip install -r requirements.txt
```
