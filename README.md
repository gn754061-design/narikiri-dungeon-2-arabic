![Banner](screenshots/repo_banner.png)

# Tales of the World: Narikiri Dungeon 2 — التعريب العربي (GBA)

[![Status](https://img.shields.io/badge/Status-Complete-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/Platform-GBA-informational.svg)]()
[![Language: Arabic](https://img.shields.io/badge/Language-Arabic%20%D8%A7%D9%84%D8%B9%D8%B1%D8%A8%D9%8A%D8%A9-gold.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

مشروع تعريب عربي للعبة **Tales of the World: Narikiri Dungeon 2** على Game Boy Advance،
مبني من الروم الياباني النظيف (`AGB-AN9J-JPN`) مع خط **Golden Sun البكسلي (Rooyin 1:1)** بالأشكال العربية الأربعة الكاملة (131 شكلاً) ومحرك VWF مزدوج (حوار `16×16 1bpp` + قوائم `8×8 4bpp`).

---

## لقطات حية من المحاكي (mGBA)

| حوار آدا (1) | حوار آدا (2) | حوار آدا (اسم متباعد) |
|---|---|---|
| ![آدا 1](screenshots/verified_v3_1.png) | ![آدا 2](screenshots/verified_v3_2.png) | ![آدا 3](screenshots/verified_final_scene3.png) |

### ورقة الخط العربي البكسلي (Rooyin 1:1 — 131 شكلاً)
![ورقة الخط](screenshots/arabic_font_preview.png)

---

## حالة المشروع

- **المحرك والخط:** ✅ مكتمل ومُتحقَّق منه بالكامل (131 شكلاً عربياً، تباعد حروف مضبوط، محاذاة خط أساس موحدة، تعطيل الـ English Kerning، تباعد خاص للافتة `آ د ا`، والتفاف أسطر RTL).
- **التغطية النصية:** ✅ **مكتملة 100% — 6,822 سطراً عربياً** (`injected=6822 skipped=0`، صفر أخطاء UTF-8، صفر عدم تطابق في أكواد التحكم).

---

## تطبيق الباتش (BPS)

طبّق الملف [`patch/narikiri_dungeon_2_ar.bps`](patch/narikiri_dungeon_2_ar.bps) باستخدام **Flips** (Floating IPS) على نسخة نظيفة من الروم الياباني الأصلي:

### بصمة الروم الأساسي المطلوب
| الحقل | القيمة |
|---|---|
| الاسم | `Tales of the World - Narikiri Dungeon 2 (Japan).gba` (`AGB-AN9J-JPN`) |
| الحجم | `8,388,608` بايت |
| SHA1 | `2FEB4CFF9485C68758C1FAC847C6EB907E747A01` |
| MD5 | `1933352FDCC12B8BDB603EE7ED8F9027` |
| CRC32 | `231B9FCA` |

### بصمة الروم الناتج (مُتحقَّق منها داخل Docker)
| الحقل | القيمة |
|---|---|
| الحجم | `8,659,072` بايت |
| SHA256 | `8feaf1d50e8caf5235a73d3fcb0eefe5a69f3c22dd929a0879a90b2ed18f535a` |

---

## بنية المستودع

- `patch/` — باتش BPS النهائي (`narikiri_dungeon_2_ar.bps`).
- `text/` — ملف الترجمة العربية (`arabic.tsv`, UTF-8).
- `tools/` — أدوات الكودك وبناء الخط وحقن النصوص وتوليد الباتش.
- `docker/` — سكربتات التحقق الآلي داخل حاوية `kilo-sandbox`.
- `docs/` — المعجم (`GLOSSARY.md`)، البصمات (`HASHES.txt`)، والتقارير.
- `screenshots/` — لقطات الفحص البصري ومعاينة الخط.
- `TRANSLATION_HANDOFF.md` و`HANDOFF.md` — دليلا استكمال الترجمة والبنية التقنية.

---

## ملاحظة قانونية

**لا يحتوي هذا المستودع على أي ROM أو BIOS أو أدوات أو باتشات طرف ثالث.** يتم توزيع الباتش الأصلي (`BPS`) وأدوات التعريب والترجمة العربية فقط.
