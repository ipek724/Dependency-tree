# Maven Dependency Extractor

### 📌 هدف:
این ابزار برای استخراج وابستگی‌های داخلی و خارجی پروژه‌های Maven طراحی شده است. خروجی‌ها شامل جزئیات کامل وابستگی‌های بین پروژه‌ها و نسخه دقیق آن‌ها است. 

---

### 📂 ساختار خروجی‌ها:

1. **`dependencies.csv`**  
   خروجی قابل استفاده در اکسل، شامل ستون‌های:
   - `project-name`
   - `artifact-id`
   - `group-id`
   - `version`
   - `dependency-project-name`
   - `dependency-artifact-id`
   - `dependency-group-id`
   - `dependency-version`

2. **`dependencies.json`**  
   ساختار JSON جهت استفاده در برنامه‌نویسی یا پردازش خودکار

3. **`dependencies.txt`**  
   نسخه ساده برای مشاهده خوانا در متن

---

### ▶️ نحوه اجرا:

1. اطمینان از نصب Python نسخه 3.9 یا بالاتر و اضافه بودن آن به PATH
2. قرار دادن فایل `extract_deps.py` در پوشه‌ای مثل `Dependency-extractor`
3. بررسی مقدار متغیر `ROOT_PATH` در اسکریپت و اطمینان از صحیح بودن مسیر سورس (مثل `C:\Source`)
4. اجرای دستورات زیر در ترمینال:

```bash
cd C:\Dependency-extractor
python extract_deps.py
```

---

### ✅ نتیجه:
بعد از اجرا، سه فایل خروجی در همان مسیر ذخیره می‌شود. پروژه‌های اصلی (مانند `core`, `ModernGateway`, `Internet_bank_responsive` و ...) به درستی شناسایی شده و وابستگی‌های هرکدام، همراه با نسخه دقیق، استخراج شده است.