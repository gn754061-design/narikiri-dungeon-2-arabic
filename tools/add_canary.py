"""Set verified Arabic translations for the full opening prologue and speaker nameplates."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "build", "arabic.tsv")

# Remove any legacy/off-by-one canary offsets before writing verified entries
BAD_OFFSETS = {"0033BDAD", "0033BDD8", "0033BE14"}

CANARY = [
    # Speaker nameplates
    ("002BF092", "Elaine", "إيلين"),
    ("002BF1FF", "Elaine", "إيلين"),
    ("002BF0D2", "Elder Lyle", "الشيخ لايل"),
    ("002BF23F", "Elder Lyle", "الشيخ لايل"),
    ("002BF0DD", "Sister Mille", "الأخت ميلي"),
    ("002BF24A", "Sister Mille", "الأخت ميلي"),
    ("002BF0F9", "Ada", "آدا"),
    ("002BF266", "Ada", "آدا"),
    ("002BF0FD", "Stella", "ستيلا"),
    ("002BF26A", "Stella", "ستيلا"),
    ("002BF104", "Ciel", "سييل"),
    ("002BF271", "Ciel", "سييل"),
    ("002BF109", "Thanatos", "ثاناتوس"),
    ("002BF276", "Thanatos", "ثاناتوس"),

    # Opening cutscene: Ada & Stella at the Great Tree (0x33BDA8..0x33C087)
    ("0033BDA8", "...", "..."),
    ("0033BDAC", "Ada. If this continues, the Great Tree will...", "آدا، إن استمر هذا ستفنى الشجرة العظيمة..."),
    ("0033BDDB", "No, the world itself will surely be destroyed!", "لا، العالم نفسه سيدمر حتما!"),
    ("0033BE0A", "...I know.", "...أعلم ذلك."),
    ("0033BE15", "These heroes have saved other worlds before.", "هؤلاء الأبطال أنقذوا عوالم أخرى من قبل."),
    ("0033BE42", "It is difficult to fathom that this is pushing the boundaries of even their skills.", "يصعب تصديق أن هذا يفوق حتى حدود مهاراتهم."),
    ("0033BE96", "Ada...", "آدا..."),
    ("0033BE9D", "We even went so far as to break the non-interference pact in order to solicit their aid.", "لقد خرقنا عهد عدم التدخل لطلب مساعدتهم."),
    ("0033BFB4", r"We need people from this world.\nPeople who truly believe in us.", r"نحتاج أناساً من هذا العالم.\nأناساً يؤمنون بنا حقاً."),
    ("0033BFF4", "Ada, there is no one like that yet.", "آدا، لا يوجد أحد كهذا بعد."),
    ("0033C018", "@LOh, if only she were still here...", "@Lآه، ليتها كانت لا تزال هنا..."),
    ("0033C03D", "...", "..."),
    ("0033C041", "@LPlease, stop.", "@Lأرجوك، توقفي."),
    ("0033C051", "@LFocusing on the past will do us little good.", "@Lالتعلق بالماضي لن يجدي نفعاً."),
    ("0033C080", "Ada...", "آدا..."),
    ("0033C087", "We are left without other options.", "لم يبق أمامنا أي خيار آخر."),

    # Opening cutscene overflow lines in 0x838673..0x838C6D
    ("00838673", "Indeed, we may owe Martel and the other Spirits an apology.", "حقاً، قد ندين لمارتيل وبقية الأرواح باعتذار."),
    ("008386AF", "But if we are to save this world...", "لكن إن أردنا إنقاذ هذا العالم..."),
    ("008386D3", r"@LFor now, we wait.@P\nWe wait for those who live life to the fullest and look toward the future...", r"@Lالآن سننتظر.@P\nننتظر من يعيشون حياتهم ويتطلعون للمستقبل..."),
    ("00838736", "Sure, seeya, Sister Mille!", "حسناً، إلى اللقاء يا أخت ميلي!"),
    ("00838751", "Don't dilly-dally along the way, and come back IMMEDIATELY after you're done!", "لا تتأخرا في الطريق، وعودا فوراً بعد الانتهاء!"),
    ("0083879F", "Aw, she got me...", "آه، كشفتني..."),
    ("008387B1", "Wow, it sure must be a pain to have to look after little kids all the time~", "كم هو متعب الاعتناء بالأطفال الصغار طوال الوقت!"),
    ("008387FD", "Shut it, Princess Flatty~!", "اصمت أيها المزعج!"),
    ("00838818", "Again with that! Hold on, just you wait!", "مجدداً! توقف، سأريك!"),
    ("00838841", "Hohoh, if they can keep up being that chipper, they'll turn out just fine...", "هوهو، ما داما بهذا النشاط فسيكونان بخير..."),
    ("0083888E", "Exactly. It makes me wish I could do the coming-of-age ceremony right now and...", "بالضبط. أتمنى لو أستطيع إقامة مراسم البلوغ الآن..."),
    ("008388DF", "Let's hurry up and get the prayers over with! I want to go and play!", "هيا نسرع وننهي الصلاة! أريد الذهاب للعب!"),
    ("00838924", "Jeez! She said NO side trips, you know!", "يا إلهي! لقد قالت لا تتأخرا في الطريق!"),
    ("0083894C", "@LWh-What the?@S Wah!", "@Lما هذا؟@S واااه!"),
    ("00838962", "@LForget the Anasui flowers... at this rate, the whole world will be in danger, right?", "@Lانس زهور أناسوي... بهذا المعدل العالم كله في خطر، أليس كذلك؟"),
    ("008389B9", "Yeah! I don't want pass up the chance to do something I could have done and then regret it later!", "أجل! لا أريد أن أندم لاحقاً لأنني لم أفعل شيئاً حين استطعت!"),
    ("00838A1B", "Thank you, Children of Hope...", "شكراً لكما يا طفلي الأمل..."),
    ("00838A3A", "Well then, let us begin...", "حسناً إذاً، فلنبدأ..."),
    ("00838A55", "@LPlease tell us your names.", "@Lأخبرانا باسميكما من فضلكما."),
    ("00838A72", "Swords of legend, awesome magic... You don't seriously think we can...", "سيوف أسطورية وسحر خارق... لا تظنين حقاً أننا نستطيع..."),
    ("00838AB9", "Will we really be able to handle it...?", "هل سنتمكن حقاً من تحمل ذلك...؟"),
    ("00838AE1", "Rrrggh...", "غغغغ..."),
    ("00838B40", "It was not one of us...?", "ألم يكن واحداً منا...؟"),
    ("00838B59", "!!!", "!!!"),
    ("00838B5D", "Crap! Not like we have a choice... let's go wild!", "تباً! لا خيار أمامنا... هيا بنا!"),
    ("00838B8F", "Wait!", "انتظرا!"),
    ("00838B95", "Leave this one to me!", "دعا هذا لي!"),
    ("00838BAB", "Your power is to become anything simply by wearing its clothing.", "قوتكما هي التحول لأي شيء بمجرد ارتداء ملابسه."),
    ("00838BEC", "@LStart by trying on various types of clothing.", "@Lابدآ بتجربة أنواع مختلفة من الملابس."),
    ("00838C1C", "That way, you will learn which sorts of powers you find more useful than others.", "بهذه الطريقة ستعرفان أي القوى أنفع لكما من غيرها."),

    # Orphanage intro lines (0x33C30C..0x33C4B8)
    ("0033C30C", "C'mon, you two. Please, don't look so depressed.", "هيا يا صغيرين، لا تبدوا مكتئبين هكذا."),
    ("0033C33D", "Go and pray in the Temple of the Great Tree, okay?", "اذهبا وصلّيا في معبد الشجرة العظيمة، حسناً؟"),
    ("0033C370", "Hey, Sister Mille? When can we do the coming-of-age ceremony?", "يا أخت ميلي، متى سنقيم مراسم البلوغ؟"),
    ("0033C3AE", "We can't start the ceremony until the Anasui flowers have bloomed.", "لا يمكننا بدء المراسم قبل تفتح زهور أناسوي."),
    ("0033C3F1", "You know that, don't you?", "أنتما تعلمان ذلك، أليس كذلك؟"),
    ("0033C40B", "It is already blooming season, but...", "لقد حل موسم التفتح بالفعل، لكن..."),
    ("0033C431", "They're already over a month late.", "تأخرت أكثر من شهر بالفعل."),
    ("0033C454", "@LWhat should we do...", "@Lماذا عسانا نفعل..."),
    ("0033C46B", "Darn, if we could start the coming-of-age ceremony, we could be independent.", "تباً، لو أقيمت مراسم البلوغ لأصبحنا مستقلين."),
    ("0033C4B8", "If I had a nice job of my own, this orphanage could get by a bit more comfortably.", "لو كان لي عمل جيد لعاش هذا الميتم براحة أكبر."),
]

canary_offs = {off for off, _, _ in CANARY}
rows = []
for line in open(P, encoding="utf-8"):
    if not line.strip():
        continue
    r = line.rstrip("\n").split("\t", 4)
    if r[0] in BAD_OFFSETS or r[0] in canary_offs:
        continue
    rows.append(r)

for off, en, ar in CANARY:
    rows.append([off, "canary", str(len(en)), en, ar])

with open(P, "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write("\t".join(r) + "\n")
print("rows", len(rows), "canary", len(CANARY))
