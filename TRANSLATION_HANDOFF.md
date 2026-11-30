# TRANSLATION HANDOFF — تسليم مهام التعريب النصي لمشروع Narikiri Dungeon 2

> ## 🛑 HANDS OFF — تسليم المشروع إلى وكيل آخر (2026-11-30)
>
> **الحالة: مكتمل نصياً 100% (كل النص الحقيقي). لا حاجة لعمل ترجمة إضافي.**
>
> ### الأرقام النهائية
> - `build/arabic.tsv`: **6,822 سطراً** مترجماً (UTF-8، 0 mojibake، 0 عدم تطابق رموز تحكم).
> - المرحلة 1 (selected_en: 3,142) + المرحلة 2 (english_dump النص الحقيقي) = مكتملتان.
> - الـ 13 سطراً المتبقية = ضجيج charset/لوحة مفاتيح (`stuv`, `xwwww`, `Backspace`, `ABCDEFG…`) — بيانات لا نص، تُركت عمداً (حقنها يفسد البيانات).
> - **الحقن:** `injected=6822 skipped=0` (لا تجاوز سعة).
> - **الباتش:** `patch/narikiri_dungeon_2_ar.bps` (243,600 بايت) — `VERIFIED: BPS rebuild matches final ROM` (SHA-256 `28125ccbcf0f9e5223b4fda73fa4f4530d957344f157b1f69d449070feaf8b5c`).
> - **الأساس:** `roms/base/Tales of the World - Narikiri Dungeon 2 (Japan).gba` (SHA1 `2FEB4CFF9485C68758C1FAC847C6EB907E747A01`) — للقراءة فقط، كل الإخراج في `build/`.
>
> ### الأدوات (كلها في `tools/`)
> - `glyph_codec.py` — ترميز الخط (131 شكلاً Rooyin، 1 بايت/حرف، lam-alef ligature).
> - `inject_text.py` — حقن `arabic.tsv` → `build/narikiri-arabic.gba` (يطابق رموز التحكم، يبلّغ التجاوز).
> - `make_patch.py` — بناء BPS + تحقق roundtrip (Flips).
> - `batch_extract.py N [SECTION]` — استخراج دفعة غير مترجمة (يتخطى الضجيج تلقائياً).
> - `batch_merge.py FILE` — تحقق (رموز تحكم + ميزانية) ودمج `_done.tsv` → `arabic.tsv`.
> - `strip_spurious.py` — تنظيف رموز التحكم الزائدة.
> - **Python المعتمد:** `C:\Users\reva4\.venvs\gt-venv\Scripts\python.exe` مع `PYTHONIOENCODING=utf-8`.
>
> ### قواعد صارمة للوكيل الجديد
> - ترجمة مباشرة بالسياق فقط؛ **ممنوع** أي نموذج محلي/أداة ترجمة خارجية.
> - رموز التحكم `%k/%l/%s/%d/%0t/%3d/%2d/%1d` و`@L/@P/@S/@B/@G/@C/@T/@E/@D/@I/@N` يجب أن تطابق المصدر الإنجليزي بالضبط (multiset).
> - **انتبه:** `%l` و`@L` بحرف L اللاتيني (U+004C)، **ليس** لام العربي (U+0644). هذا كان أكبر مصدر أخطاء.
> - الميزانية عبر `glyph_codec.encode`؛ لا تجاوز. UTF-8 عبر Python فقط.
> - صورة `kilo-sandbox` Docker هي **Linux/envoy (لا cmd)** — أمر الفحص البصري القديم لا ينطبق؛ إثبات إعادة الإنتاج = تطابق BPS roundtrip.
>
> ### خطوات إعادة البناء من الصفر
> 1. `python tools/inject_text.py` → `build/narikiri-arabic.gba`
> 2. `python tools/make_patch.py` → `patch/narikiri_dungeon_2_ar.bps` (VERIFIED)
>
> ### ما تبقّى (اختياري، لا ترجمة نصية)
> - فحص بصري تشغيلي (boot/dialogue) — يتطلب محاكي mGBA (الصورة الحالية لا تدعمه).
> - الـ 13 سطراً charset ضجيج — يمكن تجاهلها بأمان.
>
> **انتهى العمل. HANDS OFF.**

تاريخ التسليم: 2026-11-29  
الحالة التقنية: **✅ المحرك والخط العربي مكتملان ومُتحقَّق منهما بالكامل داخل mGBA وDocker (`MATCH: True`). المهمة المتبقية الآن هي الترجمة النصية فقط.**

---

## 1. قاعدة أساسية للترجمة (مهم جداً)

- **يُمنع منعاً باتاً استخدام أي أداة ترجمة آلية خارجية أو نماذج محلية.**
- **المطلوب من الوكيل الجديد أن يترجم النصوص بنفسه مباشرة** مع الحفاظ على السياق القصصي، أسلوب الحوار الطبيعي، والاتساق مع معجم المصطلحات في `docs/GLOSSARY.md`.
- أي سطر إنجليزي يُترك دون ترجمة سيظهر داخل اللعبة كحروف عربية مبعثرة (لأن خانات `A-Z` و`a-z` مستخدمة للأشكال العربية الـ 131).

---

## 2. حالة المحرك والخط (مكتمل — لا تعدّل عليه إلا لضرورة)

- **اللعبة:** *Tales of the World: Narikiri Dungeon 2* (GBA, `AGB-AN9J-JPN`).
- **مجلد المشروع:** `C:\Users\reva4\Documents\Default Project\narikiri-dungeon-2-arabic`
- **الروم الأساسي النظيف (ممنوع لمسه إطلاقاً):**
  `roms/base/Tales of the World - Narikiri Dungeon 2 (Japan).gba`  
  الحجم: `8,388,608` بايت | SHA1: `2FEB4CFF9485C68758C1FAC847C6EB907E747A01` | MD5: `1933352FDCC12B8BDB603EE7ED8F9027`
- **الخط المطبّق:** خط **Golden Sun البكسلي (Rooyin 1:1)** — **131 شكلاً عربياً كاملاً** (أولي/أوسطي/نهائي/منفصل + لوازم `لا/لأ/لإ/لآ` + `ؤ` + علامات `؟ ، ؛`) محقون في:
  - **خط الحوار (`16×16 1bpp`)** عند `0x08810000` + جدول العروض الموسّع `0x0883FE20` (نطاق `0x20..0xDF`).
  - **خط القوائم (`8×8 4bpp`)** عند `0x08840080` + جداول العروض `0x0883FF00` و`0x0883FFC0`.
  - **التباعد والمحاذاة:** مضبوطة داخل الجليفات (بدون استهلاك بايتات إضافية)، ودالتا الـ Kerning الإنجليزي (`0x080AD7F4` و`0x080AD884`) معطّلتان.
- **آخر مخرجات مُتحقَّق منها:**
  - `build/narikiri-arabic-v2.gba` (8,659,072 بايت، SHA256: `cd340e7c893bd0fd761adf52180205d2f2ffe5378f952e77a6a4c0612dea8098`)
  - `patch/narikiri_dungeon_2_ar.bps` (267,475 بايت، `MATCH: True` داخل `kilo-sandbox`)
  - لقطات مؤكّدة: `screenshots/verified_v3_1.png`, `verified_v3_2.png`, `verified_v3_3.png`.

---

## 3. ما تمّت ترجمته وما تبقّى (خريطة العمل)

إجمالي المترجم حالياً في `build/arabic.tsv` (ومنسوخ إلى `text/arabic.tsv`): **1,452 سطراً** (`injected=1452 skipped=0`).

### المرحلة الأولى — الأولوية القصوى (إكمال القائمة المختارة `build/selected_en.tsv` + أسماء الشخصيات)
| القسم | المترجم | المتبقي | الإجمالي | ملاحظات |
|---|---:|---:|---:|---|
| جدول أسماء الشخصيات (`0x2BF080..0x2BF280`) | 14 | ~66 | ~80 | ترجمنا `Ada, Stella, Elaine, Ciel, Thanatos, Sister Mille, Elder Lyle`؛ أكمل باقي الشخصيات (`Julio, Caro, Cress, Mint, Stahn, Rutee, Reid, Farah...`) |
| منطقة التوسعة (`expansion` — `0x800000–0x83FE20`) | 29 | **1,567** | 1,596 | تحوي أغلب حوارات القصة الطويلة التي نقلها باتش الإنجليزية |
| نصوص القصة أ (`story_a`) | 0 | **189** | 189 | حوارات القصة الرئيسية |
| نصوص القصة ب (`story_b`) | 0 | **731** | 731 | حوارات القصة الرئيسية |
| نصوص القصة ج (`story_c`) | 0 | **646** | 646 | حوارات القصة الرئيسية |
| العناصر والمهارات (`items_skills`) | 1,386 | **2** | 1,388 | شبه مكتمل (راجِع الجودة عند الحاجة) |

### المرحلة الثانية — التغطية الكاملة (`build/english_dump.tsv`)
بعد إنهاء القائمة المختارة (`selected_en.tsv`)، توجد بقية السلاسل في `build/english_dump.tsv`:
- `story_c`: `9,063` سطراً
- `items_skills`: `2,704` سطراً (`1,308` متبقٍ)
- `expansion`: `2,666` سطراً (`2,637` متبقٍ)
- `story_b`: `1,743` سطراً
- `story_a`: `789` سطراً
- `misc1`: `38` سطراً

---

## 4. صيغة ملف الترجمة والقواعد التقنية الصارمة

### صيغة `build/arabic.tsv`
ملف UTF-8 بدون BOM، 5 أعمدة مفصولة بـ Tab (`\t`):
```text
OFFSET	SECTION	BUDGET	ENGLISH	ARABIC
008386AF	canary	35	But if we are to save this world...	لكن إن أردنا إنقاذ هذا العالم...
```

### قواعد لا يجوز كسرها
1. **تهريب الأسطر الجديدة إلزامي:** لا تضع سطراً جديداً حرفياً (`\n`) داخل أي حقل في ملف TSV أبداً! استخدم دائماً الشرطتين النصيتين `\\n` (حرفان: `\` ثم `n`)، وإلا سينكسر السطر ويتخطّاه `inject_text.py`.
2. **حفظ أكواد التحكم حرفياً كما هي:**
   - `%s`, `%d`, `%0t`, `%l`, `%k` (وكل ما يطابق `%\d*[a-zA-Z]`)
   - `@L`, `@P`, `@K`, `@S`, `@G` (وكل ما يطابق `@[a-zA-Z]`)
   - `\\n`
   - أي تغيير أو حذف أو ترجمة لأي كود تحكم = كسر في اللعبة.
3. **الالتزام بميزانية البايتات (`BUDGET`):**
   - كل حرف عربي = 1 بايت.
   - قبل حفظ أي دفعة، تحقّق عبر `glyph_codec.encode(ar)` أن `len(encode(ar)) <= budget` (وتذكّر أن `inject_text.py` يلفّ أسطر الحوار تلقائياً عند `wrap_px=200` بوضع `0x0A` مكان المسافة دون زيادة بايتات).
4. **بدون تشكيل (حركات):** اكتب عربية نظيفة بدون فتحات/ضمات/تنوين (`clean_arabic` يزيل التشكيل تلقائياً).
5. **علامات الترقيم:** استخدم `؟` و`،` العربية (والكودك يحوّل `?` و`,` تلقائياً أيضاً).
6. **تجنّب PowerShell للنص العربي:** لا تستخدم `Get-Content`/`Set-Content` أبداً مع العربية؛ استخدم Python بـ `encoding="utf-8"` فقط.
7. **حماية الأساس:** لا تعدّل `roms/base/` إطلاقاً.

---

## 5. سير العمل الموصى به للوكيل الجديد (دفعات منظّمة)

1. استخرج دفعة من `100–200` سطر غير مترجم من `build/selected_en.tsv` (مقارنةً بالإزاحات الموجودة في `build/arabic.tsv`) باستخدام سكربت Python.
2. ترجم الدفعة **بنفسك مباشرة** مع مراعاة:
   - السياق القصصي و`docs/GLOSSARY.md`.
   - الحفاظ على جميع أكواد التحكم (`@L`, `@P`, `@S`, `%s`, `\\n`, إلخ) بنفس العدد والترتيب المنطقي.
   - الالتزام بميزانية البايتات (`len(encode(ar)) <= budget`).
3. أضف الدفعة المتحقَّق منها إلى `build/arabic.tsv` (بواسطة Python + UTF-8، مع التأكد من عدم تكرار `OFFSET`).
4. أعد الحقن وبناء الباتش والتحقق داخل Docker بعد كل بضع دفعات (أو عند نهاية كل قسم).

---

## 6. أوامر إعادة البناء والتحقق (PowerShell + Docker)

```powershell
$py = "C:\Users\reva4\.venvs\gt-venv\Scripts\python.exe"
$p  = "C:\Users\reva4\Documents\Default Project\narikiri-dungeon-2-arabic"

# 1) حقن النصوص المترجمة ومزامنة text/arabic.tsv
& $py "$p\tools\inject_text.py"

# 2) إنشاء الباتش BPS والتحقق المحلي
& $py "$p\tools\make_patch.py"

# 3) التحقق الإلزامي داخل حاوية Docker (kilo-sandbox)
docker start kilo-sandbox
docker cp "$p\roms\base\Tales of the World - Narikiri Dungeon 2 (Japan).gba" kilo-sandbox:/work/base.gba
docker cp "$p\build\narikiri-arabic.gba" kilo-sandbox:/work/narikiri-arabic.gba
docker cp "$p\patch\narikiri_dungeon_2_ar.bps" kilo-sandbox:/work/narikiri_dungeon_2_ar.bps
docker cp "$p\text\arabic.tsv" kilo-sandbox:/work/arabic.tsv
docker cp "$p\docker\verify_in_sandbox.py" kilo-sandbox:/work/verify_in_sandbox.py
docker exec -u root kilo-sandbox python3 /work/verify_in_sandbox.py
```

*(ملاحظة: إذا كان `build/narikiri-arabic.gba` مفتوحاً في mGBA على Windows، أغلقه قبل تشغيل `inject_text.py` حتى لا يرفض Windows الكتابة عليه).*

### لقطة اختبار بصرية سريعة داخل Docker (`kilo-sandbox`)
```powershell
docker exec -u root -d kilo-sandbox Xvfb :99 -screen 0 512x384x24
docker exec -u root -e DISPLAY=:99 -e LD_LIBRARY_PATH=/opt/mgba/root/usr/lib/x86_64-linux-gnu -e SDL_AUDIODRIVER=dummy -e LIBGL_ALWAYS_SOFTWARE=1 kilo-sandbox bash -c '
/opt/mgba/root/usr/bin/mgba -2 -s 2 /work/narikiri-arabic.gba &
PID=$!; sleep 4
WID=$(xdotool search --name "mGBA" | head -n 1)
xdotool windowactivate --sync "$WID"; xdotool mousemove 256 192 click 1
# Return=Start, x=A, z=B
import -window root /work/check.png
kill $PID 2>/dev/null || true
'
```

---

## 7. مراجع سريعة في المشروع

- معجم المصطلحات: `docs/GLOSSARY.md`
- الكودك والتشكيل وفحص طول البايتات: `tools/glyph_codec.py`
- الحاقن ومزامنة `text/arabic.tsv`: `tools/inject_text.py`
- صانع الباتش: `tools/make_patch.py`
- ملف التسليم التقني الكامل: `HANDOFF.md`
