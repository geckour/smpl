# 線の文字のフォントの見本 (どれも暗い背景に白)
#   compare: 線端 (丸・平ら・平らで角を尖らせる) と、単純化の許容 (6%・3%・2%) を比べる → compare.png
#            (build_font.py で作った Caps-*.ttf と Tol*.ttf を使う)
#   kanji: JIS 第 1 水準の漢字 2,965 字を、標準の太さで並べる → kanji-1.png
#   overview: 3 つの太さで、英字・かな・文と Noto の字形のまま入れた字 → overview.png
#   variable: 可変フォントの太さを段階で並べる → variable.png
#   latin: 英字 (ラテン・ギリシャ・キリル。Noto Sans から): カーニングのあり・なし・記号の位置合わせのあり・なし・3 つの太さの文・
#          英字の組の全部の字 → latin.png・latin-chars.png
#          (前のフォントを渡すと、前と今を並べる見本も描く → latin-before.png)
#   vertical: 縦組み (FreeType と raqm。縦の字形に置き換わる vert は自動): 元の Noto Sans JP Thin と 3 つの太さ → vertical.png
#             (行の中心に細い線。フォントのファイル名を渡すと、そのフォントの Regular の名前の代わりに使う)
#   alphabets: 字数の少ないアルファベット (ヘブライ・アルメニア・ジョージア・チェロキー・エチオピア。12-10 から): 元の Thin と 3 つの太さの
#             字母と語 → alphabets.png・全部の字を元の字形に重ねたもの → alphabets-chars.png
#   scripts: 文字ごとのファミリー (Thai・ThaiLooped・Lao・LaoLooped・Bengali・Devanagari・Gujarati・Gurmukhi・Tamil・Telugu・Kannada・Malayalam・Oriya・Sinhala・Myanmar・Khmer・Arabic。12-10 から): 同じく、ファミリーごとのフォントで → scripts.png・scripts-chars.png
# 使い方: ~/.venvs/plabo/bin/python -I tools/specimen.py build compare|kanji|overview|variable|latin|vertical|alphabets|scripts [可変フォント|前のフォント] [--family=JP]
#   --family: 地域ごとのファミリー (JP・KR・SC・TC・HK。既定は JP。12-09 から Noto と同じ分け方) と文字ごとのファミリー (Thai など。vertical は
#             ない)。overview・variable・vertical は、その
#             ファミリーのフォント (PlaboLineDraft<地域>-*.ttf) と文で描き、JP 以外は出力の名前の末尾に -<地域> を付ける (overview-sc.png など)。
#             kanji・latin・compare・alphabets は JP のファミリーで描く
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BG, FG, LABEL = (14, 18, 32), (255, 255, 255), (140, 150, 170)
FAMILY = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--family=")), "JP")
sys.argv = [a for a in sys.argv if not a.startswith("--family=")]
base, mode = Path(sys.argv[1]), sys.argv[2]
STEM = f"PlaboLineDraft{FAMILY}"  # フォントのファイル名の頭
JP_STEM = "PlaboLineDraftJP"
SUFFIX = "" if FAMILY == "JP" else f"-{FAMILY.lower()}"  # 出力の名前の末尾
# ファミリーごとの文 (overview)。英字の行のあとに並べる
FAMILY_TEXT = {
    "JP": ["".join(chr(c) for c in range(0x3041, 0x3097)), "".join(chr(c) for c in range(0x30A1, 0x30FB)),
           "研究所の植物に水をやり、花が咲いたら種を採る。【お知らせ】★新しい鉢が届きました ※数量限定"],
    "KR": ["다람쥐 헌 쳇바퀴에 타고파 키스의 고유조건은 입술끼리 만나야 하고 특별한 기술은 필요치 않다 값 닭 않 옅 왜 홯 훈민정음",
           "모든 국민은 인간으로서의 존엄과 가치를 가지며, 행복을 추구할 권리를 가진다。 大韓民國 社會 福祉 神話 道路 進步 尊敬 情報"],
    "SC": ["这个周末我们去图书馆看书，写一篇关于语言和文化的文章。", "“你好！”他说：“今天天气很好，我们一起去公园吧？” 骨直令门说这过边银钱鸟龙马车"],
    "TC": ["這個週末我們去圖書館看書，寫一篇關於語言和文化的文章。", "「你好！」他說：「今天天氣很好，我們一起去公園吧？」 骨直令門說這過邊銀錢鳥龍馬車"],
    "HK": ["今個週末我哋去圖書館睇書，寫一篇關於語言同文化嘅文章。", "「你好！」佢話：「今日天氣好好，我哋一齊去公園啦！」 骨直令門說這過邊銀錢鳥龍馬車"],
}
# 文字ごとのファミリー (12-10 から)。文は私が選んだもの: タイは 44 の子音を全部使う詩の初めの 4 行と、記号の付き方が変わる語 (ญ ฐ の下の部分が
# 取れる・ป ฝ ฟ の横で声調記号が左へ寄る など)。ラオは子音の並び・記号・地名とあいさつ。ベンガルは国歌の 1 行目・世界人権宣言の第 1 条の初め・
# 結合子音・母音と数字 (元のフォントにコンマがないので、コンマは入れない)。デーヴァナーガリー (ヒンディー語) は世界人権宣言の第 1 条の初め・
# あいさつと語・結合子音・母音と数字。グジャラート (グジャラート語) は世界人権宣言の第 1 条の初めのつもりの文 (原文とは照らし合わせていない。元のフォントに
# ピリオドがないので、ピリオドは入れない)・あいさつと地名・結合子音・母音と数字。グルムキー (パンジャーブ語) は世界人権宣言の第 1 条の初めのつもりの文
# (原文とは照らし合わせていない)・あいさつと語・結合子音と記号・母音と数字・☬。タミルは世界人権宣言の第 1 条の初めのつもりの文 (原文とは照らし合わせていない)・
# あいさつと地名・母音記号の付いた形・結合子音と母音・数字 (字の幅が広いので、見本の絵からはみ出さないよう短い行に分けた)。テルグも世界人権宣言の第 1 条の
# 初めのつもりの文 (原文とは照らし合わせていない)・あいさつと語と地名・母音記号の付いた形・結合子音と点のある字の対 (ట ఠ・ద థ)・母音と数字 (12-11 から)。カンナダも同じ
# 形 (世界人権宣言の第 1 条の初めのつもりの文は原文と照らし合わせていない。点のある字の対は ಪ ಫ・ಬ ಭ・ದ ಧ。12-11 から)。マラヤーラムは
# 世界人権宣言の第 1 条の初めのつもりの文 (原文とは照らし合わせていない)・あいさつと語と地名・母音記号の付いた形・結合子音とチッル・母音・数字と分数
# (字の幅が広いので 6 行に分けた。12-11 から)。オリヤーは世界人権宣言の第 1 条の初めのつもりの文 (原文とは照らし合わせていない)・あいさつと語と地名・
# 母音記号の付いた形・結合子音とヌクタの付いた字の対 (ଡ ଡ଼・ଢ ଢ଼)・母音と数字 (12-11 から)。
# シンハラは世界人権宣言の第 1 条の初めのつもりの文 (原文とは照らし合わせていない)・あいさつと語と地名・母音記号の付いた形・ZWJ で作る結合子音・
# 母音と数字 (字の幅が広いので 6 行に分けた。12-11 から)。ミャンマーは世界人権宣言の第 1 条の初めのつもりの文 (原文とは照らし合わせていない)・
# あいさつと語と地名・母音記号の付いた形・脇に付く記号と重ねる子音・母音と数字・シャン語の子音 (12-11 から)。クメールは世界人権宣言の第 1 条の
# 初めのつもりの文 (原文とは照らし合わせていない)・あいさつと語と地名・母音記号の付いた形・下に付く形とレジスターの記号・母音と数字 (12-11 から)。アラビアは世界人権宣言の
# 第 1 条の初めの文 (原文とは照らし合わせていない)・あいさつと語と地名・語頭・語中・語尾の形とラーム・アリフ・ハラカートとペルシャ語・ウルドゥー語の字・
# 数字と数字の記号 (12-11 から)。
# 英字の記号の組 (“ ” – … × など) も並べる
THAI_TEXT = ["เป็นมนุษย์สุดประเสริฐเลิศคุณค่า กว่าบรรดาฝูงสัตว์เดรัจฉาน", "จงฝ่าฟันพัฒนาวิชาการ อย่าล้างผลาญฤๅเข่นฆ่าบีฑาใคร",
             "ญุ ฐู ปั้น ฝั่ง ฟ้า น้ำ กำ ป่ ป้ ป๊ ป๋ สวัสดี ๑๒๓๔๕ ฿100 ◌ั ◌ิ ◌ุ"]
LAO_TEXT = ["ກຂຄງຈສຊຍດຕຖທນບປຜຝພຟມຢຣລວຫອຮ ໜ ໝ ຫຼ", "ກິ ກີ ກຶ ກື ກຸ ກູ ກົ ກັ ກ່ ກ້ ກ໊ ກ໋ ກຳ ປີ່ ຟ້າ ນ້ຳ ◌ິ ◌ຸ",
            "ສະບາຍດີ ຂອບໃຈ ພາສາລາວ ວຽງຈັນ ຫຼວງພະບາງ ໑໒໓໔໕ ₭100"]
BENGALI_TEXT = ["আমার সোনার বাংলা আমি তোমায় ভালোবাসি।", "সমস্ত মানুষ স্বাধীনভাবে সমান মর্যাদা এবং অধিকার নিয়ে জন্মগ্রহণ করে।",
                "ক্ষ জ্ঞ ঙ্ক ন্ত্র স্ত্র ক্ত দ্ধ হ্ম ষ্ণ শ্চ ত্ত ঞ্জ র্ক ক্র ক্য  অ আ ই ঈ উ ঊ ঋ এ ঐ ও ঔ  ০১২৩৪৫৬৭৮৯ ৳১০০"]
DEVANAGARI_TEXT = ["सभी मनुष्यों को गौरव और अधिकारों के मामले में जन्मजात स्वतन्त्रता प्राप्त है।", "नमस्ते दुनिया  हिन्दी भाषा  देवनागरी लिपि  भारत",
                   "क्ष त्र ज्ञ श्र द्ध द्व द्य ह्म ह्य ट्ट ड्ड क्त र्क क्र प्र  अ आ इ ई उ ऊ ऋ ए ऐ ओ औ  ०१२३४५६७८९ ₹१००"]
GUJARATI_TEXT = ["પ્રતિષ્ઠા અને અધિકારોની દૃષ્ટિએ સર્વ માનવો જન્મથી સ્વતંત્ર અને સમાન હોય છે", "નમસ્તે  ગુજરાતી ભાષા  ગુજરાત  અમદાવાદ  ભારત",
                 "ક્ષ ત્ર જ્ઞ શ્ર દ્ધ દ્વ દ્ય હ્મ હ્ય ટ્ટ ડ્ડ ક્ત ર્ક ક્ર પ્ર રુ રૂ  અ આ ઇ ઈ ઉ ઊ ઋ એ ઐ ઓ ઔ  ૦૧૨૩૪૫૬૭૮૯ ૱૧૦૦"]
GURMUKHI_TEXT = ["ਸਾਰਾ ਮਨੁੱਖੀ ਪਰਿਵਾਰ ਆਪਣੀ ਮਹਿਮਾ, ਸ਼ਾਨ ਅਤੇ ਹੱਕਾਂ ਦੇ ਪੱਖੋਂ ਜਨਮ ਤੋਂ ਹੀ ਆਜ਼ਾਦ ਹੈ", "ਸਤ ਸ੍ਰੀ ਅਕਾਲ  ਪੰਜਾਬੀ ਭਾਸ਼ਾ  ਗੁਰਮੁਖੀ ਲਿਪੀ  ਅੰਮ੍ਰਿਤਸਰ",
                 "ਪ੍ਰ ਕ੍ਰ ਸ੍ਵ ਪੜ੍ਹ ਕ੍ਯ ਗੁ ਗੂ ਕਿ ਕੀ ਕੇ ਕੈ ਕੋ ਕੌ ਕੰ ਕਂ ਕੱਖ ਖ਼ ਗ਼ ਜ਼ ਫ਼ ਲ਼ ਸ਼",
                 "ੳ ਅ ੲ ਆ ਇ ਈ ਉ ਊ ਏ ਐ ਓ ਔ  ੦੧੨੩੪੫੬੭੮੯ ₹੧੦੦ ☬"]
TAMIL_TEXT = ["மனிதப் பிறவியினர் சகலரும் சுதந்திரமாகவே", "வணக்கம்  தமிழ் மொழி  சென்னை  இலங்கை", "க கா கி கீ கு கூ கெ கே கை கொ கோ கௌ க்",
              "ஸ்ரீ க்ஷ ஜ ஷ ஸ ஹ ஃ  அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ", "௦௧௨௩௪௫௬௭௮௯ ௰௱௲ ₹௧௦௦ ௐ"]
TELUGU_TEXT = ["ప్రతిపత్తిస్వత్వముల విషయమున మానవులెల్లరును", "నమస్కారం  తెలుగు భాష  హైదరాబాద్  విజయవాడ",
               "క కా కి కీ కు కూ కృ కౄ కె కే కై కొ కో కౌ క్ కం కః", "క్ష శ్రీ ప్ర స్త్ర ద్ద త్మ న్య ల్ల  ట ఠ  ద థ ధ  డ ఢ  బ భ",
               "అ ఆ ఇ ఈ ఉ ఊ ఋ ఎ ఏ ఐ ఒ ఓ ఔ  ౦౧౨౩౪౫౬౭౮౯ ₹౧౦౦"]
KANNADA_TEXT = ["ಎಲ್ಲಾ ಮಾನವರೂ ಸ್ವತಂತ್ರರಾಗಿಯೇ ಜನಿಸಿದ್ದಾರೆ", "ನಮಸ್ಕಾರ  ಕನ್ನಡ ಭಾಷೆ  ಬೆಂಗಳೂರು  ಮೈಸೂರು",
                "ಕ ಕಾ ಕಿ ಕೀ ಕು ಕೂ ಕೃ ಕೆ ಕೇ ಕೈ ಕೊ ಕೋ ಕೌ ಕ್ ಕಂ ಕಃ", "ಕ್ಷ ಶ್ರೀ ಪ್ರ ಸ್ತ್ರ ದ್ದ ತ್ಮ ನ್ಯ ಲ್ಲ ಕ್ಕ ಜ್ಞ  ಪ ಫ  ಬ ಭ  ದ ಧ",
                "ಅ ಆ ಇ ಈ ಉ ಊ ಋ ಎ ಏ ಐ ಒ ಓ ಔ  ೦೧೨೩೪೫೬೭೮೯ ₹೧೦೦"]
MALAYALAM_TEXT = ["മനുഷ്യരെല്ലാവരും തുല്യാവകാശങ്ങളോടും", "നമസ്കാരം  മലയാളം  കേരളം  കൊച്ചി",
                  "ക കാ കി കീ കു കൂ കൃ കെ കേ കൈ കൊ കോ കൗ", "ക്ഷ ശ്രീ പ്ര ന്ത ങ്ക ഞ്ച ണ്ട ന്ന ല്ല  ൺ ൻ ർ ൽ ൾ ൿ",
                  "അ ആ ഇ ഈ ഉ ഊ ഋ എ ഏ ഐ ഒ ഓ ഔ", "ക് കം കഃ  ൦൧൨൩൪൫൬൭൮൯ ₹൧൦൦ ൰ ൱ ൲"]
ORIYA_TEXT = ["ସବୁ ମଣିଷ ଜନ୍ମକାଳରୁ ସ୍ୱାଧୀନ", "ନମସ୍କାର  ଓଡ଼ିଆ ଭାଷା  ଭୁବନେଶ୍ୱର  କଟକ",
              "କ କା କି କୀ କୁ କୂ କୃ କେ କୈ କୋ କୌ କ୍ କଂ କଃ କଁ", "କ୍ଷ ଶ୍ରୀ ପ୍ର ସ୍ତ୍ର ଦ୍ଦ ତ୍ମ ନ୍ୟ ଲ୍ଲ କ୍କ ଜ୍ଞ  ଡ ଡ଼ ଢ ଢ଼",
              "ଅ ଆ ଇ ଈ ଉ ଊ ଋ ଏ ଐ ଓ ଔ  ୦୧୨୩୪୫୬୭୮୯ ₹୧୦୦"]
SINHALA_TEXT = ["සියලු මනුෂ්‍යයෝ නිදහස්ව උපත ලබා ඇත", "ආයුබෝවන්  සිංහල භාෂාව  කොළඹ  මහනුවර",
                "ක කා කැ කෑ කි කී කු කූ කෘ කෙ කේ කෛ", "කො කෝ කෞ ක් කං කඃ  ක්‍ෂ ශ්‍රී ප්‍ර ක්‍ය ර්‍ක",
                "න්‍ද ද්‍ධ ම්‍බ ට්‍ඨ  අ ආ ඇ ඈ ඉ ඊ උ ඌ", "එ ඒ ඓ ඔ ඕ ඖ  ෦෧෨෩෪෫෬෭෮෯"]
MYANMAR_TEXT = ["လူတိုင်းသည် တူညီ လွတ်လပ်သော ဂုဏ်သိက္ခာဖြင့်", "မင်္ဂလာပါ  မြန်မာစာ  ရန်ကုန်  မန္တလေး",
                "က ကာ ကိ ကီ ကု ကူ ကေ ကဲ ကော ကော် ကံ ကို", "ကျ ကြ ကွ ကှ ကျွ ကြွ  က္က သ္သ ဗ္ဗ င်္ဂ ဿ",
                "အ ဣ ဤ ဥ ဦ ဧ ဩ ဪ  ၀၁၂၃၄၅၆၇၈၉ ။ ၊", "ၵ ၶ ၷ ၸ ၺ ၻ ၼ ၽ ၾ ၿ ႀ ႁ"]
KHMER_TEXT = ["មនុស្សទាំងអស់ កើតមកមានសេរីភាព និងសមភាព", "សួស្ដី  ភាសាខ្មែរ  ភ្នំពេញ  អង្គរវត្ត",
              "ក កា កិ កី កឹ កឺ កុ កូ កួ កើ កឿ កៀ កេ កែ កៃ កោ កៅ", "ក្ក ក្រ ស្ត្រ ង្គ ញ្ញ ម្ល ប៉ ស៊ី  កំ កះ ក់ ក៍",
              "អ ឥ ឦ ឧ ឩ ឪ ឫ ឬ ឭ ឮ ឯ ឰ ឱ ឳ  ០១២៣៤៥៦៧៨៩ ៛"]
ARABIC_TEXT = ["يولد جميع الناس أحرارًا متساوين في الكرامة والحقوق", "مرحبا  اللغة العربية  القاهرة  بيروت",
               "ب بب ببب  ع عع ععع  ه هه ههه  س سس سسس  لا لأ لإ لآ", "بَ بُ بِ بً بٌ بٍ بّ بْ  پ چ ژ گ ک ی ے",
               "٠١٢٣٤٥٦٧٨٩  ۰۱۲۳۴۵۶۷۸۹  ؟ ، ؛  ۝١٢٣"]
SHARED_TEXT = "“Quote” ‘single’ – — … × ÷ ± ° № ™ © ® € £ ¥ ¶ § † ‡ • ‰ ′ ″"
for _name, _text in (("Thai", THAI_TEXT), ("ThaiLooped", THAI_TEXT), ("Lao", LAO_TEXT), ("LaoLooped", LAO_TEXT), ("Bengali", BENGALI_TEXT),
                     ("Devanagari", DEVANAGARI_TEXT), ("Gujarati", GUJARATI_TEXT),
                     ("Gurmukhi", GURMUKHI_TEXT), ("Tamil", TAMIL_TEXT), ("Telugu", TELUGU_TEXT), ("Kannada", KANNADA_TEXT), ("Malayalam", MALAYALAM_TEXT), ("Oriya", ORIYA_TEXT), ("Sinhala", SINHALA_TEXT), ("Myanmar", MYANMAR_TEXT), ("Khmer", KHMER_TEXT), ("Arabic", ARABIC_TEXT)):
    FAMILY_TEXT[_name] = _text + [SHARED_TEXT]
# 塗りの字の一覧 (overview・variable)。文字ごとのファミリーは、英字の記号の組の一覧
NOTO_LIST = "noto-glyphs-latinshared.txt" if FAMILY in ("Thai", "ThaiLooped", "Lao", "LaoLooped", "Bengali", "Devanagari", "Gujarati", "Gurmukhi", "Tamil", "Telugu", "Kannada", "Malayalam", "Oriya", "Sinhala", "Myanmar", "Khmer", "Arabic") else f"noto-glyphs-{FAMILY.lower()}.txt"
label_font = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 18)  # 見出しだけ (日本語を書くため)


def compare():
    big_text = "Aa Rg & あア ぬゆ 永東京"
    caps_rows = [("丸 (round)", "Caps-round"), ("平ら・角は丸 (flat)", "Caps-flat"), ("平ら・角を尖らせる (flat-miter)", "Caps-flat-miter")]
    small_rows = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789", "研究所の植物に水をやり、花が咲いたら種を採る。"]
    tol_rows = [("許容 6% (アプリと同じ)", "Tol6"), ("許容 3%", "Tol3"), ("許容 2%", "Tol2")]
    tol_text = [
        "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~ 0123456789",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz",
        "".join(chr(c) for c in range(0x3041, 0x3070)),
        "".join(chr(c) for c in range(0x3070, 0x3097)),
        "".join(chr(c) for c in range(0x30A1, 0x30D0)),
        "".join(chr(c) for c in range(0x30D0, 0x30FF)),
    ]
    W, PAD = 1700, 30
    height = PAD + 3 * (30 + 140 + 2 * 50 + 20) + 40 + 3 * (30 + len(tol_text) * 48 + 20) + PAD
    image = Image.new("RGB", (W, height), BG)
    draw = ImageDraw.Draw(image)
    y = PAD
    for label, name in caps_rows:
        draw.text((PAD, y), f"線端: {label}  (Bold)", font=label_font, fill=LABEL)
        y += 30
        draw.text((PAD, y), big_text, font=ImageFont.truetype(str(base / f"{name}-Bold.ttf"), 120), fill=FG)
        y += 140
        for row in small_rows:
            draw.text((PAD, y), row, font=ImageFont.truetype(str(base / f"{name}-Bold.ttf"), 34), fill=FG)
            y += 50
        y += 20
    y += 40
    for label, name in tol_rows:
        draw.text((PAD, y), f"{label}  (Regular)", font=label_font, fill=LABEL)
        y += 30
        font = ImageFont.truetype(str(base / f"{name}-Regular.ttf"), 34)
        for row in tol_text:
            draw.text((PAD, y), row, font=font, fill=FG)
            y += 48
        y += 20
    image.save(base / "compare.png")
    print(f"wrote {base / 'compare.png'} {image.size}")


def kanji():
    chars = []
    for row in range(0xB0, 0xD0):
        for cell in range(0xA1, 0xFF):
            try:
                chars.append(bytes([row, cell]).decode("euc_jp"))
            except UnicodeDecodeError:
                pass
    chars = [c for c in chars if c.strip()]
    size, columns = 40, 60
    font = ImageFont.truetype(str(base / f"{JP_STEM}-Regular.ttf"), size)
    rows = (len(chars) + columns - 1) // columns
    image = Image.new("RGB", (columns * (size + 8) + 40, rows * (size + 14) + 40), BG)
    draw = ImageDraw.Draw(image)
    for i, c in enumerate(chars):
        draw.text((20 + (i % columns) * (size + 8), 20 + (i // columns) * (size + 14)), c, font=font, fill=FG)
    image.save(base / "kanji-1.png")
    print(f"wrote {base / 'kanji-1.png'} {image.size}: {len(chars)} characters")


def overview():
    """3 つの太さで、英字・ファミリーの文と、Noto の字形のまま入れた字 (noto-glyphs-<地域>.txt・noto-latin-glyphs.txt) を並べる → overview.png"""
    noto = [line[0] for name in (NOTO_LIST, "noto-latin-glyphs.txt")
            for line in (Path(__file__).parent / name).read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    rows = [
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789",
        "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~",
        "Ærøskøbing façade naïve Łódź Việt Nam Ξεσκεπάζω την ψυχοφθόρα Съешь же ещё этих булок",
    ] + FAMILY_TEXT[FAMILY] + ["".join(noto[k:k + 48]) for k in range(0, len(noto), 48)]
    size, W, PAD = 32, 2000, 30
    block = PAD + 30 + len(rows) * int(size * 1.55) + PAD
    image = Image.new("RGB", (W, block * 3), BG)
    draw = ImageDraw.Draw(image)
    for i, style in enumerate(["Light", "Regular", "Bold"]):
        font = ImageFont.truetype(str(base / f"{STEM}-{style}.ttf"), size)
        y = i * block + PAD
        draw.text((PAD, y), style, font=label_font, fill=LABEL)
        y += 30
        for row in rows:
            draw.text((PAD, y), row, font=font, fill=FG)
            y += int(size * 1.55)
    image.save(base / f"overview{SUFFIX}.png")
    print(f"wrote {base / f'overview{SUFFIX}.png'} {image.size}")


# 可変フォントの見本の文 (文字ごとのファミリー。既定は CJK の文)
VARIABLE_TEXT = {"Thai": ("Aa Rg & สวัสดี ภาษาไทย ปั้น ญุ", "กขค Wx ฟ้า"), "ThaiLooped": ("Aa Rg & สวัสดี ภาษาไทย ปั้น ญุ", "กขค Wx ฟ้า"),
                 "Lao": ("Aa Rg & ສະບາຍດີ ພາສາລາວ ປີ່", "ກຂຄ Wx ຟ້າ"), "LaoLooped": ("Aa Rg & ສະບາຍດີ ພາສາລາວ ປີ່", "ກຂຄ Wx ຟ້າ"),
                 "Bengali": ("Aa Rg & বাংলা ভাষা ক্ষ", "কখগ Wx স্বা"), "Devanagari": ("Aa Rg & नमस्ते हिन्दी क्ष", "कखग Wx स्वा"),
                 "Gujarati": ("Aa Rg & નમસ્તે ગુજરાતી ક્ષ", "કમન Wx દર"),
                 "Gurmukhi": ("Aa Rg & ਪੰਜਾਬੀ ਗੁਰਮੁਖੀ", "ਕਖਗ Wx ਚਜਦ"),
                 "Tamil": ("Aa Rg & வணக்கம் தமிழ்", "கஙச Wx"),
                 "Telugu": ("Aa Rg & నమస్కారం తెలుగు", "కఖగ Wx శ్రీ"),
                 "Kannada": ("Aa Rg & ನಮಸ್ಕಾರ ಕನ್ನಡ", "ಕಖಗ Wx ಶ್ರೀ"),
                 "Malayalam": ("Aa Rg & നമസ്കാരം മലയാളം", "കഖഗ Wx ശ്രീ"),
                 "Oriya": ("Aa Rg & ନମସ୍କାର ଓଡ଼ିଆ", "କତନମ Wx ଶ୍ରୀ"),
                 "Sinhala": ("Aa Rg & ආයුබෝවන් සිංහල", "කගම Wx ශ්‍රී"),
                 "Myanmar": ("Aa Rg & မင်္ဂလာပါ မြန်မာ", "ကခဂ Wx ကြွ"),
                 "Khmer": ("Aa Rg & សួស្ដី ខ្មែរ", "កខង Wx ស្ត្រ"),
                 "Arabic": ("Aa Rg & مرحبا العربية", "بسم Wx لا")}


def variable():
    """可変フォント (PlaboLineDraft<地域>[wght].ttf) を、wght を 300 から 700 まで 50 ずつ変えて並べ、型の太さ (300・400・700) は固定のフォントと
    交互に並べて比べる。Noto の字形のまま入れた字を 3 つの太さで、最後に角とつなぎ目を大きく描く → variable.png
    (FreeType が、重なったままの輪郭を塗る。Mac の描画で見るのは coretext_specimen.swift)"""
    path = str(sys.argv[3]) if len(sys.argv) > 3 else str(base / f"{STEM}[wght].ttf")
    text, big = VARIABLE_TEXT.get(FAMILY, ("Aa Rg & あア 永東京 研究所の植物に水をやる", "永東京 Wx 必"))
    size, big_size, W, PAD = 44, 150, 1500, 30
    weights = list(range(300, 701, 50))
    statics = {300: "Light", 400: "Regular", 700: "Bold"}
    rows = len(weights) + len(statics)
    noto = "【お知らせ】★●■◆▲※ ━┣█ ❶➊"  # Noto の字形のまま入れた字 (重なりを残した Noto の輪郭を補間する)
    if FAMILY in VARIABLE_TEXT:  # 文字ごとのファミリー: 英字の組と英字の記号の組の塗りの字
        noto = "".join(line[0] for name in ("noto-latin-glyphs.txt", NOTO_LIST)
                       for line in (Path(__file__).parent / name).read_text(encoding="utf-8").splitlines() if line and not line.startswith("#"))
    image = Image.new("RGB", (W, PAD + rows * (size + 26) + 40 + 3 * (size + 26) + 40 + 3 * (big_size + 50) + PAD), BG)
    draw = ImageDraw.Draw(image)
    y = PAD
    for weight in weights:
        font = ImageFont.truetype(path, size)
        font.set_variation_by_axes([weight])
        draw.text((PAD, y + 12), f"wght {weight}", font=label_font, fill=LABEL)
        draw.text((PAD + 140, y), text, font=font, fill=FG)
        y += size + 26
        if weight in statics:
            static = ImageFont.truetype(str(base / f"{STEM}-{statics[weight]}.ttf"), size)
            draw.text((PAD, y + 12), f"固定 {statics[weight]}", font=label_font, fill=LABEL)
            draw.text((PAD + 140, y), text, font=static, fill=FG)
            y += size + 26
    y += 40
    for weight in (300, 500, 700):
        font = ImageFont.truetype(path, size)
        font.set_variation_by_axes([weight])
        draw.text((PAD, y + 12), f"wght {weight}", font=label_font, fill=LABEL)
        draw.text((PAD + 140, y), noto, font=font, fill=FG)
        y += size + 26
    y += 40
    for weight in (300, 500, 700):
        font = ImageFont.truetype(path, big_size)
        font.set_variation_by_axes([weight])
        draw.text((PAD, y + 12), f"wght {weight}", font=label_font, fill=LABEL)
        draw.text((PAD + 140, y), big, font=font, fill=FG)
        y += big_size + 50
    image.save(base / f"variable{SUFFIX}.png")
    print(f"wrote {base / f'variable{SUFFIX}.png'} {image.size}")


# 合成済みの字のない「字 + 結合文字」と、NFD に分解したベトナム語・ロシア語 (強勢記号)・ギリシャ文字
MARK_TEXT = "x\u0301 q\u0303 ŋ\u0301 ɛ\u0300 v\u0302\u0301 " + unicodedata.normalize("NFD", "Tiếng Việt · Ру́сский · Ἀθῆναι")


def latin():
    """英字: カーニングのあり・なし (Regular)・3 つの太さの文 → latin.png。英字の組の全部の字 → latin-chars.png。
    前のフォントを渡すと、ラテン 1 などの字を前と今で並べる → latin-before.png (前は Noto Sans JP から作った字)"""
    W, PAD = 2000, 30
    kern_text = "AVATAR WAVE Toyota Ty. LT P, Vo «Yes» ГАРЬ ТЯГА Γύψος ΤΑΥ"
    texts = [
        "Ærøskøbing façade naïve Œuvre Łódź Ångström Ğüzel Việt Nam Đặng",
        "Ξεσκεπάζω την ψυχοφθόρα βδελυγμία. ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ",
        "Съешь же ещё этих мягких французских булок, да выпей чаю.",
    ]
    size = 44
    regular = str(base / f"{JP_STEM}-Regular.ttf")
    height = PAD + 4 * (30 + 72) + 30 + 3 * (30 + len(texts) * int(size * 1.6)) + PAD
    image = Image.new("RGB", (W, height), BG)
    draw = ImageDraw.Draw(image)
    y = PAD
    for label, features in (("カーニングなし (Regular)", ["-kern"]), ("カーニングあり (Regular)", None)):
        draw.text((PAD, y), label, font=label_font, fill=LABEL)
        y += 30
        draw.text((PAD, y), kern_text, font=ImageFont.truetype(regular, 56), fill=FG, features=features)
        y += 72
    # 記号の位置合わせ (mark・mkmk・ccmp): 合成済みの字のない並びと、分解した (NFD の) 文
    for label, features in (("記号の位置合わせなし (Regular)", ["-mark", "-mkmk", "-ccmp"]), ("記号の位置合わせあり (Regular)", None)):
        draw.text((PAD, y), label, font=label_font, fill=LABEL)
        y += 30
        draw.text((PAD, y), MARK_TEXT, font=ImageFont.truetype(regular, 56), fill=FG, features=features)
        y += 72
    y += 30
    for style in ("Light", "Regular", "Bold"):
        font = ImageFont.truetype(str(base / f"{JP_STEM}-{style}.ttf"), size)
        draw.text((PAD, y), style, font=label_font, fill=LABEL)
        y += 30
        for text in texts:
            draw.text((PAD, y), text, font=font, fill=FG)
            y += int(size * 1.6)
    image.save(base / "latin.png")
    print(f"wrote {base / 'latin.png'} {image.size}")

    # 英字の組の全部の字 (結合文字は、HarfBuzz が足す点線の丸の上に出る)
    chars = [chr(int(line.split("\t")[0], 16)) for line in (base / "latin.txt").read_text(encoding="utf-8").splitlines()]
    cell, columns = 48, 40
    font = ImageFont.truetype(regular, 36)
    rows = (len(chars) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell + 40, rows * (cell + 6) + 40), BG)
    draw = ImageDraw.Draw(sheet)
    for i, c in enumerate(chars):
        draw.text((20 + (i % columns) * cell + 6, 20 + (i // columns) * (cell + 6)), c, font=font, fill=FG)
    sheet.save(base / "latin-chars.png")
    print(f"wrote {base / 'latin-chars.png'} {sheet.size}: {len(chars)} characters")

    if len(sys.argv) > 3:
        before = ImageFont.truetype(sys.argv[3], 52)
        now = ImageFont.truetype(regular, 52)
        rows = [
            "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÑÒÓÔÕÖØÙÚÛÜÝ",
            "àáâãäåæçèéêëìíîïñòóôõöøùúûüýÿß",
            "ΑΒΓΔΘΛΞΠΣΦΨΩ αβγδεζηθλμξπσφψω",
            "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ",
            "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
        ]
        compare_image = Image.new("RGB", (W, PAD + len(rows) * (2 * 80 + 20) + PAD), BG)
        draw = ImageDraw.Draw(compare_image)
        y = PAD
        for row in rows:
            for label, font in (("前", before), ("今", now)):
                draw.text((PAD, y + 20), label, font=label_font, fill=LABEL)
                draw.text((PAD + 50, y), row, font=font, fill=FG)
                y += 80
            y += 20
        compare_image.save(base / "latin-before.png")
        print(f"wrote {base / 'latin-before.png'} {compare_image.size}")


VERTICAL_TEXT = [
    "「縦書きの見本です。」と、彼は言った。",
    "ちょっとチェックしてみよう――ラーメン〜",
    "ぁぃぅぇぉっゃゅょゎゕゖ　ァィゥェォッャュョヮヵヶ",
    "（）「」『』【】〔〕〈〉《》｛｝［］〝〟",
    "、。，．：；…‥ー〜＝｜￣＿",
    "㌀㌔㍻㍿🈀　ゝゞヽヾ〆　〱〲",
    "英字 ABC abc 123 Ωж",
]
FAMILY_VERTICAL = {  # JP 以外のファミリーの縦組みの文
    "KR": ["「서울」에서 만나요。", "다람쥐 헌 쳇바퀴에 타고파", "大韓民國 社會 福祉 한국어", "（）「」『』【】〈〉《》", "、。，．：；…", "英字 ABC abc 123"],
    "SC": ["这个周末我们去图书馆看书，", "“你好！”他说：", "写一篇关于语言的文章。", "（括号）《书名》——", "、。，．：；！？…", "英字 ABC abc 123"],
    "TC": ["這個週末我們去圖書館看書，", "「你好！」他說：", "寫一篇關於語言的文章。", "（括號）《書名》——", "、。，．：；！？…", "英字 ABC abc 123"],
    "HK": ["今個週末我哋去圖書館睇書，", "「你好！」佢話：", "寫一篇關於語言嘅文章。", "（括號）《書名》——", "、。，．：；！？…", "英字 ABC abc 123"],
}


def vertical():
    """縦組みの見本: 元の Noto Sans <地域> Thin (参照) と 3 つの太さを、右から左へ行を並べる → vertical.png"""
    size, pitch, PAD = 40, 64, 30
    lines = VERTICAL_TEXT if FAMILY == "JP" else FAMILY_VERTICAL[FAMILY]
    fonts = [(f"Noto Sans {FAMILY} Thin (元)", str(Path(__file__).parent.parent / f"fonts/NotoSans{FAMILY}-Thin.otf"))] + [
        (style, str(base / (sys.argv[3].replace("Regular", style) if len(sys.argv) > 3 else f"{STEM}-{style}.ttf")))
        for style in ("Light", "Regular", "Bold")]
    panel = len(lines) * pitch + 40
    height = PAD + 40 + max(len(t) for t in lines) * size + 60 + PAD
    image = Image.new("RGB", (PAD + len(fonts) * panel + PAD, height), BG)
    draw = ImageDraw.Draw(image)
    for i, (label, path) in enumerate(fonts):
        font = ImageFont.truetype(path, size)
        left = PAD + i * panel
        draw.text((left, PAD), label, font=label_font, fill=LABEL)
        for j, text in enumerate(lines):
            x = left + panel - 40 - j * pitch - pitch // 2  # 右の行から
            draw.line([(x, PAD + 40), (x, height - PAD)], fill=(50, 60, 90), width=1)
            draw.text((x, PAD + 50), text, font=font, fill=FG, direction="ttb", anchor="mt")
    image.save(base / f"vertical{SUFFIX}.png")
    print(f"wrote {base / f'vertical{SUFFIX}.png'} {image.size}")


# 字数の少ないアルファベットの見本の文 (文字の名前, 見出し, [(文, feature)])。語は私が選んだもの (ヘブライのパングラムと創世記の冒頭
# (ニクード付き)・国や言語の名前とあいさつなど)。ss01 はチェロキーの別の形、エチオピアの数字は続けるとつながる形 (calt) になる
ALPHABET_TEXT = [
    ("Hebrew", "ヘブライ", [("דג סקרן שט בים מאוכזב ולפתע מצא חברה", None), ("בְּרֵאשִׁית בָּרָא אֱלֹהִים", None)]),
    ("Armenian", "アルメニア", [("ԱԲԳԴԵԶԷԸԹԺԻԼԽԾԿՀՁՂՃՄՅՆՇՈՉՊՋՌՍՎՏՐՑՒՓՔՕՖ", None),
                                ("աբգդեզէըթժիլխծկհձղճմյնշոչպջռսվտրցւփքօֆ Հայաստան Բարև դու", None)]),
    ("Georgian", "ジョージア", [("აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ", None), ("საქართველო გამარჯობა ᲡᲐᲥᲐᲠᲗᲕᲔᲚᲝ ႠႡႢႣ", None)]),
    ("Cherokee", "チェロキー", [("ᎠᎡᎢᎣᎤᎥᎦᎧᎨᎩᎪᎫᎬᎭᎮᎯᎰᎱᎲᎳᎴᎵᎶᎷᎸᎹᎺᎻᎼᎽᎾᎿᏀᏁᏂᏃᏄᏅ", None),
                                ("ᎠᎡᎢᎣᎤᎥᎦᎧᎨᎩᎪᎫᎬᎭᎮᎯᎰᎱᎲᎳᎴᎵᎶᎷᎸᎹᎺᎻᎼᎽᎾᎿᏀᏁᏂᏃᏄᏅ", "ss01"),
                                ("ᏣᎳᎩ ᎣᏏᏲ ꭰꭱꭲꭳꭴꭵꭶꭷꭸꭹ Ꭰ́ Ꭱ̣ Ꭲ̄", None)]),
    ("Ethiopic", "エチオピア", [("ሀሁሂሃሄህሆ ለሉሊላሌልሎ መሙሚማሜምሞ በቡቢባቤብቦ", None),
                                ("ሰላም ኢትዮጵያ አማርኛ። ፩ ፲፪ ፻፳፫ ፼", None)]),
]


# 文字ごとのファミリーの見本の文 (scripts。ALPHABET_TEXT と同じ形)
SCRIPT_TEXT = [(name, heading, [(t, None) for t in text]) for name, heading, text in (
    ("Thai", "タイ・輪のない形", THAI_TEXT), ("ThaiLooped", "タイ・輪のある形", THAI_TEXT),
    ("Lao", "ラオ・輪のない形", LAO_TEXT), ("LaoLooped", "ラオ・輪のある形", LAO_TEXT), ("Bengali", "ベンガル", BENGALI_TEXT),
    ("Devanagari", "デーヴァナーガリー", DEVANAGARI_TEXT), ("Gujarati", "グジャラート", GUJARATI_TEXT),
    ("Gurmukhi", "グルムキー", GURMUKHI_TEXT), ("Tamil", "タミル", TAMIL_TEXT), ("Telugu", "テルグ", TELUGU_TEXT), ("Kannada", "カンナダ", KANNADA_TEXT), ("Malayalam", "マラヤーラム", MALAYALAM_TEXT), ("Oriya", "オリヤー", ORIYA_TEXT), ("Sinhala", "シンハラ", SINHALA_TEXT), ("Myanmar", "ミャンマー", MYANMAR_TEXT), ("Khmer", "クメール", KHMER_TEXT), ("Arabic", "アラビア", ARABIC_TEXT))]


def script_sheets(entries, out_stem, font_stem, heading_suffix=""):
    """GSUB・GPOS を全部引き継いだ文字の見本: entries (元のフォントの名前, 見出し, [(文, feature)]) ごとに、元の Noto Sans <名前> Thin と
    3 つの太さで文を並べる → <out_stem>.png。全部の字を、元の字形 (青) に Light (白) を重ねて並べる → <out_stem>-chars.png。
    font_stem(名前): このフォントのファイル名の頭"""
    from PIL import ImageChops
    fonts_dir = Path(__file__).parent.parent / "fonts"
    size, W, step = 34, 1800, 52
    rows = sum(len(texts) for _, _, texts in entries) * 4
    image = Image.new("RGB", (W, 30 + len(entries) * 60 + rows * step), BG)
    draw = ImageDraw.Draw(image)
    y = 20
    for name, heading, texts in entries:
        draw.text((20, y), f"{heading} ({name}){heading_suffix}", font=label_font, fill=FG)
        y += 36
        fonts = [(f"Noto Sans {name.replace('Looped', ' Looped')} Thin (元)", fonts_dir / f"NotoSans{name}-Thin.ttf", LABEL)] + [
            (style, base / f"{font_stem(name)}-{style}.ttf", FG) for style in ("Light", "Regular", "Bold")]
        for text, feature in texts:
            for label, path, color in fonts:
                font = ImageFont.truetype(str(path), size)
                draw.text((40, y + 12), label + (f" ({feature})" if feature else ""), font=label_font, fill=LABEL)
                features = [feature] if feature else None
                if name == "Hebrew":  # 右から左
                    draw.text((W - 40, y + size + 4), text, font=font, fill=color, anchor="rs", direction="rtl", features=features)
                else:
                    draw.text((380, y + size + 4), text, font=font, fill=color, anchor="ls", features=features)
                y += step
        y += 14
    image.crop((0, 0, W, y)).save(base / f"{out_stem}.png")
    print(f"wrote {base / f'{out_stem}.png'}")
    cell, columns, glyph = 56, 31, 44
    blocks = [(name, heading, [c for c in (base / f"alpha-{name.lower()}-chars.txt").read_text(encoding="utf-8")])
              for name, heading, _ in entries]
    grid = Image.new("RGB", (40 + columns * cell, 20 + sum(34 + -(-len(c) // columns) * cell + 10 for _, _, c in blocks)), BG)
    draw = ImageDraw.Draw(grid)
    y = 14
    for name, heading, chars in blocks:
        draw.text((20, y), f"{heading} ({name}) {len(chars)} 字。青 = 元の Noto Sans {name.replace('Looped', ' Looped')} Thin・白 = Light", font=label_font, fill=FG)
        y += 34
        ref = ImageFont.truetype(str(fonts_dir / f"NotoSans{name}-Thin.ttf"), glyph)
        light = ImageFont.truetype(str(base / f"{font_stem(name)}-Light.ttf"), glyph)
        for i, ch in enumerate(chars):
            layers = []
            for font in (ref, light):
                layer = Image.new("L", (cell, cell), 0)
                ImageDraw.Draw(layer).text((cell // 2, int(cell * 0.68)), ch, font=font, fill=255, anchor="ms")
                layers.append(layer)
            a, b = layers
            tile = Image.merge("RGB", (ImageChops.multiply(a, Image.new("L", a.size, 70)), ImageChops.multiply(a, Image.new("L", a.size, 110)), a))
            tile.paste((255, 255, 255), mask=b)
            grid.paste(tile, (20 + (i % columns) * cell, y + (i // columns) * cell))
        y += -(-len(chars) // columns) * cell + 10
    grid.save(base / f"{out_stem}-chars.png")
    print(f"wrote {base / f'{out_stem}-chars.png'} {grid.size}")


def alphabets():
    """字数の少ないアルファベット (12-10 から): 元の Thin と 3 つの太さの字母と語 → alphabets.png・全部の字を元の字形に重ねたもの →
    alphabets-chars.png (JP のファミリーで)"""
    script_sheets(ALPHABET_TEXT, "alphabets", lambda name: JP_STEM)


def scripts():
    """文字ごとのファミリー (タイ・ラオなど。12-10 から): ファミリーごとに、元の Thin と 3 つの太さの文 → scripts.png・全部の字を元の字形に
    重ねたもの → scripts-chars.png (それぞれのファミリーのフォント PlaboLineDraft<文字>-*.ttf で。build にあるファミリーだけ)"""
    entries = [e for e in SCRIPT_TEXT if (base / f"PlaboLineDraft{e[0]}-Regular.ttf").exists()]
    script_sheets(entries, "scripts", lambda name: f"PlaboLineDraft{name}")


{"compare": compare, "kanji": kanji, "overview": overview, "variable": variable, "latin": latin, "vertical": vertical,
 "alphabets": alphabets, "scripts": scripts}[mode]()
