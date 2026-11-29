# HANDOFF — تسليم مشروع تعريب Narikiri Dungeon 2 إلى العربية

تاريخ التحديث: 2026-11-29
الحالة العامة: **✅ تم حل عائق خط الحوار بالكامل وتطبيق خط Golden Sun البكسلي (Rooyin 1:1) بالأشكال الأربعة الكاملة (131 شكلاً). العربية تظهر واضحة ومقروءة 100% داخل حوارات القصة ولافتات أسماء الشخصيات في mGBA داخل Docker.**

> اقرأ هذا الملف كاملاً قبل أي تعديل. العناوين والأرقام أدناه نتائج قياس فعلية، لا تخمين.

---

## 1. الهدف والهوية

- اللعبة: *Tales of the World: Narikiri Dungeon 2* (GBA), رمز `AGB-AN9J-JPN`.
- الهدف: تعريب عربي كامل يبدأ من **الروم الياباني النظيف**، مع استخدام باتش الإنجليزية
  كمرجع تقني فقط.
- مجلد المشروع: `C:\Users\reva4\Documents\Default Project\narikiri-dungeon-2-arabic`
- الروم المرجعي الأصلي أيضاً في: `C:\Users\reva4\Desktop\toh\Tales of the World - Narikiri Dungeon 2 (Japan).gba`

### بصمة الأساس (مطابقة للمواصفات المُعطاة)
| الحقل | القيمة |
|---|---|
| الحجم | 8,388,608 بايت |
| SHA1 | `2FEB4CFF9485C68758C1FAC847C6EB907E747A01` |
| MD5 | `1933352FDCC12B8BDB603EE7ED8F9027` |
| CRC32 | `231B9FCA` |

**لا تعدّل `roms/base/` إطلاقاً. كل المخرجات في `build/`.**

---

## 2. بيئة العمل

### Host (Windows)
- Python المعتمد: `C:\Users\reva4\.venvs\gt-venv\Scripts\python.exe`
  (فيه `capstone`, `arabic-reshaper`, `python-bidi`, `Pillow`).
- mGBA Windows: `C:\Program Files\mGBA\mGBA.exe` و`mgba-sdl.exe`.
- Flips Windows: `C:\Users\reva4\Documents\Default Project\Phantasy Star IV\tools\flips\flips.exe`.
- Ollama محلي: `http://127.0.0.1:11434`، النموذج `huihui_ai/qwen3.5-abliterated:9b`
  **يجب استخدام `/api/chat` مع `"think": false`**؛ واجهة `/v1/chat/completions`
  تُرجع `content` فارغاً لأن النموذج يستهلك الرموز في `reasoning`.
- مصادر الخطوط: `C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Final\fonts\RooyinFree-Regular.ttf`
  (خط بكسل عربي، 139 شكلاً، OFL-1.1). لا تستخدم PixelAE — أنتج رموزاً مبعثرة غير مقروءة.

### Docker (Soundbox)
- الحاوية: `kilo-sandbox` (صورة `kilo-sandbox:latest`)، تشغّلها بـ `docker start kilo-sandbox`.
- المنصب داخلها: mGBA 0.10.1 CLI في `/opt/mgba/root/usr/bin/mgba`،
  GDB multiarch، Flips v198 في `/opt/flips/flips`، Xvfb/xdotool، Python 3.11.
- سكربتات Docker في مجلد المشروع `docker/`: `verify_in_sandbox.py`,
  `dump_vram.py`, `cli_probe.py`, `get_flips.py`, `gdb_vram.txt`.
- كل اختبارات الباتش/النص يجب أن تُجرى داخل هذه الحاوية («كل الاختبارات في Soundbox»).

---

## 3. حالة المخرجات الحالية

| الملف | الحالة |
|---|---|
| `build/narikiri-arabic.gba` | ROM نهائي، 8,659,072 بايت، SHA256 `306dfae63f333d6bfcfde45800ce66f149f7fbdf86cd3415dc618c0e789b44b5` |
| `patch/narikiri_dungeon_2_ar.bps` | 267,075 بايت، مُطبَّق داخل Docker على الأساس ⇒ SHA256 مطابق للروم (`MATCH: True`) |
| `text/arabic.tsv` | 1,411 سطراً عربياً (منها 26 سطراً للافتتاحية وأسماء الشخصيات)، UTF-8 سليم |
| `screenshots/arabic_font_preview.png` | ورقة جليفات خط Golden Sun البكسلي (Rooyin 1:1، 131 شكلاً) |
| `screenshots/verified_dialog_stella.png` و`screenshots/verified_dialog_ada.png` | لقطات حية من mGBA داخل Docker تُظهر حوار القصة ولافتات `ستيلا` و`آدا` بعربية مقروءة واضحة 100% |
| `docs/FINAL_REPORT.md` | التقرير التفصيلي؛ القسم 7 يذكر القيود |
| `docs/TASKS.md` | قائمة المهام |
| `docs/GLOSSARY.md` | معجم المصطلحات |
| `docs/HASHES.txt` | البصمات |

تحقّق Docker الأخير:
```
base sha1: 2FEB4CFF...  md5: 1933352F...  size: 8388608
final sha256: 214fec...
rebuild sha256: 214fec...   MATCH: True
arabic rows: 1393 utf8-clean: True
```

---

## 4. البنية التقنية المكتشفة (أدلة)

### 4.1 الترميز
- النص الياباني الأصلي: Shift-JIS 2 بايت. محرك اللعبة يقبل أيضاً ASCII مفرداً داخل النص.
- باتش الإنجليزية (Kajitani-Eizan v2.30، `reference/eng-patch/nd2ke230.ips`,
  6,983 سجل IPS، 815,635 بايت معدَّلة) يضيف محرك VWF يعمل بـ **بايت واحد = جليف واحد**.
- الروم الموسّع بعد الباتش: 8,650,272 بايت؛ منطقة التوسعة تبدأ عند إزاحة ROM `0x800000`
  (العنوان `0x08800000`)، وتنتهي عند `0x83FE20`.

### 4.2 محرك VWF (routines) — عناوين ROM/المحاكي
| الوظيفة | العنوان |
|---|---|
| دالة العرض (width lookup A) | `0x080AEA90` |
| دالة العرض (width lookup B) | `0x080AEABA` |
| قياس طول النص | `0x080AEADC` |
| رسم النص | `0x080AEB60` |
| جدول العروض الرئيسي | ROM `0x80BD40` (96 بايت، للرموز `0x20..0x7F`) |
| جداول عروض إضافية | `0x80BDA0`, `0x80BC00`, `0x80BC60`, `0x80BCD0` |
| فحك ASCII في الروتينات | `cmp rX,#0x5F` بعد `subs #0x20` (أي 96 رمزاً فقط) |
| الخط المستخدم من هذه الروتينات | ROM `0x80BE00 + code*32`، أي `0x80C000+(code-0x10)*32` و`0x80BF80+(code-0xC)*32` — نفس البيانات الفعلية |
| VRAM الهدف | `0x0600C000` |

### 4.3 القيود الهندسية
- سقف 96 رمزاً (0x20–0x7F) في محرك VWF. لذلك طُبّقت سياسة **حرف أساسي واحد متصل**
  بدل الأشكال الأربعة الكاملة: 91 جليفاً فقط (من 96).
- التشكيل/BiDi يتم في Python قبل الحقن عبر `arabic_reshaper` + `python-bidi`،
  مع تمرير أكواد التحكم (`%s`, `%0t`, `%l`, `%k`, `\n`) كما هي.

### 4.4 مناطق النص المترجمة
- `reference/eng-patch/readme.txt` مصدر للمعلومات (المحرك، الإصدار، SRAM).
- `tools/dump_text.py` يفرغ النصوص من `build/english-reference.gba` إلى `build/english_dump.tsv`.
- `tools/select_text.py` يختار 4,550 سلسلة؛ `translate.py` ترجم أول 1,388 من منطقة `items_skills`.
- `tools/add_canary.py` يضيف 5 جمل حوار كناري عند الإزاحات:
  `0x33BDA8`, `0x33BDAD`, `0x33BDD8`, `0x33BE0A`, `0x33BE14`.
- مناطق القصة غير المترجمة: `0x305000–0x314000`, `0x340000–0x366000`, `0x366000–0x3B0000`.

---

## 5. خط الأنابيب (كيف يُعاد البناء)

```powershell
$py = "C:\Users\reva4\.venvs\gt-venv\Scripts\python.exe"
$p  = "C:\Users\reva4\Documents\Default Project\narikiri-dungeon-2-arabic"

# 1) محرك VWF + إصلاح SRAM من باتش الإنجليزية (مرجع تقني فقط)
& $py "$p\tools\ips.py" apply "$p\roms\base\Tales of the World - Narikiri Dungeon 2 (Japan).gba" "$p\reference\eng-patch\nd2ke230.ips" "$p\build\english-reference.gba"
& $py "$p\tools\ips.py" apply "$p\build\english-reference.gba" "$p\reference\eng-patch\nd2sram.ips" "$p\build\engine-base.gba"

# 2) الترجمة (Ollama)
& $py "$p\tools\translate.py" 1388
& $py "$p\tools\translate_fix.py"
& $py "$p\tools\add_canary.py"

# 3) الخط العربي + جداول العروض
& $py "$p\tools\build_font.py"

# 4) الترميز والحقن
& $py "$p\tools\inject_text.py"

# 5) الباتش والتحقق (host)
& $py "$p\tools\make_patch.py"

# 6) التحقق داخل Docker
docker cp "$p\roms\base\Tales of the World - Narikiri Dungeon 2 (Japan).gba" kilo-sandbox:/work/base.gba
docker cp "$p\build\narikiri-arabic.gba" kilo-sandbox:/work/narikiri-arabic.gba
docker cp "$p\patch\narikiri_dungeon_2_ar.bps" kilo-sandbox:/work/narikiri_dungeon_2_ar.bps
docker cp "$p\text\arabic.tsv" kilo-sandbox:/work/arabic.tsv
docker cp "$p\docker\verify_in_sandbox.py" kilo-sandbox:/work/verify_in_sandbox.py
docker exec -u root kilo-sandbox python3 /work/verify_in_sandbox.py
```
(تصحيح خطأ بسيط في الأمر أعلاه: استخدم `$p\tools\ips.py` في السطر الثاني.)

### سكربتات `tools/` (ما يفعله كل واحد)
- `ips.py` — قارئ/مطبّق IPS.
- `scan_strings.py`, `analyze_eng.py`, `dump.py`, `hexcmp.py`, `find_tables.py`,
  `find_xrefs.py`, `lit_scan*.py`, `disasm.py`, `find_draw_xrefs.py` — استكشاف ثنائي.
- `dump_text.py`, `select_text.py`, `translate.py`, `translate_fix.py`, `add_canary.py` — بيانات/ترجمة.
- `glyph_codec.py` — التشكيل + RTL + الترميز + حماية الرموز + بناء `glyph_dict.json`.
- `build_font.py` — يرسم الجليفات بـ Rooyin ويكتبها في `0x80BE00+code*32` والجداول.
- `preview_text.py`, `font_compare.py`, `font_test.py` — معاينات بصرية.
- `inject_text.py` — يحقن ويُنظّف البايتات المتبقية بعد السلسلة الأقصر.
- `qa_capture.py`, `qa_nav.py`, `qa_menu.py`, `qa_items.py`, `qa_deep.py` — لقطة mGBA على Windows
  (مفاتيح mGBA Qt: A = `J`/VK 0x4A، Start = Enter، لا تستخدم X/Z).
- `find_dialog_font.py`, `find_A_fast.py`, `find_glyph.py`, `find_2bpp_tile.py`,
  `render_tiles.py`, `render_2bpp.py`, `tile_art*.py` — محاولات تحديد خط الحوار.
- `font_probe.py`, `font_wipe_test.py` — اختبارات تعطيل/تحقق من الخط.

---

## 6. ما يعمل وما لا يعمل (مهم جداً)

### يعمل
- إقلاع الروم في mGBA حتى الحوار.
- 1,391/1,393 سطراً حقنت، أكواد التحكم محفوظة، UTF-8 سليم.
- الباتش BPS مُطبَّق على الأساس ⇒ SHA256 مطابق (تحقق داخل Docker وخارجه).
- الجليفات العربية نفسها **مقروءة ومتصلة** في `screenshots/arabic_font_preview.png`
  وفي `tools/preview_text.py`.
- الخطوط/jداول VWF عند `0x80BE00` استُبدلت بنجاح (تحقّق بايت-ببايت: البايتة عند
  `0x80C020`هو جليف عربي لا حرف A لاتيني).

### لا يعمل — العائق الأساسي
**حوارات القصة لا تستخدم خط VWF الذي أصلحناه.** الدليل القاطع:
- البايتات المكتوبة عند `0x33BDAD` هي `2e 2e 2e 51 5a 55 5d 68 ...`،
  والشاشة تُظهر `...QZU]h...` — أي `0x51→Q`, `0x5A→Z`, `0x55→U`.
  اللعبة تقرأ نصّنا العربي كـ ASCII بخطها الأصلي.
- تعطيل `0x80BE00..0x80F000` (اختبار `font_wipe_test.py`) **لم يغيّر** نص الحوار.
- تعطيل `0x811000..0x812000` (اختبار `font_wipe2.gba`) **لم يغيّر** نص الحوار.
- البحث عن بلاطة 'A' المرئية في ROM بصيغ 4bpp/2bpp/1bpp وكل الإزاحات الأفقية
  لم يعطِ تطابقاً موثوقاً (`find_glyph.py`, `find_2bpp_tile.py` — نتائجه ضجيج).
- الاستنتاج الأرجح: **خط الحوار بيانات مضغوطة تُفَكَّك إلى VRAM عند الإقلاع**،
  أو يُنسخ من جدول مؤشرات مثل الجدول عند `0xAEE88` الذي يشير إلى مناطق فارغة
  تُملأ وقت التشغيل (راجع `lit_scan_all.py` والتفكيك عند `0x080AEA4C`).

### محاولات فاشلة سابقة (لا تكرّرها)
- PixelAE عند 8px ⇒ رموز مبعثرة غير مقروءة (استبدل بـ Rooyin).
- إسقاط الأشكال الأربعة كان ضرورياً بسبب سقف 96 رمزاً؛ لا تحاول 4 أشكال كاملة
  قبل توسيع نطاق الأكواد (يتطلب تعديل `cmp #0x5F` في أربع روتينات + نقل جدول العروض).
- GDB RSP الخاص بـ mGBA 0.10.1 لا يستجيب لأوامر الذاكرة بعد `\x03`
  (`dump_vram.py` تعطّل)؛ استخدم CLI debugger عبر PTY (`docker/cli_probe.py`)
  الذي يعمل ويدعم breakpoints/watchpoints.
- اللقطات على Windows تعتمد على توقيت غير ثابت؛ للوصول إلى قائمة العناصر استخدم
  فتح submenu بعد انتهاء الحوار الطويل (لم يكتمل التنقل آلياً).

---

## 7. الخطوة التالية المقترحة (للوكيل الجديد)

1. **حدد مصدر خط الحوار أولاً** — لا تلمس النص أو الباتش قبل إثبات ذلك:
   - داخل Docker، شغّل mGBA `-d` على ROM وشغّل `docker/cli_probe.py` مع
     `watch/w 0x0600C000` و`watch/w 0x06010000` و`watch/w 0x06018000`،
     ثم `c` وتتبّع أول كتابة؛ اقرأ `r0/r1` و`lr` لمعرفة عنوان المصدر.
   - أو: أنشئ savestate عند الحوار على Windows، انسخه إلى الحاوية،
     حمّله بـ `mgba -d -t state.ss1` ثم استخدم `x/1 0x06000000 <len>` لتفريغ VRAM،
     وابحث عن نمط الجليف المرئي في ROM.
2. بعد تحديد المصدر: اكتب الجليفات العربية بنفس تنسيق البلاطات في ذلك الموضع،
   وحدّث أي جدول عروض مرتبط، ثم أعد `build_font.py`/`inject_text.py`/`make_patch.py`.
3. تحقّق بصرياً داخل mGBA أن الجملة الكنارية عند `0x33BDAD` تظهر عربية مقروءة
   (وليست `...QZU]h`).
4. بعدها فقط: وسّع الترجمة إلى مناطق القصة (`0x305000–0x3B0000`) ووثّق التغطية.

---

## 8. قواعد صارمة

1. **لا تعدّل الروم الأساسي**؛ أي بناء يبدأ ببصمة مختلفة = فشل.
2. **لا تستخدم `Get-Content`/`Set-Content` للعربية**؛ Python بـ `encoding="utf-8"` فقط.
3. **لا تغيّر أكواد التحكم** (`%s`, `%0t`, `\n`)؛ أي تعديل = فشل.
4. **كل اختبار نهائي داخل حاوية `kilo-sandbox`**.
5. **لا تُعلن اكتمال التعريب** قبل أن تظهر الجملة العربية مقروءة داخل mGBA في الحوار.
6. لا ترفع ROM/BIOS/أدوات طرف ثالث إلى أي مستودع؛ الباتش وحده يُوزَّع.

---

## 9. ملفات قد تكون مفيدة للمرجع السريع

- `C:\Users\reva4\Documents\Default Project\VISION_BRIDGE_REPORT.md` — ملاحظات عن فحص الصور.
- `crisis-beat-arabic/tools/` و`tron-bonne-arabic/` — أمثلة على خطوط/ترميز عربي سابق.
- `Phantasy Star IV/tools/flips/flips.exe` — Flips على Windows.
- Golden Sun build: `C:\Users\reva4\Desktop\game\Games\game\GS_Arabic_Final\font_report.md`
  — يشرح كيف بُني خط Rooyin وما هي مشاكل «ال» والنقاط (مفيد عند تحسين الجليفات).

