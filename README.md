# Оновлення автопостера PRO-CLEAN RENT v5.1 (з новою базою живих фото та порівнянь «До / Після»)

У цьому пакеті зібрано **29 унікальних кадрів** (майже місяць щоденного автопостингу без жодного повтору!), включаючи відредаговані, вирівняні за кольором, об'єднані в пари «До / Після» та лаконічно підписані фото з твого архіву (без рекламних банерів і кричущих жовтих плашок), оновлений `autopost.py`, пам'ять `state.json` і розклад **1 раз на добу у вечірній прайм-тайм Дрогобицької ОТГ (`18:30–19:30` за Києвом)**.

## Крок 1. Заміни файли в репозиторії на GitHub (2 хвилини)

1. Відкрий свій репозиторій: `https://github.com/procleanrentua-wq/proclean-autoposter`
2. **Видали стару папку `images/`**: зайди в папку `images/` на GitHub → натисни три крапки `...` справа зверху → **Delete directory** → **Commit changes** (щоб старі 7 файлів `.jfif` та `daily_smart_card.jpg` більше не крутилися).
3. Розпакуй архів **`PRO_CLEAN_RENT_GitHub_AutoPoster_v5.zip`** на комп'ютері.
4. На головній сторінці репозиторію натисни **Add file** → **Upload files**, перетягни вміст розпакованої папки (`autopost.py`, `state.json`, `README.md`, папку `images/` із 29 фото та папку `.github/workflows/main.yml`) і натисни **Commit changes**.
   *Примітка: якщо браузер на GitHub не перетягує приховану папку `.github`, відкрий на GitHub файл `.github/workflows/main.yml`, натисни значок олівця (Edit) і заміни його текстом із нового `main.yml` з архіву.*

**Як додавати нові фото пізніше:** просто закидай будь-які живі фото з телефона (`.jpg`, `.jpeg`, `.png`, `.webp`) у папку `images/` на GitHub — скрипт сам розпізнає сюжет, підготує пропорції для Facebook та Instagram без обрізання важливих деталей і поставить у чергу без повторів.

## Крок 2. Онови токен Facebook після зміни пароля так, щоб він був БЕЗСТРОКОВИМ (3 хвилини)

Після зміни пароля у Facebook злетів лише один ключ — **`META_PAGE_ACCESS_TOKEN`** (`GEMINI_API_KEY`, `FB_PAGE_ID` та `IG_USER_ID` змінювати **не потрібно**). Щоб новий токен сторінки мав статус **`Never` (Ніколи не закінчується)**, виконай цю послідовність:

1. Відкрий [Graph API Explorer](https://developers.facebook.com/tools/explorer/) під своїм оновленим паролем Facebook.
2. У колонці праворуч:
   - У полі **Meta App** обери свій додаток (`ProClean AutoPoster`).
   - У полі **User or Page** спочатку обери **User Token** (Токен користувача).
   - Перевір, щоб у списку **Permissions** були дозволи:
     - `pages_show_list`
     - `pages_manage_posts`
     - `pages_read_engagement`
     - `instagram_basic`
     - `instagram_content_publish`
   - Натисни синю кнопку **Generate Access Token** і підтвердь доступ для сторінки `ProClean Дрогобич` та Instagram `@proclean.rent.ua`.
3. Зроби токен сторінки безстроковим:
   - Біля щойно створеного токена натисни синій кружечок **`(i)`** → **Open in Access Token Tool**.
   - Унизу сторінки натисни синю кнопку **Extend Access Token** і скопіюй отриманий довгий токен (це 60-денний User Token).
   - Повернися на вкладку **Graph API Explorer**, встав цей скопійований токен у поле **Access Token** праворуч, а в рядку запиту зверху впиши:
     `me/accounts?fields=name,id,access_token`
     і натисни **Submit**.
   - У відповіді JSON знайди свою сторінку `ProClean Дрогобич` і скопіюй значення з поля **`"access_token"`** саме всередині об'єкта сторінки (якщо натиснути `(i)` біля нього — у рядку *Expires* буде вказано **`Never` / Ніколи**).

## Крок 3. Онови `META_PAGE_ACCESS_TOKEN` у GitHub Secrets і запусти тест (1 хвилина)

1. У репозиторії `procleanrentua-wq/proclean-autoposter` відкрий **Settings** → зліва **Secrets and variables** → **Actions**.
2. Біля секрету **`META_PAGE_ACCESS_TOKEN`** натисни значок олівця (**Update**), встав новий безстроковий токен сторінки і натисни **Update secret**.
3. Перейди у вкладку **Actions** → зліва обери **PRO-CLEAN RENT AutoPoster 1x Daily (Evening Prime Drohobych)** → праворуч натисни **Run workflow**:
   - Якщо хочеш спершу лише перевірити згенерований текст у логах без публікації — впиши `true` у поле `dry_run`.
   - Якщо хочеш одразу опублікувати свіжий пост у Facebook та Instagram (або тільки у Facebook, виставивши `enable_instagram = false`) — натисни зелену кнопку **Run workflow**.