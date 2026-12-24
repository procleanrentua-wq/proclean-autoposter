#!/usr/bin/env python3
"""
PRO-CLEAN RENT AutoPoster v5.1 (1x Daily • Live Photos & Clean Before/After • Soulful Local Storytelling)
- Живі фото та акуратні порівняння «До / Після» без кричущих рекламних флаєрів і жовтих кнопок.
- Підтримка як вертикального формату 4:5 (1080x1350), так і панорамних кадрів усього парку техніки (до 1.85:1 без обрізання країв — сумісно і з Facebook, і з Instagram Graph API).
- Розумна ротація без дублів через state.json: жодне фото і жодна рубрика не повторюються поспіль.
- Автоматичне підхоплення будь-яких нових фото з телефона, просто закинутих у папку images/.
- Живі душевні тексти з нейропсихологією довіри та м'якої підписки, природним вплетенням географії Дрогобицької ОТГ і точної дати/дня тижня (без штампу «За вікном...» і з жорсткою валідацією поточного місяця).
"""

import base64
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from zoneinfo import ZoneInfo

from PIL import Image, ImageOps

GRAPH_API_VERSION = "v27.0"
KYIV_TZ = ZoneInfo("Europe/Kyiv")

BASE_DIR = Path(__file__).resolve().parent
IMAGES_DIR = BASE_DIR / "images"
PUBLISHED_REL_PATH = "published/latest_post.jpg"
PUBLISHED_IMG_PATH = BASE_DIR / PUBLISHED_REL_PATH
STATE_REL_PATH = "state.json"
STATE_PATH = BASE_DIR / STATE_REL_PATH

CARD_W = 1080
CARD_H = 1350

BUSINESS_CONTEXT = """
Ти пишеш пости від першої особи живого власника-практика локального сервісу прокату клінінгової техніки PRO-CLEAN RENT у Дрогобичі.

МІСТА ОБСЛУГОВУВАННЯ (Дрогобицька ОТГ та сусіди):
Дрогобич, Трускавець, Стебник, Борислав, Східниця (можлива доставка і в Самбір за домовленістю).

КОНТАКТИ ТА ГРАФІК:
- Телефон / Viber / Telegram / WhatsApp: 098 521 02 04
- Сайт з онлайн-калькулятором: https://proclean-drohobych.netlify.app
- Графік видачі, доставки та консультацій: щодня з 09:00 до 19:00 (доба оренди = повні 24 години з моменту видачі).

СУВОРІ ПРАВИЛА ПОЗИЦІОНУВАННЯ ТА КОНФІДЕНЦІЙНОСТІ:
1. ТІЛЬКИ САМОСТІЙНА ОРЕНДА ТЕХНІКИ: ми принципово НЕ надаємо послуг виїзної хімчистки і НЕ відправляємо майстрів чистити дивани клієнтам. Ніколи не пиши, що ми приїдемо і почистимо самі. Але ми завжди даємо чесну фахову пораду — навіть якщо людина хоче найняти сторонній клінінг і боїться натрапити на випадкову фірму, яка зіпсує тканину.
2. КОНФІДЕНЦІЙНІСТЬ: ніколи НЕ згадуй у тексті слово «ФОП», жодних імен чи прізвищ власника, номерів ІПН/IBAN або назв вулиць і домашніх адрес. Щодо оплати за потреби можна казати просто: «готівкою або офіційно на розрахунковий рахунок», а щодо отримання: «самовивіз у Дрогобичі (0 грн) або доставка до під'їзду».
3. ЗАБОРОНЕНІ ШТАМПИ ТА ТРОПИ:
   - КАТЕГОРИЧНО ЗАБОРОНЕНО використовувати тему чи образ «пледа / покривала, яким прикривають чи ховають пляму на дивані».
   - КАТЕГОРИЧНО ЗАБОРОНЕНО починати пост словами «За вікном...», «Похмурий вівторок...» або сухим метеозведенням.
   - ЗАБОРОНЕНО вживати канцелярські кліше: «індивідуальний підхід», «лідери ринку», «високоякісний сервіс», а також заборонено обіцяти відповіді «24/7» (ми на зв'язку з 09:00 до 19:00).

АКТУАЛЬНИЙ ПАРК ТЕХНІКИ ТА ЦІНИ (1 доба = 24 години):
- Миючий пилосос-екстрактор Kärcher Puzzi 8/1 — 600 грн/доба (у комплекті насадка для меблів + штанга для килимів + 1-ша порція базового порошку Kärcher RM 760 Classic безкоштовно). Легкий, маневровий, має лише 2 кнопки на корпусі (подача води і всмоктування).
- Професійний італійський екстрактор Santoemma Sabrina SW15 — 650 грн/доба (підвищений тиск подачі 4 бар і потужна витяжка для товстих матраців, ворсистих килимів та великих диванів; 1-ша порція RM 760 безкоштовно). Також просте керування двома перемикачами.
- Купольна турбосушка Dri-Eaz Dri-Pod (США) — 350 грн/доба окремо, або лише +250 грн/доба разом із пилососом (комбо Puzzi + сушка = 850 грн/доба, Sabrina + сушка = 900 грн/доба). Обдуває на 360° без гарячої спіралі — диван чи матрац повністю сухий за 2–3 години навіть узимку.
- Пароочисник Kärcher SC 2 EasyFix — 400 грн/доба (гаряча пара під тиском без хімії: розчиняє жир на кухні, духовці, витяжці, вапняний наліт на змішувачах і кранах у ванній, міжплиткових швах, душовій кабіні та радіаторах; у парі з пилососом — 850 грн/доба).
- Робот для миття вікон Hobot — 450 грн/доба (миє вікна, глухі стулки на поверсі, панорамні балкони й дзеркала шаф-купе; серветки з мікрофібри та концентрат для скла RM 503 вже у комплекті).
- Професійний озонатор повітря YATO YT-73350 — 350 грн/доба, або +250 грн до пилососа (за 40–60 хвилин роботи за таймером у порожній кімнаті чи салоні авто руйнує молекули стійких запахів сирості, тютюну, тварин, пригорілої їжі).
- Помповий розпилювач Kwazar 2 л — додаємо БЕЗКОШТОВНО (0 грн) за потреби до замовлення для рівномірного нанесення пре-спрею без перезволоження.
- Єдина поворотна застава: 3 000 грн (повертається одразу при здачі справного чистого апарата).

ПОРЦІЙНА ПРОФЕСІЙНА ХІМІЯ (відміряна по баночках і пакетиках рівно на чистку — нічого не треба купувати літрами):
1. Kärcher RM 760 Classic (80 г) — 1-ша порція до пилососа 0 грн, додаткова 100 грн (базова глибока чистка диванів і синтетичних килимів у теплій воді 40–50 °C; не для натуральної вовни).
2. Wieberr Neutral Pre-Cleaner (80 мл, pH 7) — 150 грн (нейтральний делікатний пре-спрей для меблевого велюру, делікатних тканин і салону авто, крім замші й нубуку).
3. Koch Chemie Pol Star (100 мл, pH 7 з консервантом) — 150 грн (німецький засіб для ніжного велюру, алькантари, вовни та шкіри авто — захищає волокно від швидкого забруднення).
4. Chemspec PreKleen (30 г, ензимний пре-спрей) — 100 грн (розщеплює білкові та харчові плями: молоко, суміші, піт, їжу, підливи у теплій воді 45–55 °C; не для вовни).
5. Chemspec Kill Odor PLUS (60 мл) — 100 грн (професійний нейтралізатор запахів сечі, домашніх тварин, тютюну й вогкості з мийним ефектом).
6. Chemspec All Fiber Textile Rinse (80 мл) — 100 грн (кислотний ополіскувач: вимиває залишки лугу, прибирає мильні розводи і робить тканину м'якою й безпечною для дитячої шкіри).
7. Kärcher RM 769 (30 мл) — 100 грн (точковий плямовивідник без води: кулькова ручка, фломастер, жуйка, віск, смола, машинне мастило).
8. Kärcher FoamStop RM 761 (10 мл) — 100 грн (піногасник у брудний бак, якщо з меблів витягується стара піна від Ванішу чи Фейрі, якими клієнт колись затирав плями).

ДОСТАВКА (в 1 сторону):
Самовивіз у м. Дрогобич — 0 грн | Доставка по Дрогобичу — 150 грн | Трускавець — 200 грн | Стебник — 200 грн | Борислав — 250 грн | Східниця — 350 грн.
"""

RUBRICS = [
    {
        "id": "problem_antimyth_solution",
        "title": "Побутова проблема -> Як не зіпсувати побутовою хімією -> Рішення за добу оренди",
        "photo_tags": ["stain", "sponge", "before_after", "sofa", "velour", "extraction", "dirty_water"],
        "angles": [
            "Свіжа пляма від кави з молоком, какао, узвару або соусу на дивані: чому тертя кухонною губкою з Фейрі чи Ванішем і гаряча вода >45 °C назавжди «запікають» білок у нитках та залишають липке коло, яке за тиждень чорніє від пилу — і як спокійно витягнути все з поролону за годину орендованим Kärcher Puzzi 8/1 (600 грн/доба з першою порцією RM 760 у комплекті).",
            "Дитячі або котячі/собачі несподіванки на матраці чи дивані: чому оцет і сода лише маскують запах на 2 дні, консервуючи кристали сечової кислоти в поролоні, і як працюють ензими Chemspec PreKleen + нейтралізатор Kill Odor PLUS разом із потужним італійським екстрактором Santoemma Sabrina SW15 (650 грн/доба).",
            "Засмальцьовані підлокітники дивана, пожовтіла від часу світла чи візерунчаста оббивка та кухонний куток: чому пінні балончики із супермаркету лише розмазують бруд глибше у тканину, а промивка екстрактором з ополіскувачем Chemspec All Fiber Rinse повертає світлий живий колір без липкості.",
            "Сліди дитячого фломастера, кулькової ручки або жуйки на світлій оббивці: чому спирт чи ацетон розчиняють фарбу у величезну розмиту пляму, і як точковий засіб Kärcher RM 769 без тертя рятує тканину перед промивкою.",
            "Старі мильні розводи після попередніх спроб «почистити диван вручну губкою і піною»: чому під час першого проходу екстрактором із дивана раптом лізе густа стара піна (і навіщо ми даємо піногасник FoamStop RM 761 та ополіскувач All Fiber Rinse, щоб нарешті вимити цю хімію з тканини).",
        ],
        "psych_trigger": (
            "Використай ефект впізнавання домашньої мікросцени (Mirror Scene) у перших 2 реченнях та ефект уникнення помилки (Loss Aversion): "
            "людина відчуває вдячність, коли їй простими словами пояснюють фізику плями й рятують від зіпсованої оббивки."
        ),
    },
    {
        "id": "fear_two_buttons_ease",
        "title": "Розвінчання страху: «Чи легко розібратися з двома кнопками і не зламати апарат?»",
        "photo_tags": ["sabrina", "puzzi", "fleet", "extraction", "sofa"],
        "angles": [
            "Чесна розмова про головний страх людей перед першою орендою: «А раптом я не розберуся або щось зламаю?». Поясни тепло й просто: на Kärcher Puzzi 8/1 та Sabrina SW15 буквально дві кнопки (подача розчину і всмоктування), уся хімія вже відміряна порційно, при видачі за 2 хвилини показуємо все наживо людською мовою, даємо зрозумілу шпаргалку і завжди підкажемо у Viber/Telegram під час чистки.",
            "Чому люди іноді соромляться писати або відкладають чистку роками, думаючи, що професійна техніка — це складно й важко фізично. Розкажи, як звичайна сім'я без жодного досвіду за суботній чи вечірній час спокійно перемиває свої меблі з першого разу й дивується густому темному кольору води у брудному баку.",
            "Що буде, якщо під час чистки вдома виникне питання по плямі чи тканині: чому ми не просто «віддали апарат за порогом і забули», а підбираємо точний засіб ще до старту, безкоштовно даємо помповий розпилювач Kwazar за потреби і залишаємося на зв'язку з 09:00 до 19:00.",
        ],
        "psych_trigger": (
            "Використай нейропсихологічний прийом зниження когнітивного тертя та підвищення самоефективності (Self-Efficacy): "
            "зніми внутрішнє напруження і сором, дай відчуття «це простіше, ніж увімкнути пральну машину, і поруч є жива людина, яка підстрахує»."
        ),
    },
    {
        "id": "fear_winter_drying_dripod",
        "title": "Розвінчання страху: «Як висушити диван чи матрац взимку за 2–3 години з Dri-Pod»",
        "photo_tags": ["dryer", "mattress", "before_after", "sofa"],
        "angles": [
            "Зимовий страх №1 на Прикарпатті: «Помию великий кутовий диван чи дитячий матрац узимку — і він стоятиме мокрий дві доби, натягне сирість, а спати ніде». Поясни, як комбо екстрактора з американською купольною турбосушкою Dri-Eaz Dri-Pod (+250 грн до пилососа = 850 грн/доба з Puzzi або 900 грн із Sabrina) висушує тканину й поролон за 2–3 години потоком повітря 360° без перегріву.",
            "Чому сушити мокрий після чистки диван побутовим дуйчиком зі спіраллю або праскою небезпечно для тканини (зовні кірка, а всередині сирий поролон із запахом), і як 2–3 повільні «сухі» проходи вакуумною насадкою + турбосушка Dri-Pod дозволяють лягати спати в чистому ліжку вже того ж вечора.",
        ],
        "psych_trigger": (
            "Використай контраст між тривогою очікування («спати на підлозі, сирість у кімнаті») та швидким контрольованим результатом "
            "(«пообідали, почистили, поставили компактну синю сушку — і ввечері вся сім'я відпочиває на повністю сухому дивані»)."
        ),
    },
    {
        "id": "fear_chemistry_velour_odors",
        "title": "Розвінчання страху: «Яку хімію підібрати під запах чи примхливий велюр/авто»",
        "photo_tags": ["velour", "car", "chemistry", "extraction", "mattress"],
        "angles": [
            "Страх зіпсувати сучасний меблевий велюр, «антикіготь» або сидіння авто з підігрівом: чому для них не підходить універсальний лужний порошок, і як ми підбираємо нейтральний pH 7 (Wieberr Neutral Pre-Cleaner або німецький Koch Chemie Pol Star за 150 грн + безкоштовний розпилювач Kwazar), щоб ворс залишився шовковистим без заломів і розводів.",
            "Як прибрати в'їдливий запах у кімнаті, матраці або купленому авто (тварини, тютюн, сирість, дитячі несподіванки), коли ароматизатори безсилі: зв'язка промивки з Chemspec Kill Odor PLUS (100 грн) та обробки повітря озонатором YATO YT-73350 (350 грн/доба або +250 грн до пилососа).",
            "Чому клієнту не потрібно знати хімію напам'ять: розкажи про наші порційні баночки й пакетики зі зрозумілими підказками (куди лити, яка температура води і від чого працює кожен засіб) та чесне правило — якщо застарілий барвник уже змінив колір самої нитки, ми скажемо про це прямо ще до оренди.",
        ],
        "psych_trigger": (
            "Використай ефект спокійної експертності (Authority without Arrogance): коли фахівець бере складність вибору на себе "
            "і видає просте готове рішення під конкретну тканину, мозок миттєво розслабляється і довіряє."
        ),
    },
    {
        "id": "cleaning_lifehacks_kitchen_windows",
        "title": "Практичні лайфхаки по клінінгу дому, сантехніки, кухні, швів плитки та вікон",
        "photo_tags": ["steam", "faucet", "windows", "stain", "home"],
        "angles": [
            "Як без їдкого запаху кислоти й хлору повернути дзеркальний блиск хромованим змішувачам у ванній, душовій кабіні та міжплитковим швам: чому абразивні порошки дряпають хром (після чого білий вапняний наліт сідає вдвічі швидше), а точковий струмінь гарячої пари Kärcher SC 2 EasyFix (400 грн/доба) безпечно вибиває наліт із усіх стиків і кілець навколо крана.",
            "Як відмити застарілий липкий жир на кухонній витяжці, дверцятах духовки та фартусі без задушливої кухонної хімії: робота точковим соплом пароочисника Kärcher SC 2 EasyFix (400 грн/доба або 850 грн у парі з миючим пилососом) + суха мікрофібра.",
            "Лайфхак перших 60 секунд, який рятує 80% диванів удома: чому свіжу пляму можна промокати ТІЛЬКИ білими паперовими рушниками від країв до центру (бо кольорова серветка від вологи сама пускає барвник в оббивку) і тільки прохолодною водою.",
            "Секрет чистих високих вікон, глухих стулок і панорамних лоджій без розводів на сонці й без ризикованого стояння на підвіконні: правило двох проходів роботом Hobot (450 грн/доба, серветки та концентрат RM 503 у комплекті) — перший сухий прохід знімає пил, другий полірує скло.",
        ],
        "psych_trigger": (
            "Використай принцип взаємності (Cialdini Reciprocity): дай настільки практичну й наочну домашню пораду, яку можна застосувати хоч сьогодні, "
            "щоб людина зберегла пост собі й підсвідомо відчула бажання підписатися на корисну сторінку."
        ),
    },
    {
        "id": "rental_vs_cleaning_math",
        "title": "Роздуми та чесна математика: чим оренда на добу краща і дешевша за виклик клінінгу",
        "photo_tags": ["before_after", "home", "fleet", "carpet", "sofa", "dirty_water"],
        "angles": [
            "Спокійні роздуми про сімейний бюджет і приватність: виклик майстрів на один великий диван, дитячий матрац і килим легко тягне на 3 500–4 500 грн, плюс треба підлаштовуватися під чужий графік і пускати сторонніх людей у спальню. Натомість за 600–650 грн за повні 24 години оренди ти у власному темпі перемиваєш усе в домі й ще встигаєш освіжити сидіння в авто.",
            "Чому власноруч почищений диван часто виходить навіть ретельнішим за поспішний виїзд на потік: вдома ніхто не підганяє за часом, можна спокійно дати ензимам Chemspec 15 хвилин подіяти й промити кожен шов стільки разів, доки вода під прозорою насадкою не стане кришталево чистою.",
            "Коли вигідно скооперуватися з батьками або сусідами по під'їзду/вулиці: доба оренди — це повні 24 години (600 грн за Puzzi 8/1 або 650 грн за Sabrina SW15, додаткова порція порошку лише 100 грн), за які реально встигнути оновити меблі і у себе, і в батьківській хаті.",
        ],
        "psych_trigger": (
            "Використай цінове якоріння (Price Anchoring) у поєднанні з потребою в автономії та захисті особистого простору дому (Autonomy & Privacy): "
            "жодного тиску — просто спокійна повага до розумних господарів, які вміють рахувати гроші."
        ),
    },
    {
        "id": "honest_advice_before_unknown_firm",
        "title": "Якщо дуже хочеться замовити клінінг — чому краще спершу звернутися до нас за чесною порадою, ніж до невідомої фірми",
        "photo_tags": ["before_after", "velour", "fleet", "sofa"],
        "angles": [
            "Відвертий пост-роздум: ми принципово працюємо тільки як прокат професійної техніки і НЕ виїжджаємо чистити самі, тому нам немає сенсу вам щось «впарювати». Але ми постійно бачимо, як люди кличуть випадкову невідому фірму за першим оголошенням, а ті миють дорогий диван дешевою лужною хімією для безконтактної автомийки без ополіскувача — і тканина дубіє або йде плямами. Тому навіть якщо у вас немає часу чи здоров'я чистити самостійно і ви точно плануєте кликати майстра — напишіть нам, скиньте фото тканини й плями. Безкоштовно і по-людськи підкажемо, чим це БЕЗПЕЧНО чистити і які 2 питання поставити виконавцю до початку роботи, щоб не зіпсувати меблі.",
            "Чому чесна порада дорожча за рекламу: іноді людина думає, що їй потрібна ціла бригада за 4 000 грн, хоча свіжа пляма чи пожовтілий диван відмивається за годину двома кнопками; а іноді делікатна тканина (наприклад, натуральна віскоза) взагалі боїться вологої екстракції. Розкажи, чому мешканці нашої громади просто скидають фото у Viber за порадою як «своєму знайомому спеціалісту», якому можна довіряти.",
        ],
        "psych_trigger": (
            "Використай найсильніший тригер довіри в нейропсихології — пораду всупереч миттєвій комерційній вигоді (Candor / Advising Against Self-Interest): "
            "коли власник прокату готовий безкоштовно підказати людині, як перевірити стороннього майстра, рекламний бар'єр у мозку читача падає до нуля, і він підписується, щоб не втратити чесного фахівця."
        ),
    },
]

LOCAL_GEO_CONTEXTS = [
    "Дрогобич (квартири у багатоповерхівках і приватні будинки міста) зі згадкою доставки у Трускавець, Стебник, Борислав і Східницю",
    "Дрогобич і Трускавець (сімейні оселі, де цінують чистоту й свіже повітря без зайвої хімії) та сусідні Стебник, Борислав, Східниця",
    "Дрогобич і Стебник (поруч за 10 хвилин — зручно як забрати самовивізом у Дрогобичі, так і замовити під під'їзд) + Трускавець, Борислав, Східниця",
    "Дрогобич і Борислав (життєвий ритм наших сімей, де на вихідних чи після роботи хочеться швидко навести лад удома) + Трускавець, Стебник, Східниця",
    "уся наша Дрогобиччина — від Дрогобича, Стебника й Трускавця до Борислава та Східниці",
]

SUBCONSCIOUS_SUBSCRIBE_HOOKS = [
    "Ненароком дай читачеві відчути цінність підписки через «ефект надійного контакту під рукою»: мовляв, тут на сторінці я регулярно ділюся простими домашніми шпаргалками про тканини й плями без рекламного шуму — залишайтеся з нами, бо такий контакт у своєму місті краще мати збереженим до того, як щось розіллється.",
    "Вплети м'який психологічний гачок підписки через турботу про майбутнє (Future Utility): коли вдома є діти, гості чи улюбленці, добре мати у своїй стрічці живу сторінку місцевого практика з Дрогобича, де завжди підкажуть, чим не зіпсувати річ.",
    "Замість сухого «підпишіться» створи тепле відчуття «свого кола розумних господарів»: якщо вам близький чесний підхід до дому без переплат і пафосу — підписуйтеся й тримайте сторінку поруч, попереду ще багато перевірених побутових розборів.",
    "Заклади підсвідомий імпульс зберегти й підписатися через мікрообіцянку користі: тут я простими словами розбираю реальні домашні ситуації з меблями, кухнею й запахами — підпишіться, щоб корисні підказки не загубилися у стрічці.",
]

MONTHS_NOMINATIVE = {
    1: "січень", 2: "лютий", 3: "березень", 4: "квітень",
    5: "травень", 6: "червень", 7: "липень", 8: "серпень",
    9: "вересень", 10: "жовтень", 11: "листопад", 12: "грудень",
}
MONTHS_GENITIVE = {
    1: "січня", 2: "лютого", 3: "березня", 4: "квітня",
    5: "травня", 6: "червня", 7: "липня", 8: "серпня",
    9: "вересня", 10: "жовтня", 11: "листопада", 12: "грудня",
}
MONTH_ADJ_STEMS = {
    1: "січнев", 2: "лютнев", 3: "березнев", 4: "квітнев",
    5: "травнев", 6: "червнев", 7: "липнев", 8: "серпнев",
    9: "вереснев", 10: "жовтнев", 11: "листопадов", 12: "груднев",
}
WEEKDAYS_UA = ["понеділок", "вівторок", "середа", "четвер", "п'ятниця", "субота", "неділя"]
WEEKDAYS_LOCATIVE = [
    "у понеділок", "у вівторок", "у середу", "у четвер",
    "у п'ятницю", "в суботу", "у неділю",
]


def load_state() -> dict:
    default = {
        "post_count": 0,
        "used_images": [],
        "used_image_hashes": [],
        "recent_rubrics": [],
        "recent_angles": [],
        "recent_openings": [],
        "image_tag_cache": {},
    }
    if STATE_PATH.exists():
        try:
            loaded = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                default.update(loaded)
        except Exception as exc:
            print(f"Попередження: не вдалося прочитати state.json ({exc}), створюємо чистий стан.")
    return default


def save_state(state: dict) -> None:
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def get_calendar_context(now_kyiv: datetime.datetime) -> dict:
    today = now_kyiv.date()
    m = today.month
    wd = today.weekday()
    date_human = f"{today.day} {MONTHS_GENITIVE[m]}"
    month_nom = MONTHS_NOMINATIVE[m]
    weekday_nom = WEEKDAYS_UA[wd]
    weekday_loc = WEEKDAYS_LOCATIVE[wd]

    if m in (12, 1, 2):
        season_note = "зимовий сезон (короткий світловий день, опалення вдома, актуальна швидка сушка меблів)"
    elif m in (3, 4, 5):
        season_note = "весняний сезон оновлення дому, миття вікон та генерального прибирання"
    elif m in (6, 7, 8):
        season_note = "літній сезон (відчинені вікна, пил, активний відпочинок, дачі й салони авто)"
    else:
        season_note = "осінній сезон дощів, вологості та домашнього затишку"

    special_day = ""
    if (m, today.day) == (12, 24):
        special_day = "Сьогодні Святвечір (24 грудня) — тон має бути особливо теплим, спокійним і сімейним, без тиску й метушні."
    elif (m, today.day) == (12, 25):
        special_day = "Сьогодні Різдво Христове (25 грудня) — теплий святковий сімейний настрій без агресивних продажів."
    elif m == 12 and 26 <= today.day <= 30:
        special_day = "Дні між Різдвом і Новим роком — час спокійно освіжити дім після святкових застіль і гостей."
    elif (m, today.day) == (12, 31):
        special_day = "Переддень Нового року (31 грудня) — теплий підсумковий домашній настрій."
    elif (m, today.day) == (1, 1):
        special_day = "Перший день Нового року (1 січня) — спокійний затишний тон без поспіху."
    elif wd in (3, 4):
        special_day = "Кінець робочого тижня — люди якраз планують справи на суботу й неділю."
    elif wd in (5, 6):
        special_day = "Вихідний день — час, коли сім'ї вдома і займаються затишком."

    return {
        "today_iso": today.isoformat(),
        "day": today.day,
        "month": m,
        "year": today.year,
        "date_human": date_human,
        "month_nom": month_nom,
        "weekday_nom": weekday_nom,
        "weekday_loc": weekday_loc,
        "season_note": season_note,
        "special_day": special_day,
    }


def sanitize_privacy(text: str) -> str:
    cleaned = text
    patterns = [
        r"\(\s*ФОП[^)]*\)",
        r"\bФОП\s+[А-ЯІЇЄҐа-яіїєґA-Za-z'\-]+(?:\s+[А-ЯІЇЄҐа-яіїєґA-Za-z'\-]+){0,2}",
        r"\bФОП\b",
        r"\bСобко\b",
        r"\bвул\.\s*[А-ЯІЇЄҐа-яіїєґ0-9,\-\s]+",
        r"\bвулиц[яіюеї]\s+[А-ЯІЇЄҐ][А-ЯІЇЄҐа-яіїєґ'\-]+(?:\s+[0-9А-ЯІЇЄҐа-яіїєґ/\-]+)?",
    ]
    for pat in patterns:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def check_caption_violations(text: str, current_month: int) -> list[str]:
    """Повертає список порушень, якщо AI згенерував чужий місяць, штамп про плед, виїзну хімчистку чи «За вікном»."""
    issues = []
    low = text.lower()

    for m_num, stem in MONTH_ADJ_STEMS.items():
        if m_num != current_month and re.search(rf"\b{stem}[а-яіїєґ]+\b", low):
            issues.append(f"Вжито прикметник чужого місяця ('{stem}*'), хоча зараз {MONTHS_NOMINATIVE[current_month]}.")

    if re.search(r"\bплед[а-яіїєґ]*\b", low) or re.search(r"прикри[а-яіїєґ]+\s+покривал", low):
        issues.append("Вжито заборонений штамп про плед/покривало.")

    first_80 = low[:90].strip()
    if first_80.startswith("за вікном"):
        issues.append("Пост починається зі штампу 'За вікном...'.")

    forbidden_phrases = [
        ("індивідуальний підхід", "кліше 'індивідуальний підхід'"),
        ("24/7", "обіцянка роботи '24/7'"),
        ("наші майстри приїдуть", "хибна обіцянка виїзду майстрів"),
        ("замовте виїзну хімчистку у нас", "хибна обіцянка виїзної хімчистки"),
    ]
    for phrase, reason in forbidden_phrases:
        if phrase in low:
            issues.append(reason)

    if not any(city in low for city in ("дрогобич", "трускавец", "стебник", "борислав", "східниц")):
        issues.append("Не згадано географію Дрогобицької ОТГ.")

    return issues


def discover_gemini_models(gemini_api_key: str) -> list[str]:
    fallback_candidates = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
    ]
    if not gemini_api_key:
        return fallback_candidates
    list_url = f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_api_key}"
    try:
        req = urllib.request.Request(list_url, headers={"User-Agent": "ProCleanAutoPoster/5.1"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            found_flash = []
            found_other = []
            skip_words = ("tts", "image", "embedding", "aqa", "audio", "vision", "veo", "imagen", "robotics", "thinking")
            for m in data.get("models", []):
                methods = m.get("supportedGenerationMethods", [])
                name = m.get("name", "")
                if "generateContent" not in methods or not name.startswith("models/gemini"):
                    continue
                short_name = name.replace("models/", "")
                if any(sw in short_name.lower() for sw in skip_words):
                    continue
                if "flash" in short_name.lower():
                    found_flash.append(short_name)
                else:
                    found_other.append(short_name)
            found_flash.sort(reverse=True)
            found_other.sort(reverse=True)
            combined = found_flash + found_other
            if combined:
                return combined[:5]
    except Exception as exc:
        print(f"Не вдалося отримати список моделей Gemini ({exc}), беремо стандартні.")
    return fallback_candidates


def choose_rubric_and_angle(state: dict, force_index: str = "") -> tuple[dict, str, str, str]:
    post_count = int(state.get("post_count", 0))
    recent_rubrics = state.get("recent_rubrics", [])[-(len(RUBRICS) - 1):]
    recent_angles = set(state.get("recent_angles", [])[-18:])

    if force_index.isdigit():
        r_idx = (int(force_index) - 1) % len(RUBRICS)
        rubric = RUBRICS[r_idx]
    else:
        candidates = [r for r in RUBRICS if r["id"] not in recent_rubrics]
        if not candidates:
            candidates = RUBRICS
        rubric = candidates[0]

    available_angles = [a for a in rubric["angles"] if a not in recent_angles]
    if not available_angles:
        available_angles = rubric["angles"]
    angle = available_angles[0]

    geo_focus = LOCAL_GEO_CONTEXTS[post_count % len(LOCAL_GEO_CONTEXTS)]
    sub_hook = SUBCONSCIOUS_SUBSCRIBE_HOOKS[post_count % len(SUBCONSCIOUS_SUBSCRIBE_HOOKS)]
    return rubric, angle, geo_focus, sub_hook


def infer_tags_from_filename(filename: str) -> set[str]:
    low = filename.lower()
    mapping = {
        "fleet": {"fleet", "puzzi", "sabrina", "dryer", "steam", "windows"},
        "sabrina": {"sabrina", "extraction", "sofa", "mattress"},
        "puzzi": {"puzzi", "extraction", "sofa", "home"},
        "velour": {"velour", "sofa", "extraction", "chemistry"},
        "sofa": {"sofa", "home"},
        "before_after": {"before_after", "sofa", "extraction"},
        "50_50": {"before_after", "sofa", "extraction"},
        "split": {"before_after", "sofa"},
        "sponge": {"sponge", "stain", "extraction", "sofa"},
        "faucet": {"faucet", "steam", "kitchen"},
        "armchair": {"extraction", "puzzi", "sofa", "before_after"},
        "dirty_water": {"dirty_water", "extraction", "sabrina"},
        "oven": {"steam", "kitchen"},
        "steam": {"steam", "kitchen"},
        "sc2": {"steam", "kitchen"},
        "spotter": {"chemistry", "stain"},
        "rm769": {"chemistry", "stain"},
        "blot": {"stain", "sofa"},
        "napkin": {"stain", "sofa"},
        "dryer": {"dryer", "mattress", "sofa"},
        "dripod": {"dryer", "mattress", "sofa", "before_after"},
        "mattress": {"mattress", "dryer"},
        "car": {"car", "velour", "chemistry"},
        "polstar": {"car", "velour", "chemistry"},
        "hobot": {"windows", "home"},
        "window": {"windows", "home"},
        "carpet": {"carpet", "home", "sofa"},
        "mandarins": {"home", "sofa"},
        "living": {"home", "sofa"},
        "home": {"home", "sofa"},
    }
    tags: set[str] = set()
    for key, vals in mapping.items():
        if key in low:
            tags.update(vals)
    return tags


def classify_untagged_image_with_gemini(img_path: Path, gemini_api_key: str) -> list[str]:
    """Одноразово визначає теги для нового фото з телефона (напр. IMG_4512.jpg) і кешує їх у state.json."""
    if not gemini_api_key:
        return ["home", "sofa"]
    try:
        im = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
        im.thumbnail((512, 512))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=75)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")

        prompt = (
            "Визнач, що зображено на цьому фото для прокату клінінгової техніки. "
            "Поверни ЛИШЕ JSON-масив із 2-3 англійських тегів зі списку: "
            "[\"sofa\", \"velour\", \"mattress\", \"carpet\", \"extraction\", \"before_after\", "
            "\"dirty_water\", \"steam\", \"faucet\", \"kitchen\", \"windows\", \"car\", \"dryer\", "
            "\"chemistry\", \"stain\", \"sponge\", \"fleet\", \"home\"]."
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_api_key}"
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inlineData": {"mimeType": "image/jpeg", "data": b64}},
                ]
            }],
            "generationConfig": {"temperature": 0.1, "maxOutputTokens": 80},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            txt = "".join(p.get("text", "") for p in raw["candidates"][0]["content"]["parts"])
            m = re.search(r"\[[^\]]+\]", txt)
            if m:
                parsed = json.loads(m.group(0))
                if isinstance(parsed, list) and parsed:
                    return [str(x).lower() for x in parsed[:4]]
    except Exception:
        pass
    return ["home", "sofa"]


def prepare_feed_ready_image(src_path: Path, out_path: Path) -> None:
    """
    Готує фото під Facebook та Instagram Graph API (допустимі пропорції Instagram: 0.80 .. 1.91):
    - вже готові 1080x1350 (4:5) копіює без зайвого перетискання країв;
    - широкі панорамні фото парку техніки (w/h > 1.25) зберігає в альбомній пропорції (до 1.85:1, ширина до 1440 px), щоб не обрізати прилади по боках;
    - вертикальні/квадратні фото з телефона кадрує у чистий 4:5 (1080x1350).
    """
    raw_img = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    w, h = raw_img.size
    ratio = w / max(1, h)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if (w, h) == (CARD_W, CARD_H):
        raw_img.save(str(out_path), format="JPEG", quality=94, subsampling=0, optimize=True)
        return

    if ratio > 1.25:
        clamped_ratio = min(ratio, 1.85)
        target_w = min(1440, max(1080, w))
        target_h = int(round(target_w / clamped_ratio))
        fitted = ImageOps.fit(raw_img, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    else:
        fitted = ImageOps.fit(raw_img, (CARD_W, CARD_H), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    fitted.save(str(out_path), format="JPEG", quality=94, subsampling=0, optimize=True)


def select_and_prepare_clean_photo(rubric: dict, angle: str, state: dict, gemini_api_key: str) -> tuple[Path, Path, str]:
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    valid_exts = {".jpg", ".jpeg", ".png", ".webp", ".jfif"}
    skip_names = {"daily_smart_card.jpg", "latest_post.jpg"}

    all_photos = sorted(
        p for p in IMAGES_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in valid_exts and p.name.lower() not in skip_names
    )
    if not all_photos:
        raise FileNotFoundError(f"У папці {IMAGES_DIR} немає жодного фото!")

    file_hashes = {}
    unique_photos = []
    seen_hashes = set()
    for p in all_photos:
        h = hashlib.sha1(p.read_bytes()).hexdigest()[:16]
        if h not in seen_hashes:
            seen_hashes.add(h)
            file_hashes[p.name] = h
            unique_photos.append(p)

    used_hashes = list(state.get("used_image_hashes", []))
    max_block = max(1, len(unique_photos) - 2)
    recent_blocked = set(used_hashes[-max_block:]) if len(unique_photos) > 2 else set()

    fresh_pool = [p for p in unique_photos if file_hashes[p.name] not in recent_blocked]
    if not fresh_pool:
        fresh_pool = unique_photos

    wanted_tags = set(rubric.get("photo_tags", []))
    angle_low = angle.lower()
    if "змішувач" in angle_low or "вапнян" in angle_low or "кран" in angle_low:
        wanted_tags.add("faucet")
    if "губк" in angle_low or "ваніш" in angle_low or "фейрі" in angle_low:
        wanted_tags.add("sponge")
    if "вікн" in angle_low or "hobot" in angle_low:
        wanted_tags.add("windows")
    if "dri-pod" in angle_low or "сушк" in angle_low:
        wanted_tags.add("dryer")

    tag_cache = state.setdefault("image_tag_cache", {})

    scored = []
    for idx, p in enumerate(fresh_pool):
        tags = infer_tags_from_filename(p.name)
        if not tags:
            cached = tag_cache.get(p.name)
            if cached:
                tags = set(cached)
            else:
                detected = classify_untagged_image_with_gemini(p, gemini_api_key)
                tag_cache[p.name] = detected
                tags = set(detected)
        overlap = len(tags & wanted_tags)
        real_bonus = 0.25 if "real" in p.name.lower() else 0.0
        scored.append((overlap + real_bonus, -idx, p))

    scored.sort(reverse=True)
    chosen_src = scored[0][2]
    chosen_hash = file_hashes[chosen_src.name]

    prepare_feed_ready_image(chosen_src, PUBLISHED_IMG_PATH)
    size_kb = PUBLISHED_IMG_PATH.stat().st_size // 1024
    with Image.open(PUBLISHED_IMG_PATH) as out_im:
        ow, oh = out_im.size
    print(f"Обрано живе фото: {chosen_src.name} -> {PUBLISHED_REL_PATH} ({ow}x{oh}, {size_kb} KB)")
    return chosen_src, PUBLISHED_IMG_PATH, chosen_hash


def describe_photo_hint(photo_name: str) -> str:
    low = photo_name.lower()
    if "faucet" in low:
        return "На фото — реальне порівняння «ДО / ПІСЛЯ ПАРИ» хромованого змішувача у ванній (ліворуч білий вапняний наліт, праворуч чистий блискучий метал після пароочисника)."
    if "sponge_foam_vs_extractor" in low:
        return "На фото — наочне порівняння: ліворуч кухонна губка розмазує мильну піну по плямі, праворуч прозора насадка миючого екстрактора витягує темний бруд із глибини тканини."
    if "corner_sofa_dripod" in low:
        return "На фото — реальний кутовий диван «ДО ЧИСТКИ» та «ПІСЛЯ + СУШКА DRI-POD», де зверху на чистому дивані працює компактна синя турбосушка."
    if "white_sofa_sabrina_before_after" in low:
        return "На фото — реальний світлий диван «ДО ЧИСТКИ» поруч із синім екстрактором Sabrina SW15 та «ПІСЛЯ ЧИСТКИ» (світла чиста оббивка)."
    if "classic_sofa_before_after" in low:
        return "На фото — реальний домашній візерунчастий диван «ДО ЧИСТКИ» (з жовтизною) та «ПІСЛЯ ЧИСТКИ» (свіжа світла тканина)."
    if "before_after" in low or "50_50" in low or "split" in low:
        return "На фото — реальна різниця «До / Після» самостійної чистки м'яких меблів екстрактором."
    if "dirty_water" in low:
        return "На фото — реальний бак екстрактора з темною брудною водою, витягнутою з домашніх меблів."
    if "fleet" in low:
        return "На фото — реальний парк техніки PRO-CLEAN RENT у Дрогобичі (миючі пилососи, пароочисник, турбосушка, робот для вікон)."
    return f"Живе фото без рекламних банерів ({photo_name})."


def generate_soulful_caption(
    rubric: dict,
    angle: str,
    geo_focus: str,
    sub_hook: str,
    cal: dict,
    chosen_photo_name: str,
    recent_openings: list[str],
    gemini_api_key: str,
) -> str:
    recent_openings_block = (
        "\n".join(f"  - «{op}»" for op in recent_openings[-6:])
        if recent_openings else "  (ще немає попередніх зачинів)"
    )
    photo_hint = describe_photo_hint(chosen_photo_name)

    base_prompt = f"""{BUSINESS_CONTEXT}

ТОЧНИЙ КАЛЕНДАРНИЙ ФАКТ СЬОГОДНІ (ПЕРЕВІР ПЕРЕД НАПИСАННЯМ!):
- Сьогоднішня дата: {cal['date_human']} {cal['year']} року.
- День тижня: {cal['weekday_nom']} ({cal['weekday_loc']}).
- Поточний місяць: {cal['month_nom'].upper()} (СУВОРО ЗАБОРОНЕНО називати будь-який інший місяць чи прикметник іншого місяця!).
- Сезонний фон: {cal['season_note']}
{f"- Особливість дня: {cal['special_day']}" if cal['special_day'] else ""}

СЬОГОДНІШНЯ РУБРИКА: {rubric['title']}
КОНКРЕТНИЙ СЮЖЕТ ДОПИСУ: {angle}
ЩО ЗОБРАЖЕНО НА ПРИКРІПЛЕНОМУ ФОТО: {photo_hint}
ЛОКАЛЬНИЙ ФОКУС ГЕОГРАФІЇ: {geo_focus}
НЕЙРОПСИХОЛОГІЧНИЙ ПРИЙОМ: {rubric['psych_trigger']}
ПІДСВІДОМИЙ ГАЧОК НА ПІДПИСКУ: {sub_hook}

ОСТАННІ ПЕРШІ РЕЧЕННЯ ПОПЕРЕДНІХ ПОСТІВ (НЕ ПОВТОРЮЙ СХОЖІ КОНСТРУКЦІЇ!):
{recent_openings_block}

НАПИШИ ДУШЕВНИЙ, ЖИВИЙ І ЦІКАВИЙ ПОСТ ДЛЯ FACEBOOK ТА INSTAGRAM ЗА ТАКИМИ ПРАВИЛАМИ:
1. ЖИВИЙ ЛЮДСЬКИЙ ГОЛОС: пиши тепло, щиро й по-людськи від першої особи («часто бачу», «вчора питали», «скажу чесно з досвіду»), ніби ти порядний місцевий фахівець із Дрогобича, який розмовляє з добрими сусідами за чашкою чаю. Жодного пафосу, капслоку й рекламних гасел.
2. СИЛЬНИЙ ПЕРШИЙ АБЗАЦ (1–2 короткі речення): одразу зачепи живою домашньою сценою, парадоксальною думкою або знайомим сімейним моментом, щоб людина зупинила стрічку й натиснула «Більше». КАТЕГОРИЧНО НЕ починай зі слів «За вікном...» чи опису градусів погоди!
3. ПРИРОДНА АКТУАЛЬНІСТЬ (ДАТА/ДЕНЬ + ГЕОГРАФІЯ): органічно, ненав'язливо вплети у текст сьогоднішній день тижня або число ({cal['date_human']} / {cal['weekday_nom']}) та локальну географію (Дрогобич, Трускавець, Стебник, Борислав, Східниця) — не як штучний звіт синоптика, а як живу частину розповіді чи планування домашніх справ.
4. КОРИСТЬ І КОНКРЕТИКА: розкрий обраний сюжет простою мовою з точними деталями (реальна фізика/хімія тканини чи поверхні без заумних термінів + точна ціна відповідної техніки чи порційної хімії в гривнях із нашого прайсу). Якщо на фото є порівняння «До / Після», можеш природно одним штрихом звернути увагу на різницю на фото. Не вивалюй увесь прайс-лист одразу — називай лише ті 1–2 прилади й засоби, які стосуються сьогоднішньої теми!
5. ПІДСВІДОМЕ СПОНУКАННЯ ПІДПИСАТИСЯ: м'яко й природно інтегруй обраний гачок підписки перед контактами, щоб читач сам захотів підписатися на сторінку й не загубити чесного місцевого порадника.
6. КОРОТКИЙ ТЕПЛИЙ ФІНАЛ З КОНТАКТАМИ:
   Напишіть або зателефонуйте (09:00–19:00) — підкажемо чесно під вашу ситуацію:
   Тел / Viber / Telegram / WhatsApp: 098 521 02 04
   Калькулятор оренди та всі умови: https://proclean-drohobych.netlify.app
7. У кінці 4–6 локальних хештегів в один рядок: #дрогобич #трускавець #стебник #борислав #східниця #procleanrent
8. ФОРМАТУВАННЯ: розділяй абзаци порожнім рядком для легкого читання з телефона, максимум 1–2 доречні стримані емодзі на весь текст (або взагалі без них), НЕ використовуй символи ** або ###. Обсяг: 950–1450 символів. Поверни ЛИШЕ готовий чистий текст поста.
"""

    if gemini_api_key:
        models = discover_gemini_models(gemini_api_key)
        prompt_to_send = base_prompt

        for attempt in range(2):
            for model_name in models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_api_key}"
                payload = {
                    "contents": [{"parts": [{"text": prompt_to_send}]}],
                    "generationConfig": {"temperature": 0.78, "maxOutputTokens": 1400},
                }
                req = urllib.request.Request(
                    url,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=35) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        parts = data["candidates"][0]["content"]["parts"]
                        text = "".join(p.get("text", "") for p in parts).strip()
                        text = text.replace("**", "").replace("###", "").replace("##", "")
                        text = sanitize_privacy(text)

                        if len(text) < 250:
                            continue

                        violations = check_caption_violations(text, cal["month"])
                        if not violations:
                            print(f"Живий душевний текст успішно згенеровано та перевірено ({model_name})!")
                            return text

                        print(f"Перевірка якості зловила зауваження ({violations}), коригуємо...")
                        prompt_to_send = (
                            base_prompt
                            + "\n\nУВАГА! У попередній чернетці були такі помилки, виправ їх обов'язково:\n- "
                            + "\n- ".join(violations)
                        )
                        break
                except Exception as exc:
                    print(f"Модель {model_name} тимчасово недоступна ({exc}), пробуємо резервну...")

    return sanitize_privacy(build_soulful_fallback(cal))


def build_soulful_fallback(cal: dict) -> str:
    return (
        f"Буває, дивишся {cal['weekday_loc']}, {cal['date_human']}, на улюблений домашній диван після сімейного вечора — "
        f"і рука сама тягнеться швиденько затерти свіжу пляму губкою з засобом для посуду або «Ванішем».\n\n"
        f"З досвіду скажу чесно: саме ця перша хвилина найчастіше псує тканину. Гаряча вода «запікає» білок у волокнах, "
        f"а побутова піна без вакуумної витяжки висихає всередині липкою плівкою, яка вже за тиждень притягує темний пил. "
        f"Набагато безпечніше просто промокнути місце сухим білим паперовим рушником без тертя, а бруд із глибини поролону спокійно витягнути водою й вакуумом.\n\n"
        f"Для цього не обов'язково переплачувати кілька тисяч гривень виїзним бригадам. У PRO-CLEAN RENT ми здаємо професійний "
        f"миючий пилосос Kärcher Puzzi 8/1 на повну добу за 600 грн (перша порція засобу RM 760 уже в комплекті). "
        f"На корпусі буквально дві кнопки — за 2 хвилини при видачі все показую простою мовою, а за один день удома у Дрогобичі, Трускавці, Стебнику, Бориславі чи Східниці можна без поспіху освіжити всі меблі й матраци.\n\n"
        f"Підписуйтеся на сторінку, щоб прості домашні підказки та чесний порадник по тканинах завжди були під рукою у потрібний момент.\n\n"
        f"Тел / Viber / Telegram / WhatsApp (09:00–19:00): 098 521 02 04\n"
        f"Калькулятор оренди та умови: https://proclean-drohobych.netlify.app\n\n"
        f"#дрогобич #трускавець #стебник #борислав #східниця #procleanrent"
    )


def commit_and_push_updates(paths_to_add: list[str], commit_msg: str) -> bool:
    try:
        subprocess.run(["git", "config", "user.name", "github-actions[bot]"], check=True)
        subprocess.run(["git", "config", "user.email", "github-actions[bot]@users.noreply.github.com"], check=True)
        subprocess.run(["git", "add"] + paths_to_add, check=True)
        diff_chk = subprocess.run(["git", "diff", "--cached", "--quiet"])
        if diff_chk.returncode == 0:
            return True
        subprocess.run(["git", "commit", "-m", commit_msg], check=True)
        subprocess.run(["git", "pull", "--rebase"], check=False)
        subprocess.run(["git", "push"], check=True)
        print(f"Оновлено у GitHub ({', '.join(paths_to_add)}). Чекаємо 5 с на оновлення CDN...")
        time.sleep(5)
        return True
    except Exception as exc:
        print(f"Попередження git push ({exc}).")
        return False


def publish_to_facebook_page_binary(page_id: str, access_token: str, local_image_path: str, caption: str) -> dict:
    endpoint = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{page_id}/photos"
    boundary = f"----ProCleanBoundary{uuid.uuid4().hex}"

    img_bytes = Path(local_image_path).read_bytes()
    body = io.BytesIO()
    for field_name, field_val in [("caption", caption), ("access_token", access_token)]:
        body.write(f"--{boundary}\r\n".encode("utf-8"))
        body.write(f'Content-Disposition: form-data; name="{field_name}"\r\n\r\n'.encode("utf-8"))
        body.write(field_val.encode("utf-8"))
        body.write(b"\r\n")

    body.write(f"--{boundary}\r\n".encode("utf-8"))
    body.write(b'Content-Disposition: form-data; name="source"; filename="proclean_live_photo.jpg"\r\n')
    body.write(b"Content-Type: image/jpeg\r\n\r\n")
    body.write(img_bytes)
    body.write(f"\r\n--{boundary}--\r\n".encode("utf-8"))

    req = urllib.request.Request(
        endpoint,
        data=body.getvalue(),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_json = exc.read().decode("utf-8", errors="replace")
        print(f"Детальна відповідь Facebook API (HTTP {exc.code}): {err_json}")
        raise


def publish_to_instagram_business(ig_user_id: str, access_token: str, image_url: str, caption: str) -> dict:
    create_url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{ig_user_id}/media"
    create_data = urllib.parse.urlencode({
        "image_url": image_url,
        "caption": caption,
        "access_token": access_token,
    }).encode("utf-8")
    req1 = urllib.request.Request(create_url, data=create_data, method="POST")
    try:
        with urllib.request.urlopen(req1, timeout=35) as resp1:
            container_info = json.loads(resp1.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_json = exc.read().decode("utf-8", errors="replace")
        print(f"Детальна відповідь Instagram Media API (HTTP {exc.code}): {err_json}")
        raise

    creation_id = container_info["id"]
    print(f"Instagram медіа-контейнер створено ({creation_id}). Чекаємо 10 с на обробку...")
    time.sleep(10)

    publish_url = f"https://graph.facebook.com/{GRAPH_API_VERSION}/{ig_user_id}/media_publish"
    publish_data = urllib.parse.urlencode({
        "creation_id": creation_id,
        "access_token": access_token,
    }).encode("utf-8")
    req2 = urllib.request.Request(publish_url, data=publish_data, method="POST")
    try:
        with urllib.request.urlopen(req2, timeout=35) as resp2:
            return json.loads(resp2.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_json = exc.read().decode("utf-8", errors="replace")
        print(f"Детальна відповідь Instagram Publish API (HTTP {exc.code}): {err_json}")
        raise


def main() -> None:
    now_kyiv = datetime.datetime.now(KYIV_TZ)
    cal = get_calendar_context(now_kyiv)
    state = load_state()

    force_idx = os.environ.get("FORCE_TOPIC_INDEX", "").strip()
    dry_run = os.environ.get("DRY_RUN", "").strip().lower() in ("1", "true", "yes")
    enable_ig = os.environ.get("ENABLE_INSTAGRAM", "true").strip().lower() not in ("0", "false", "no")

    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    fb_page_id = (os.environ.get("FB_PAGE_ID") or os.environ.get("FACEBOOK_PAGE_ID") or "").strip()
    ig_user_id = (
        os.environ.get("IG_USER_ID")
        or os.environ.get("IG_ACCOUNT_ID")
        or os.environ.get("IG_BUSINESS_ID")
        or ""
    ).strip()
    meta_token = (
        os.environ.get("META_PAGE_ACCESS_TOKEN")
        or os.environ.get("META_ACCESS_TOKEN")
        or ""
    ).strip()
    github_repo = os.environ.get("GITHUB_REPOSITORY", "procleanrentua-wq/proclean-autoposter").strip()
    branch = os.environ.get("GITHUB_REF_NAME", "main").strip()

    rubric, angle, geo_focus, sub_hook = choose_rubric_and_angle(state, force_idx)
    chosen_src, out_photo_path, chosen_hash = select_and_prepare_clean_photo(rubric, angle, state, gemini_key)

    print(f"=== PRO-CLEAN RENT AutoPoster v5.1 | {cal['date_human']} {cal['year']} ({cal['weekday_nom']}, {now_kyiv.strftime('%H:%M')} Kyiv) ===")
    print(f"Рубрика: {rubric['title']}")
    print(f"Фото: {chosen_src.name}")

    caption = generate_soulful_caption(
        rubric=rubric,
        angle=angle,
        geo_focus=geo_focus,
        sub_hook=sub_hook,
        cal=cal,
        chosen_photo_name=chosen_src.name,
        recent_openings=state.get("recent_openings", []),
        gemini_api_key=gemini_key,
    )

    print("\n=== ЗГЕНЕРОВАНИЙ ТЕКСТ ПОСТА ===\n")
    print(caption)
    print("\n================================\n")

    first_sentence = caption.split("\n")[0].strip()[:140]
    state["post_count"] = int(state.get("post_count", 0)) + 1
    state.setdefault("used_images", []).append(chosen_src.name)
    state["used_images"] = state["used_images"][-50:]
    state.setdefault("used_image_hashes", []).append(chosen_hash)
    state["used_image_hashes"] = state["used_image_hashes"][-50:]
    state.setdefault("recent_rubrics", []).append(rubric["id"])
    state["recent_rubrics"] = state["recent_rubrics"][-14:]
    state.setdefault("recent_angles", []).append(angle)
    state["recent_angles"] = state["recent_angles"][-25:]
    state.setdefault("recent_openings", []).append(first_sentence)
    state["recent_openings"] = state["recent_openings"][-14:]
    save_state(state)

    if dry_run:
        print("DRY_RUN=true — тестовий прогін завершено успішно без публікації в соцмережі.")
        return

    if not meta_token or not fb_page_id:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            raise RuntimeError("Не знайдено секретів META_PAGE_ACCESS_TOKEN або FB_PAGE_ID у GitHub Secrets!")
        print("Локальний запуск завершено (секрети Meta не передані).")
        return

    pushed = False
    if os.environ.get("GITHUB_ACTIONS") == "true":
        pushed = commit_and_push_updates(
            [PUBLISHED_REL_PATH, STATE_REL_PATH],
            f"AutoPost v5.1 ({cal['today_iso']}): {rubric['id']} + {chosen_src.name}",
        )

    cache_bust = int(time.time())
    if pushed:
        image_url = f"https://raw.githubusercontent.com/{github_repo}/{branch}/{PUBLISHED_REL_PATH}?v={cache_bust}"
    else:
        src_rel = chosen_src.relative_to(BASE_DIR).as_posix()
        image_url = f"https://raw.githubusercontent.com/{github_repo}/{branch}/{urllib.parse.quote(src_rel)}?v={cache_bust}"

    errors = []

    if fb_page_id:
        print(f"Публікуємо живе фото на сторінку Facebook ({fb_page_id})...")
        try:
            fb_res = publish_to_facebook_page_binary(fb_page_id, meta_token, str(out_photo_path), caption)
            print("Успішно опубліковано у Facebook! ID:", fb_res.get("id"))
        except Exception as exc:
            errors.append(f"Facebook: {exc}")

    if enable_ig and ig_user_id:
        print(f"Публікуємо живе фото в Instagram Business ({ig_user_id})...")
        try:
            ig_res = publish_to_instagram_business(ig_user_id, meta_token, image_url, caption)
            print("Успішно опубліковано в Instagram! ID:", ig_res.get("id"))
        except Exception as exc:
            errors.append(f"Instagram: {exc}")

    if errors:
        print("\nВиникли помилки під час публікації:")
        for err in errors:
            print(" -", err)
        sys.exit(1)


if __name__ == "__main__":
    main()