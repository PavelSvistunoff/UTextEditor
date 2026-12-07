<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="uk_UA">
<context>
    <name>EditorWidget</name>
    <message><source>Replace "{original}" with "{replacement}"</source><translation>Замінити "{original}" на "{replacement}"</translation></message>
    <message><source>Ignore</source><translation>Ігнорувати</translation></message>
</context>
<context>
    <name>AIContextDisclosure</name>
    <message>
        <source>AI context and destination</source>
        <translation>Контекст і адреса ШІ</translation>
    </message>
    <message>
        <source>AI requests can send document text, writing instructions, project outlines, reference notes, and associated character information to %1. The destination may be remote. Requests and responses may also appear in this session's AI diagnostics. Allow AI context to be sent to this destination?</source>
        <translation>Запити до ШІ можуть надсилати до %1 текст документів, письменницькі вказівки, плани проєкту, довідкові нотатки та відомості про пов’язаних персонажів. Ця адреса може бути віддаленою. Запити та відповіді також можуть відображатися в діагностиці ШІ поточного сеансу. Дозволити надсилання контексту ШІ на цю адресу?</translation>
    </message>
    <message><source>Allow</source><translation>Дозволити</translation></message>
    <message><source>Not now</source><translation>Не зараз</translation></message>
</context>
<context>
    <name>AnalysisWindow</name>
    <message>
        <location filename="../app/ui/analysis_window.py" line="17"/>
        <source>Model output is untrusted analysis; it has not changed any document.</source>
        <translation>Результат моделі — неперевірений аналіз; документ не змінено.</translation>
    </message>
</context>
<context>
    <name>AutoWriterDialog</name>
    <message><source>Review retrieved manuscript passages before each scene request</source><translation>Переглядати знайдені уривки рукопису перед запитом для кожної сцени</translation></message>
    <message><source>Use embeddings for manuscript retrieval (separate destination confirmation)</source><translation>Використовувати векторизацію для пошуку в рукописі (окреме підтвердження адреси)</translation></message>
    <message><source>This project currently has %1 scenes. Auto-writer creates a snapshot and lets you review generated drafts before applying selected scenes together.</source><translation>У проєкті зараз %1 сцен. Автопис створює знімок і дає змогу переглянути створені чернетки перед спільним застосуванням вибраних сцен.</translation></message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="20"/>
        <source>Auto-writer</source>
        <translation>Автоматичне написання</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="24"/>
        <source>This project currently has %1 scenes. Auto-writer uses the configured model, project outline, and reference notes. It first creates a complete local revision snapshot. All generated scene changes are applied together only after every result is ready.</source>
        <translation>У проєкті зараз %1 сцен. Автоматичне написання використовує налаштовану модель, план проєкту й довідкові нотатки. Спочатку створюється повний знімок редакції. Усі зміни сцен застосовуються разом, лише коли готові всі результати.</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="29"/>
        <source>Write empty scenes only</source>
        <translation>Заповнювати лише порожні сцени</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="30"/>
        <source>Refine every scene</source>
        <translation>Редагувати всі сцени</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="33"/>
        <source>Optional guidance: style, voice, point of view, pacing, or goals.</source>
        <translation>Додаткові вказівки: стиль, голос, точка зору, темп або цілі.</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="40"/>
        <source>Start Auto-writer</source>
        <translation>Почати автоматичне написання</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="41"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="46"/>
        <source>Task</source>
        <translation>Завдання</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="47"/>
        <source>Writing instructions</source>
        <translation>Вказівки щодо тексту</translation>
    </message>
</context>
<context>
    <name>AutoWriterProgressDialog</name>
    <message><source>Each draft appears as soon as it is complete. Review the drafts before applying selected scenes together.</source><translation>Кожна чернетка з’являється після завершення. Перегляньте чернетки перед спільним застосуванням вибраних сцен.</translation></message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="62"/>
        <source>Auto-writer progress</source>
        <translation>Перебіг автоматичного написання</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="66"/>
        <source>Preparing the project snapshot…</source>
        <translation>Підготовка знімка проєкту…</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="70"/>
        <source>Completed scene drafts will appear here.</source>
        <translation>Тут з’являтимуться готові чернетки сцен.</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="73"/>
        <source>Cancel Auto-writer</source>
        <translation>Скасувати автоматичне написання</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="79"/>
        <source>Each draft appears as soon as it is complete. Drafts are applied to the project together only after every scene succeeds.</source>
        <translation>Кожна чернетка з’являється одразу після створення. Чернетки буде застосовано до проєкту разом, лише якщо успішно створено всі сцени.</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="88"/>
        <source>Completed scene %1 of %2: %3</source>
        <translation>Завершено сцену %1 із %2: %3</translation>
    </message>
    <message>
        <location filename="../app/ui/auto_writer_dialog.py" line="102"/>
        <source>Close</source>
        <translation>Закрити</translation>
    </message>
</context>
<context>
    <name>CharacterDialog</name>
    <message><source>Conflicting change in %1 for %2: expected %3; projection has %4. The change was not projected.</source><translation>Суперечлива зміна в %1 для %2: очікувалось %3, у проєкції вже є %4. Зміну не враховано.</translation></message>
    <message><source>Excerpt sent: first %1 of %2 characters. Evidence must come from that excerpt.</source><translation>Надсилаються перші %1 з %2 символів. Доказ має походити з цього уривка.</translation></message>
    <message><source>Projected state in manuscript order (not verified story time):</source><translation>Проєкція стану за порядком рукопису (не підтверджена хронологія сюжету):</translation></message>
    <message><source>Ungrouped scene order is provisional.</source><translation>Порядок сцен поза розділами попередній.</translation></message>
    <message><source>Profile save failed</source><translation>Не вдалося зберегти профіль</translation></message>
    <message><source>Open Associated Scene…</source><translation>Відкрити пов’язану сцену…</translation></message>
    <message><source>The project or this profile changed. Your edits remain here so you can copy them before closing.</source><translation>Проєкт або цей профіль змінився. Ваші зміни залишаються тут, щоб ви могли скопіювати їх перед закриттям.</translation></message>
    <message><source>Project busy</source><translation>Проєкт зайнятий</translation></message>
    <message><source>Wait for the current project operation before saving this profile.</source><translation>Дочекайтеся завершення поточної операції проєкту, перш ніж зберігати профіль.</translation></message>
    <message>
        <source>Current recorded state:</source>
        <translation>Поточний записаний стан:</translation>
    </message>
    <message>
        <source>No character state changes recorded.</source>
        <translation>Змін стану персонажа не записано.</translation>
    </message>
    <message>
        <source>Scene history:</source>
        <translation>Історія сцен:</translation>
    </message>
    <message>
        <source>Generating suggestions…</source>
        <translation>Створення пропозицій…</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="28"/>
        <source>Character Profile</source>
        <translation>Профіль персонажа</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="39"/>
        <source>Full name</source>
        <translation>Повне ім’я</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="40"/>
        <source>Display name</source>
        <translation>Ім’я для показу</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="41"/>
        <source>Aliases (one per line)</source>
        <translation>Псевдоніми (по одному в рядку)</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="42"/>
        <source>Role</source>
        <translation>Роль</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="43"/>
        <source>Description</source>
        <translation>Опис</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="44"/>
        <source>Identity</source>
        <translation>Особисті дані</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="50"/>
        <source>One goal per line: description | active/completed/abandoned/blocked | priority 1–5 | notes</source>
        <translation>Одна ціль у рядку: опис | active/completed/abandoned/blocked | пріоритет 1–5 | нотатки</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="54"/>
        <source>Primary motivation</source>
        <translation>Головна мотивація</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="55"/>
        <source>Goals (one per line)</source>
        <translation>Цілі (по одній у рядку)</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="56"/>
        <source>Personality traits</source>
        <translation>Риси характеру</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="57"/>
        <source>Knowledge and secrets (kind: statement)</source>
        <translation>Знання й таємниці (категорія: твердження)</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="58"/>
        <source>Arc notes (field: value)</source>
        <translation>Нотатки про арку (поле: значення)</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="66"/>
        <source>Secondary motivations</source>
        <translation>Другорядні мотивації</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="67"/>
        <source>Desires</source>
        <translation>Бажання</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="68"/>
        <source>Needs</source>
        <translation>Потреби</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="69"/>
        <source>Obstacles</source>
        <translation>Перешкоди</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="70"/>
        <source>Risks they accept</source>
        <translation>Ризики, на які погоджується</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="71"/>
        <source>Things they refuse to do</source>
        <translation>Те, чого не робитиме</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="72"/>
        <source>Internal conflicts</source>
        <translation>Внутрішні конфлікти</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="73"/>
        <source>Story</source>
        <translation>Історія</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="79"/>
        <source>Age</source>
        <translation>Вік</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="79"/>
        <source>Occupation</source>
        <translation>Заняття</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="80"/>
        <source>Origin and culture</source>
        <translation>Походження й культура</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="81"/>
        <source>Appearance</source>
        <translation>Зовнішність</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="81"/>
        <source>Formative history</source>
        <translation>Визначальні події минулого</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="82"/>
        <source>Status and affiliations</source>
        <translation>Суспільний статус і належність</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="83"/>
        <source>Strengths</source>
        <translation>Сильні сторони</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="83"/>
        <source>Weaknesses</source>
        <translation>Слабкі сторони</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="84"/>
        <source>Fears</source>
        <translation>Страхи</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="84"/>
        <source>Values and beliefs</source>
        <translation>Цінності й переконання</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="85"/>
        <source>Habits</source>
        <translation>Звички</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="85"/>
        <source>Emotional triggers</source>
        <translation>Емоційні подразники</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="86"/>
        <source>Contradictions</source>
        <translation>Суперечності</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="86"/>
        <source>Speech patterns</source>
        <translation>Особливості мовлення</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="87"/>
        <source>Attitudes</source>
        <translation>Ставлення</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="98"/>
        <source>Background and personality</source>
        <translation>Передісторія й характер</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="102"/>
        <source>Relationships</source>
        <translation>Зв’язки</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="105"/>
        <source>Scene development</source>
        <translation>Розвиток у сценах</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="109"/>
        <source>Save</source>
        <translation>Зберегти</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="110"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="148"/>
        <source>Invalid goal</source>
        <translation>Некоректна ціль</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="148"/>
        <source>Use a supported goal status and a priority from 1 to 5.</source>
        <translation>Укажіть припустимий стан цілі та пріоритет від 1 до 5.</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="158"/>
        <source>Invalid knowledge entry</source>
        <translation>Некоректний запис про знання</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="158"/>
        <source>Use a supported category followed by &apos;: &apos; and a statement.</source>
        <translation>Укажіть припустиму категорію, двокрапку й твердження.</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="166"/>
        <source>Invalid arc note</source>
        <translation>Некоректна нотатка про арку</translation>
    </message>
    <message>
        <location filename="../app/ui/character_dialog.py" line="166"/>
        <source>Use a supported arc field followed by &apos;: &apos; and a value.</source>
        <translation>Укажіть припустиме поле арки, двокрапку й значення.</translation>
    </message>
    <message>
        <source>Add Relationship…</source>
        <translation>Додати зв’язок…</translation>
    </message>
    <message>
        <source>Edit Relationship…</source>
        <translation>Редагувати зв’язок…</translation>
    </message>
    <message>
        <source>Remove Relationship</source>
        <translation>Видалити зв’язок</translation>
    </message>
    <message>
        <source>Character relationship</source>
        <translation>Зв’язок персонажа</translation>
    </message>
    <message>
        <source>Related character:</source>
        <translation>Пов’язаний персонаж:</translation>
    </message>
    <message>
        <source>Remove relationship</source>
        <translation>Видалити зв’язок</translation>
    </message>
    <message>
        <source>Remove this directed relationship?</source>
        <translation>Видалити цей спрямований зв’язок?</translation>
    </message>
    <message>
        <source>Fill Empty Fields with AI…</source>
        <translation>Заповнити порожні поля за допомогою ШІ…</translation>
    </message>
    <message>
        <source>AI unavailable</source>
        <translation>ШІ недоступний</translation>
    </message>
    <message>
        <source>Enable AI in settings before requesting suggestions.</source>
        <translation>Увімкніть ШІ в налаштуваннях, перш ніж запитувати пропозиції.</translation>
    </message>
    <message>
        <source>No empty fields</source>
        <translation>Немає порожніх полів</translation>
    </message>
    <message>
        <source>There are no empty fields to fill.</source>
        <translation>Немає порожніх полів для заповнення.</translation>
    </message>
    <message>
        <source>Confirm AI request</source>
        <translation>Підтвердьте запит до ШІ</translation>
    </message>
    <message>
        <source>Send the current character profile to %1 (model %2) to suggest values for empty fields? The request and response appear in AI diagnostics.</source>
        <translation>Надіслати поточний профіль персонажа до %1 (модель %2), щоб запропонувати значення для порожніх полів? Запит і відповідь відображаються в діагностиці ШІ.</translation>
    </message>
    <message>
        <source>Profile changed</source>
        <translation>Профіль змінено</translation>
    </message>
    <message>
        <source>The profile or project changed while suggestions were generated. Please try again.</source>
        <translation>Профіль або проєкт змінився під час створення пропозицій. Спробуйте ще раз.</translation>
    </message>
    <message>
        <source>Review character suggestions</source>
        <translation>Перегляд пропозицій для персонажа</translation>
    </message>
    <message>
        <source>Fill empty fields</source>
        <translation>Заповнити порожні поля</translation>
    </message>
    <message>
        <source>Review these suggestions before filling the empty fields. Save the profile to keep them.</source>
        <translation>Перегляньте ці пропозиції перед заповненням порожніх полів. Збережіть профіль, щоб їх залишити.</translation>
    </message>
    <message>
        <source>AI suggestions failed</source>
        <translation>Не вдалося отримати пропозиції ШІ</translation>
    </message>
    <message><source>Send the current character profile and all project reference notes (including unsaved open notes) to %1 (model %2) to suggest values for empty fields? The request and response appear in AI diagnostics.</source><translation>Надіслати поточний профіль персонажа та всі довідкові нотатки проєкту (включно з незбереженими відкритими нотатками) до %1 (модель %2), щоб запропонувати значення для порожніх полів? Запит і відповідь відображаються в діагностиці ШІ.</translation></message>
    <message><source>Review retrieved context for character AI</source><translation>Переглядати знайдений контекст для ШІ персонажів</translation></message>
</context>
<context>
    <name>CharacterRelationshipDialog</name>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="21"/>
        <source>Character Relationship</source>
        <translation>Зв’язок між персонажами</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="27"/>
        <source>Optional, 0–100</source>
        <translation>Необов’язково, 0–100</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="33"/>
        <source>Relationship type</source>
        <translation>Тип зв’язку</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="34"/>
        <source>Description</source>
        <translation>Опис</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="35"/>
        <source>Emotional attitude</source>
        <translation>Емоційне ставлення</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="36"/>
        <source>Trust (0–100)</source>
        <translation>Довіра (0–100)</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="37"/>
        <source>Status</source>
        <translation>Стан</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="38"/>
        <source>Relevant history</source>
        <translation>Важливі події минулого</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="39"/>
        <source>Shared secrets or conflicts</source>
        <translation>Спільні таємниці або конфлікти</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="40"/>
        <source>Development notes</source>
        <translation>Нотатки про розвиток</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="46"/>
        <source>Save</source>
        <translation>Зберегти</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="47"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="55"/>
        <source>Invalid relationship</source>
        <translation>Некоректний зв’язок</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="55"/>
        <source>Relationship type cannot be empty.</source>
        <translation>Укажіть тип зв’язку.</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="64"/>
        <source>Invalid trust</source>
        <translation>Некоректне значення довіри</translation>
    </message>
    <message>
        <location filename="../app/ui/character_relationship_dialog.py" line="64"/>
        <source>Trust must be empty or a number from 0 to 100.</source>
        <translation>Довіра має бути порожньою або числом від 0 до 100.</translation>
    </message>
</context>
<context>
    <name>FindReplaceWidget</name>
    <message><source>Counting matches…</source><translation>Підрахунок збігів…</translation></message>
    <message><source>Match case</source><translation>З урахуванням регістру</translation></message>
    <message><source>Whole words</source><translation>Лише цілі слова</translation></message>
    <message>
        <location filename="../app/ui/find_replace.py" line="20"/>
        <source>Find</source>
        <translation>Знайти</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="21"/>
        <source>Find text</source>
        <translation>Текст для пошуку</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="23"/>
        <location filename="../app/ui/find_replace.py" line="24"/>
        <source>Replace with</source>
        <translation>Замінити на</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="25"/>
        <source>Previous</source>
        <translation>Попереднє</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="26"/>
        <source>Next</source>
        <translation>Наступне</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="27"/>
        <source>Replace</source>
        <translation>Замінити</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="28"/>
        <source>Replace All</source>
        <translation>Замінити все</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="29"/>
        <source>Close</source>
        <translation>Закрити</translation>
    </message>
    <message numerus="yes">
        <location filename="../app/ui/find_replace.py" line="30"/>
        <location filename="../app/ui/find_replace.py" line="166"/>
        <source>%n matches</source>
        <translation>
            <numerusform>%n збіг</numerusform>
            <numerusform>%n збіги</numerusform>
            <numerusform>%n збігів</numerusform>
        </translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="31"/>
        <source>Find match count</source>
        <translation>Кількість збігів</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="33"/>
        <source>Find and replace status</source>
        <translation>Стан пошуку й заміни</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="89"/>
        <location filename="../app/ui/find_replace.py" line="123"/>
        <location filename="../app/ui/find_replace.py" line="142"/>
        <source>Enter text to find.</source>
        <translation>Введіть текст для пошуку.</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="112"/>
        <source>Wrapped to the end.</source>
        <translation>Перейшли до кінця.</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="112"/>
        <source>Wrapped to the beginning.</source>
        <translation>Перейшли на початок.</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="115"/>
        <location filename="../app/ui/find_replace.py" line="147"/>
        <source>No match found.</source>
        <translation>Збігів не знайдено.</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="134"/>
        <source>Replaced 1 match. Selected the next match.</source>
        <translation>Замінено 1 збіг. Виділено наступний збіг.</translation>
    </message>
    <message>
        <location filename="../app/ui/find_replace.py" line="136"/>
        <source>Replaced 1 match. No further matches.</source>
        <translation>Замінено 1 збіг. Подальших збігів немає.</translation>
    </message>
    <message numerus="yes">
        <location filename="../app/ui/find_replace.py" line="156"/>
        <source>Replaced %n matches.</source>
        <translation>
            <numerusform>Замінено %n збіг.</numerusform>
            <numerusform>Замінено %n збіги.</numerusform>
            <numerusform>Замінено %n збігів.</numerusform>
        </translation>
    </message>
</context>
<context>
    <name>GeneratedTextDialog</name>
    <message>
        <location filename="../app/ui/generated_text_dialog.py" line="16"/>
        <source>Review generated text</source>
        <translation>Перегляд створеного тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/generated_text_dialog.py" line="19"/>
        <source>Review the model&apos;s draft. It will not enter your document unless you choose Insert.</source>
        <translation>Перегляньте чернетку моделі. Її не буде додано до документа, доки ви не натиснете «Вставити».</translation>
    </message>
    <message>
        <location filename="../app/ui/generated_text_dialog.py" line="23"/>
        <source>Generated text preview</source>
        <translation>Попередній перегляд створеного тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/generated_text_dialog.py" line="29"/>
        <source>Insert into document</source>
        <translation>Вставити в документ</translation>
    </message>
    <message>
        <location filename="../app/ui/generated_text_dialog.py" line="31"/>
        <source>Copy</source>
        <translation>Копіювати</translation>
    </message>
    <message>
        <location filename="../app/ui/generated_text_dialog.py" line="32"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
</context>
<context>
    <name>MainWindow</name>
    <message><source>Use distinct entries with a field and value, or a JSON array for values with separators.</source><translation>Використовуйте неповторювані записи з полем і значенням або масив JSON для значень із роздільниками.</translation></message>
    <message><source>Add a character before assigning scenes.</source><translation>Спочатку додайте персонажа.</translation></message>
    <message><source>Associations added: %1; unchanged: %2; updated: %3.</source><translation>Зв’язків додано: %1; без змін: %2; оновлено: %3.</translation></message>
    <message><source>Project changed; review the scene batch again.</source><translation>Проєкт змінився. Перегляньте групову дію ще раз.</translation></message>
    <message><source>Scene order was already correct.</source><translation>Порядок сцен уже був правильним.</translation></message>
    <message><source>Select only scenes for this batch.</source><translation>Для цієї групової дії виберіть лише сцени.</translation></message>
    <message><source>Selected scenes moved.</source><translation>Вибрані сцени перенесено.</translation></message>
    <message><source>Generate Active Scene…</source><translation>Створити чернетку активної сцени…</translation></message>
    <message><source>Regenerate Active Scene…</source><translation>Перегенерувати активну сцену…</translation></message>
    <message><source>Set an explicit Ollama token window before using Auto-writer retrieval.</source><translation>Перед використанням пошуку для автоматичного написання задайте явне токенне вікно Ollama.</translation></message>
    <message><source>Embedding destination</source><translation>Адреса векторизації</translation></message>
    <message><source>Auto-writer retrieval sends queries and eligible scene passages, including unsaved text and provisional generated drafts, to {host} using {model} for embeddings. This destination may be remote; requests appear in AI diagnostics. Saved-source vectors are cached locally. No model is downloaded. Allow embeddings for this run?</source><translation>Пошук для автоматичного написання надсилає запити й дозволені уривки сцен, включно з незбереженим текстом та попередніми згенерованими чернетками, до {host} для векторизації моделлю {model}. Адреса може бути віддаленою; запити відображаються в діагностиці ШІ. Вектори збережених джерел кешуються локально. Моделі не завантажуються. Дозволити векторизацію для цього запуску?</translation></message>
    <message>
        <source>Review RAG Completion Context…</source>
        <translation>Переглянути RAG-контекст продовження тексту…</translation>
    </message>
    <message><source>Retrieval Index…</source><translation>Індекс пошуку контексту…</translation></message>
    <message><source>Project or AI settings changed; no files were added.</source><translation>Проєкт або налаштування ШІ змінилися; файли не додано.</translation></message>
    <message><source>Generated %1 chapters, %2 scenes, and %3 character notes. Applying the complete batch…</source><translation>Згенеровано розділів: %1, сцен: %2 та нотаток персонажів: %3. Застосування повного пакета…</translation></message>
    <message><source>Could not apply generated content: %1</source><translation>Не вдалося застосувати згенерований вміст: %1</translation></message>
    <message><source>Auto-pilot added %1 scene drafts and character notes.</source><translation>Автопілот додав чернетки сцен (%1) і нотатки персонажів.</translation></message>
    <message><source>Auto-pilot failed; no generated changes were added: %1</source><translation>Помилка автопілота; згенеровані зміни не додано: %1</translation></message>
    <message><source>The template changed while suggestions were generated; your edits were kept. Try Suggest again if needed.</source><translation>Шаблон змінився під час генерації пропозицій; ваші правки збережено. За потреби повторіть запит пропозицій.</translation></message>
    <message><source>Auto-pilot cancelled; no generated changes were applied.</source><translation>Автопілот скасовано; згенеровані зміни не застосовано.</translation></message>
    <message><source>Project setup AI request cancelled.</source><translation>Запит ШІ для налаштування проєкту скасовано.</translation></message>
    <message><source>Suggestions failed: %1. Check that %2 is reachable and model %3 is available.</source><translation>Не вдалося отримати пропозиції: %1. Перевірте доступність %2 і моделі %3.</translation></message>
    <message>
        <source>This file contains binary data and cannot be opened as UTF-8 text.</source>
        <translation>Цей файл містить двійкові дані, тому його неможливо відкрити як текст UTF-8.</translation>
    </message>
    <message>
        <source>This file is not valid UTF-8 text and cannot be opened.</source>
        <translation>Цей файл не є коректним текстом UTF-8, тому його неможливо відкрити.</translation>
    </message>
    <message><source>Preview before exporting</source><translation>Попередній перегляд перед експортом</translation></message>
    <message><source>Export preview discarded because the project or an open scene changed.</source><translation>Попередній перегляд експорту відхилено, оскільки проєкт або відкрита сцена змінилися.</translation></message>
    <message><source>Search limit for open documents reached; this document was not searched.</source><translation>Досягнуто обмеження пошуку у відкритих документах; цей документ пропущено.</translation></message>
    <message><source>Untitled document; no canonical file.</source><translation>Документ без назви; основного файлу немає.</translation></message>
    <message><source>Canonical file is missing.</source><translation>Основний файл відсутній.</translation></message>
    <message><source>Canonical file could not be read.</source><translation>Не вдалося прочитати основний файл.</translation></message>
    <message><source>Canonical file appeared after capture.</source><translation>Основний файл з’явився після створення знімка.</translation></message>
    <message><source>Saved disk version is unknown.</source><translation>Збережена версія на диску невідома.</translation></message>
    <message><source>Canonical file matches the saved disk version.</source><translation>Основний файл відповідає збереженій версії на диску.</translation></message>
    <message><source>Canonical file changed since the saved disk version.</source><translation>Основний файл змінено порівняно зі збереженою версією на диску.</translation></message>
    <message><source>Disk status not checked.</source><translation>Стан файлу на диску не перевірено.</translation></message>
    <message><source>Readable recovery snapshot. At inspection: {status}</source><translation>Знімок відновлення доступний для читання. На час перевірки: {status}</translation></message>
    <message><source>Disk status can change after inspection; restoring checks the canonical file again.</source><translation>Стан файлу на диску може змінитися після перевірки; під час відновлення основний файл перевіряється знову.</translation></message>
    <message><source>Could not delete revision snapshot: {error}</source><translation>Не вдалося видалити знімок редакції: {error}</translation></message>
    <message><source>Auto-writer cancelled. No scene changes were applied; a pre-run snapshot may be available.</source><translation>Автоматичне написання скасовано. Змін до сцен не застосовано; може бути доступний знімок, створений перед запуском.</translation></message>
    <message><source>Auto-writer results were not applied because the project, settings, or an open document changed. Original snapshot: {path}</source><translation>Результати автоматичного написання не застосовано, оскільки проєкт, налаштування або відкритий документ змінилися. Початковий знімок: {path}</translation></message>
    <message><source>Auto-writer drafts are complete; applying snapshot-protected scene updates…</source><translation>Чернетки автоматичного написання готові; застосування змін сцен із захисним знімком…</translation></message>
    <message><source>Auto-writer updated {count} scenes. Originals are preserved in {path}</source><translation>Автоматичне написання оновило сцен: {count}. Оригінали збережено в {path}</translation></message>
    <message><source>An open scene changed during the update; its newer buffer was kept unsaved.</source><translation>Відкрита сцена змінилася під час оновлення; її новіший вміст залишено незбереженим.</translation></message>
    <message><source>Auto-writer update did not finish cleanly: {error}. Verify project scene files before continuing; the original snapshot is at {path}</source><translation>Оновлення автоматичного написання завершилося з помилкою: {error}. Перш ніж продовжити, перевірте файли сцен проєкту; початковий знімок збережено в {path}</translation></message>
    <message><source>Auto-writer failed before applying scene changes: {error}. Nothing was replaced; any pre-run revision snapshot is retained. For a timeout, wait for the model to finish loading and try a smaller batch.</source><translation>Автоматичне написання завершилося з помилкою до застосування змін сцен: {error}. Нічого не замінено; знімок редакції, створений перед запуском, збережено. Якщо час очікування минув, дочекайтеся завантаження моделі та спробуйте менший набір сцен.</translation></message>
    <message><source>Auto-writer generating scene {current} of {total}: {title}</source><translation>Автоматичне написання створює сцену {current} з {total}: {title}</translation></message>
    <message><source>project title</source><translation>назва проєкту</translation></message>
    <message><source>Chapter title {name}</source><translation>Назва розділу {name}</translation></message>
    <message><source>Scene title {name}</source><translation>Назва сцени {name}</translation></message>
    <message><source>Reference note title {name}</source><translation>Назва довідкової нотатки {name}</translation></message>
    <message><source>text for {name}</source><translation>текст для {name}</translation></message>
    <message><source>Translating {item} ({current} of {total})…</source><translation>Переклад: {item} ({current} з {total})…</translation></message>
    <message><source>Translated {item} ({current} of {total}).</source><translation>Перекладено: {item} ({current} з {total}).</translation></message>
    <message><source>Project translated from {source} to {target}. Originals are preserved in {path}.</source><translation>Проєкт перекладено з мови {source} мовою {target}. Оригінали збережено в {path}.</translation></message>
    <message><source>An open document changed during saving; its newer buffer remains unsaved.</source><translation>Відкритий документ змінився під час збереження; його новіший вміст залишається незбереженим.</translation></message>
    <message><source>Project translation cancelled. No project files were changed. {error}</source><translation>Переклад проєкту скасовано. Файли проєкту не змінено. {error}</translation></message>
    <message><source>Project translation failed. No project files were changed: {error}</source><translation>Не вдалося перекласти проєкт. Файли проєкту не змінено: {error}</translation></message>
    <message><source>Could not safely apply project translation: {error}. Original snapshot: {path}</source><translation>Не вдалося безпечно застосувати переклад проєкту: {error}. Початковий знімок: {path}</translation></message>
    <message><source>Project translation cancelled. No project files were changed. Original snapshot: {path}</source><translation>Переклад проєкту скасовано. Файли проєкту не змінено. Початковий знімок: {path}</translation></message>
    <message><source>Translation was not applied because the project, settings, or an open document changed. Original project files were preserved.</source><translation>Переклад не застосовано, оскільки проєкт, налаштування або відкритий документ змінилися. Початкові файли проєкту збережено.</translation></message>
    <message><source>Applying all translated project files…</source><translation>Застосування перекладу до всіх файлів проєкту…</translation></message>
    <message><source>Cancelling after the current model request…</source><translation>Скасування після поточного запиту до моделі…</translation></message>
    <message><source>AI: Connected</source><translation>ШІ: підключено</translation></message>
    <message><source>AI: Connecting...</source><translation>ШІ: підключення...</translation></message>
    <message><source>AI: Disabled</source><translation>ШІ: вимкнено</translation></message>
    <message><source>AI: Error</source><translation>ШІ: помилка</translation></message>
    <message><source>AI: Generating...</source><translation>ШІ: генерування...</translation></message>
    <message><source>AI: Offline</source><translation>ШІ: не підключено</translation></message>
    <message><source>Ln {line}, Col {column}</source><translation>Рядок {line}, стовпець {column}</translation></message>
    <message><source>AI generation failed: {error}</source><translation>Не вдалося згенерувати текст за допомогою ШІ: {error}</translation></message>
    <message><source>AI completion failed: {error}</source><translation>Не вдалося отримати продовження від ШІ: {error}</translation></message>
    <message><source>Spellcheck failed: {error}</source><translation>Не вдалося перевірити правопис: {error}</translation></message>
    <message><source>Found 1 spelling suggestion. Right-click an underline to review.</source><translation>Знайдено 1 пропозицію правопису. Клацніть підкреслення правою кнопкою для перегляду.</translation></message>
    <message numerus="yes"><source>Found %n spelling suggestions. Right-click an underline to review.</source><translation><numerusform>Знайдено %n пропозицію правопису. Клацніть підкреслення правою кнопкою для перегляду.</numerusform><numerusform>Знайдено %n пропозиції правопису. Клацніть підкреслення правою кнопкою для перегляду.</numerusform><numerusform>Знайдено %n пропозицій правопису. Клацніть підкреслення правою кнопкою для перегляду.</numerusform></translation></message>
    <message><source>Auto-writer is creating a revision snapshot and drafting scene text…</source><translation>Автоматичне написання створює знімок редакції та чернетки сцен…</translation></message>
    <message><source>Cancelling project translation after the current model request…</source><translation>Переклад проєкту буде скасовано після поточного запиту до моделі…</translation></message>
    <message><source>Generating a project outline with the configured model…</source><translation>Створення плану проєкту за допомогою налаштованої моделі…</translation></message>
    <message><source>Auto-pilot added a new plan, scene drafts, and character notes. Existing content was untouched.</source><translation>Автопілот додав новий план, чернетки сцен і нотатки про персонажів. Наявний вміст не змінено.</translation></message>
    <message><source>Auto-pilot did not change the project.</source><translation>Автопілот не змінив проєкт.</translation></message>
    <message><source>Template suggestions are ready for review.</source><translation>Пропозиції шаблону готові до перегляду.</translation></message>
    <message><source>Could not generate template suggestions.</source><translation>Не вдалося створити пропозиції шаблону.</translation></message>
    <message><source>Discarded stale AI project outline.</source><translation>Застарілий план проєкту від ШІ відхилено.</translation></message>
    <message><source>AI outline discarded; project files were not changed.</source><translation>План ШІ відхилено; файли проєкту не змінено.</translation></message>
    <message><source>Project changed; the outline was not applied.</source><translation>Проєкт змінився; план не застосовано.</translation></message>
    <message><source>Approved outline added. Scene documents are empty and ready to write.</source><translation>Затверджений план додано. Документи сцен порожні та готові до написання.</translation></message>
    <message><source>AI project setup cancelled; any in-flight response will be ignored.</source><translation>Створення проєкту за допомогою ШІ скасовано; поточну відповідь буде проігноровано.</translation></message>
    <message><source>Open project</source><translation>Відкрити проєкт</translation></message>
    <message><source>Text generation cancelled; any in-flight local request will be ignored.</source><translation>Генерування тексту скасовано; поточний локальний запит буде проігноровано.</translation></message>
    <message><source>Sending selected project context to the configured Ollama model…</source><translation>Надсилання вибраного контексту проєкту до налаштованої моделі Ollama…</translation></message>
    <message><source>Discarded stale project-analysis result.</source><translation>Застарілий результат аналізу проєкту відхилено.</translation></message>
    <message><source>Project analysis is ready for review; no files were changed.</source><translation>Аналіз проєкту готовий до перегляду; файли не змінено.</translation></message>
    <message><source>Project analysis cancelled; any in-flight local request will be ignored.</source><translation>Аналіз проєкту скасовано; поточний локальний запит буде проігноровано.</translation></message>
    <message><source>Generated text discarded; the document was not changed.</source><translation>Згенерований текст відхилено; документ не змінено.</translation></message>
    <message><source>Generated text was discarded because the document changed.</source><translation>Згенерований текст відхилено, оскільки документ змінився.</translation></message>
    <message><source>Writing-goal progress could not be loaded: {error}</source><translation>Не вдалося завантажити поступ до цілі письма: {error}</translation></message>
    <message><source>Could not save AI preference: {error}</source><translation>Не вдалося зберегти налаштування ШІ: {error}</translation></message>
    <message><source>Writing-goal progress could not be saved: {error}</source><translation>Не вдалося зберегти поступ до цілі письма: {error}</translation></message>
    <message><source>Could not save recent projects: {error}</source><translation>Не вдалося зберегти список нещодавніх проєктів: {error}</translation></message>
    <message><source>Project closed; its open documents remain available in tabs.</source><translation>Проєкт закрито; його відкриті документи залишаються доступними у вкладках.</translation></message>
    <message><source>Project word counts could not be refreshed: {error}</source><translation>Не вдалося оновити кількість слів у проєкті: {error}</translation></message>
    <message><source>Some recovery snapshots could not be saved: {errors}</source><translation>Не вдалося зберегти деякі копії для відновлення: {errors}</translation></message>
    <message><source>Local recovery snapshot saved.</source><translation>Локальну копію для відновлення збережено.</translation></message>
    <message><source>Recovery snapshot failed: {error}</source><translation>Не вдалося створити копію для відновлення: {error}</translation></message>
    <message><source>Shutdown recovery failed: {error}</source><translation>Не вдалося зберегти дані відновлення під час завершення: {error}</translation></message>
    <message><source>Some shutdown recovery snapshots failed: {errors}</source><translation>Не вдалося створити деякі копії для відновлення під час завершення: {errors}</translation></message>
    <message><source>Creating revision snapshot…</source><translation>Створення знімка редакції…</translation></message>
    <message><source>Could not save recent files: {error}</source><translation>Не вдалося зберегти список нещодавніх файлів: {error}</translation></message>
    <message><source>Could not record recent file: {error}</source><translation>Не вдалося додати нещодавній файл: {error}</translation></message>
    <message><source>Wait for the current save to finish before closing.</source><translation>Дочекайтеся завершення поточного збереження перед закриттям.</translation></message>
    <message><source>Saving shutdown recovery snapshots…</source><translation>Збереження копій для відновлення перед завершенням…</translation></message>
    <message><source>Like in the book</source><translation>Як у книзі</translation></message>
    <message><source>Format Whole Document</source><translation>Форматувати весь документ</translation></message>
    <message><source>Choose a formatting operation for the entire document:</source><translation>Виберіть дію форматування для всього документа:</translation></message>
    <message><source>Invalid project outline</source><translation>Некоректний план проєкту</translation></message>
    <message><source>AI project setup failed</source><translation>Не вдалося налаштувати проєкт із ШІ</translation></message>
    <message><source>Check that {host} is reachable and model {model} is available.

{error}</source><translation>Перевірте, чи доступна адреса {host} і модель {model}.

{error}</translation></message>
    <message><source>Describe what you want the AI to write:</source><translation>Опишіть, що має написати ШІ:</translation></message>
    <message><source>Project analysis failed</source><translation>Не вдалося проаналізувати проєкт</translation></message>
    <message><source>Connection test failed: {error}</source><translation>Не вдалося перевірити з’єднання: {error}</translation></message>
    <message><source>Daily writing goal progress</source><translation>Поступ до щоденної цілі письма</translation></message>
    <message><source>No daily goal</source><translation>Немає щоденної цілі</translation></message>
    <message><source>Set a daily goal before pausing it.</source><translation>Установіть щоденну ціль перед призупиненням.</translation></message>
    <message><source>Reset today's writing progress</source><translation>Скинути сьогоднішній поступ письма</translation></message>
    <message><source>Reset goal tracking for today? Manuscript text will not be changed.</source><translation>Скинути відстеження цілі за сьогодні? Текст рукопису не зміниться.</translation></message>
    <message><source>Character scene search</source><translation>Пошук персонажа в сценах</translation></message>
    <message><source>No scene mentions this character's name or aliases.</source><translation>У жодній сцені не згадується ім’я або псевдоніми цього персонажа.</translation></message>
    <message><source>Matching scenes:</source><translation>Знайдені сцени:</translation></message>
    <message><source>Character scene search failed</source><translation>Не вдалося знайти персонажа в сценах</translation></message>
    <message><source>Create revision snapshot</source><translation>Створити знімок редакції</translation></message>
    <message><source>Snapshot name:</source><translation>Назва знімка:</translation></message>
    <message><source>Revision “{name}” saved locally at {path}</source><translation>Редакцію «{name}» збережено локально: {path}</translation></message>
    <message><source>Revision snapshot failed</source><translation>Не вдалося створити знімок редакції</translation></message>
    <message><source>AI is disabled</source><translation>ШІ вимкнено</translation></message>
    <message><source>Enable AI in the AI menu before requesting project analysis.</source><translation>Увімкніть ШІ в меню ШІ перед запитом аналізу проєкту.</translation></message>
    <message><source>No project open</source><translation>Проєкт не відкрито</translation></message>
    <message><source>Open a project and select a scene first.</source><translation>Спочатку відкрийте проєкт і виберіть сцену.</translation></message>
    <message><source>Select project context</source><translation>Виберіть контекст проєкту</translation></message>
    <message><source>Select exactly one scene in the Project dock.</source><translation>Виберіть рівно одну сцену на панелі проєкту.</translation></message>
    <message><source>Select a scene with associated characters or at least one reference note.</source><translation>Виберіть сцену з пов’язаними персонажами або хоча б одну довідкову нотатку.</translation></message>
    <message><source>Summarize this selected scene</source><translation>Підсумувати вибрану сцену</translation></message>
    <message><source>Check continuity against selected notes and associated characters</source><translation>Перевірити узгодженість із вибраними нотатками та пов’язаними персонажами</translation></message>
    <message><source>Scene: {title} ({id})</source><translation>Сцена: {title} ({id})</translation></message>
    <message><source>character</source><translation>персонаж</translation></message>
    <message><source>setting</source><translation>місце дії</translation></message>
    <message><source>timeline</source><translation>хронологія</translation></message>
    <message><source>research</source><translation>дослідження</translation></message>
    <message><source>general</source><translation>загальне</translation></message>
    <message><source>Reference note: {title} ({type}, {id})</source><translation>Довідкова нотатка: {title} ({type}, {id})</translation></message>
    <message><source>Associated character: {name} ({id})</source><translation>Пов’язаний персонаж: {name} ({id})</translation></message>
    <message><source>Destination: {host} — model {model}</source><translation>Призначення: {host} — модель {model}</translation></message>
    <message><source>{task}?

{sources}

At most {limit} characters from these selected files will be sent.</source><translation>{task}?

{sources}

Буде надіслано не більше {limit} символів із цих вибраних файлів.</translation></message>
    <message><source>Confirm local project analysis</source><translation>Підтвердити локальний аналіз проєкту</translation></message>
    <message><source>Add some story details before requesting suggestions.</source><translation>Додайте подробиці історії перед запитом пропозицій.</translation></message>
    <message><source>The template must be no longer than 6,000 characters.</source><translation>Шаблон має містити не більше 6000 символів.</translation></message>
    <message><source>Send this {length}-character template to the configured model to suggest ideas for its gaps?

Destination: {host} — model {model}

Only the template text is sent. No project files or open documents are included.</source><translation>Надіслати цей шаблон із {length} символів налаштованій моделі, щоб вона запропонувала ідеї для пропущених частин?

Призначення: {host} — модель {model}

Надсилається лише текст шаблону. Файли проєкту та відкриті документи не включаються.</translation></message>
    <message><source>Confirm AI suggestions</source><translation>Підтвердити запит пропозицій ШІ</translation></message>
    <message><source>Generating suggestions for the writing template…</source><translation>Генерування пропозицій для творчого шаблону…</translation></message>
    <message><source>Add story details before starting Auto-pilot.</source><translation>Додайте подробиці історії перед запуском автопілота.</translation></message>
    <message><source>Auto-pilot will send your edited setup template and existing project outline metadata plus these compact character profiles to the configured model.

{profiles}

Destination: {host} — model {model}

It may add up to {chapters} chapters, {scenes} scenes, and {characters} character notes. It will draft all new scenes, leave every existing file untouched, and apply the additions automatically without per-change approval. If any generation fails or is cancelled, none of the generated changes are added.</source><translation>Автопілот надішле налаштованій моделі відредагований шаблон, наявні метадані плану проєкту та ці стислі профілі персонажів.

{profiles}

Призначення: {host} — модель {model}

Він може додати до {chapters} розділів, {scenes} сцен і {characters} нотаток про персонажів. Він напише чернетки всіх нових сцен, залишить наявні файли без змін і автоматично застосує доповнення без окремого підтвердження кожної зміни. Якщо будь-яке генерування не вдасться або його буде скасовано, жодні створені зміни не додаються.</translation></message>
    <message><source>Confirm autonomous Auto-pilot</source><translation>Підтвердити автономний автопілот</translation></message>
    <message><source>Auto-pilot is refining the plan and drafting new project content…</source><translation>Автопілот уточнює план і створює новий вміст проєкту…</translation></message>
    <message><source>AI project setup</source><translation>Налаштування проєкту із ШІ</translation></message>
    <message><source>Enter a short writing brief first.</source><translation>Спочатку введіть короткий творчий задум.</translation></message>
    <message><source>The writing brief must be no longer than 6,000 characters.</source><translation>Творчий задум має містити не більше 6000 символів.</translation></message>
    <message><source>[No profiles with motivations, active goals, or internal conflicts.]</source><translation>[Немає профілів із мотиваціями, активними цілями або внутрішніми конфліктами.]</translation></message>
    <message><source>Send your {length}-character writing brief and these compact character profiles to the configured model?

{profiles}

Destination: {host} — model {model}

No manuscript or reference-note contents will be sent. The model will suggest an outline only; it will not write manuscript prose.</source><translation>Надіслати ваш творчий задум із {length} символів і ці стислі профілі персонажів налаштованій моделі?

{profiles}

Призначення: {host} — модель {model}

Вміст рукопису та довідкових нотаток не надсилатиметься. Модель лише запропонує план і не писатиме текст рукопису.</translation></message>
    <message><source>Confirm AI project setup</source><translation>Підтвердити налаштування проєкту із ШІ</translation></message>
    <message><source>write into empty scenes only, leaving non-empty scenes unchanged</source><translation>писати лише в порожніх сценах, залишаючи непорожні без змін</translation></message>
    <message><source>refine all {count} scenes, replacing their existing text</source><translation>переробити всі сцени ({count}), замінивши наявний текст</translation></message>
    <message><source>Auto-writer will {operation} using the project outline, scene text, reference notes, characters associated with each scene, your optional instructions, and current AI settings.

Destination: {host} — model {model}

Project text and reference notes are sent only to this configured model. A complete local revision snapshot is created before generation. All scene changes are applied together only after every scene succeeds and you review the drafts. Refine mode may replace existing text.</source><translation>Автоматичне написання буде {operation}, використовуючи план проєкту, текст сцен, довідкові нотатки, пов’язаних із кожною сценою персонажів, ваші необов’язкові вказівки та поточні налаштування ШІ.

Призначення: {host} — модель {model}

Текст проєкту та довідкові нотатки надсилаються лише цій налаштованій моделі. Перед генеруванням створюється повний локальний знімок редакції. Усі зміни сцен застосовуються разом лише після успішного створення всіх сцен і перегляду чернеток. Режим перероблення може замінити наявний текст.</translation></message>
    <message><source>Confirm Auto-writer</source><translation>Підтвердити автоматичне написання</translation></message>
    <message><source>Auto-writer</source><translation>Автоматичне написання</translation></message>
    <message><source>Wait for project document saves to finish first.</source><translation>Спочатку дочекайтеся завершення збереження документів проєкту.</translation></message>
    <message><source>Project translation</source><translation>Переклад проєкту</translation></message>
    <message><source>Enable AI before translating a project.</source><translation>Увімкніть ШІ перед перекладом проєкту.</translation></message>
    <message><source>Wait for project document saves to finish before translating.</source><translation>Перед перекладом дочекайтеся завершення збереження документів проєкту.</translation></message>
    <message><source>English</source><translation>англійська</translation></message>
    <message><source>Ukrainian</source><translation>українська</translation></message>
    <message><source>Translate the complete project from {source} to {target}?

This includes the project title, chapter/scene/reference-note titles, and every scene and reference note. Stable IDs, file paths, ordering, links, and note types will be preserved. A local revision snapshot is created first, and no project files are changed unless every translation succeeds.

Text is sent to the configured Ollama destination:
{host} — {model}</source><translation>Перекласти весь проєкт: {source} → {target}?

Це охоплює назву проєкту, назви розділів, сцен і довідкових нотаток, а також усі сцени й довідкові нотатки. Стабільні ідентифікатори, шляхи файлів, порядок, зв’язки та типи нотаток буде збережено. Спочатку створюється локальний знімок редакції, а файли проєкту не змінюються, якщо будь-яка частина перекладу не вдалася.

Текст надсилається за налаштованою адресою Ollama:
{host} — {model}</translation></message>
    <message><source>Translate Project</source><translation>Перекласти проєкт</translation></message>
    <message><source>Preparing a complete project snapshot…</source><translation>Підготовка повного знімка проєкту…</translation></message>
    <message><source>Cancel translation</source><translation>Скасувати переклад</translation></message>
    <message><source>Translating Project</source><translation>Переклад проєкту</translation></message>
    <message><source>Character relationship</source><translation>Стосунки персонажа</translation></message>
    <message><source>Create another character first.</source><translation>Спочатку створіть іншого персонажа.</translation></message>
    <message><source>Related character:</source><translation>Пов’язаний персонаж:</translation></message>
    <message><source>Character relationships</source><translation>Стосунки персонажа</translation></message>
    <message><source>This character has no relationships yet.</source><translation>У цього персонажа ще немає стосунків.</translation></message>
    <message><source>Manage relationship</source><translation>Керувати стосунками</translation></message>
    <message><source>Relationship:</source><translation>Стосунки:</translation></message>
    <message><source>Action:</source><translation>Дія:</translation></message>
    <message><source>Edit relationship</source><translation>Редагувати стосунки</translation></message>
    <message><source>Remove relationship</source><translation>Видалити стосунки</translation></message>
    <message><source>Remove this directed relationship?</source><translation>Видалити цей спрямований зв’язок?</translation></message>
    <message><source>Import Character Profile</source><translation>Імпортувати профіль персонажа</translation></message>
    <message><source>Character profile (*.yaml *.yml)</source><translation>Профіль персонажа (*.yaml *.yml)</translation></message>
    <message><source>Export Character Profile</source><translation>Експортувати профіль персонажа</translation></message>
    <message><source>Character profile (*.yaml)</source><translation>Профіль персонажа (*.yaml)</translation></message>
    <message><source>Replace profile file</source><translation>Замінити файл профілю</translation></message>
    <message><source>Replace the existing file?
{path}</source><translation>Замінити наявний файл?
{path}</translation></message>
    <message><source>Character export failed</source><translation>Не вдалося експортувати персонажа</translation></message>
    <message><source>Character profile exported to {path}</source><translation>Профіль персонажа експортовано до {path}</translation></message>
    <message><source>Associate character</source><translation>Пов’язати персонажа</translation></message>
    <message><source>Create a character profile first.</source><translation>Спочатку створіть профіль персонажа.</translation></message>
    <message><source>Remove a character from this scene…</source><translation>Видалити персонажа з цієї сцени…</translation></message>
    <message><source>Character:</source><translation>Персонаж:</translation></message>
    <message><source>Remove scene character</source><translation>Видалити персонажа зі сцени</translation></message>
    <message><source>Scene participation</source><translation>Участь у сцені</translation></message>
    <message><source>Presence:</source><translation>Присутність:</translation></message>
    <message><source>present</source><translation>присутній</translation></message>
    <message><source>mentioned</source><translation>згаданий</translation></message>
    <message><source>Scene purpose</source><translation>Мета в сцені</translation></message>
    <message><source>Narrative purpose (optional):</source><translation>Оповідна мета (необов’язково):</translation></message>
    <message><source>Character development</source><translation>Розвиток персонажа</translation></message>
    <message><source>Planned or observed character change in this scene (optional):</source><translation>Запланована або помічена зміна персонажа в цій сцені (необов’язково):</translation></message>
    <message><source>Character state changes</source><translation>Зміни стану персонажа</translation></message>
    <message><source>One per line: field | new value | previous value (optional) | evidence (optional)</source><translation>По одному на рядок: поле | нове значення | попереднє значення (необов’язково) | свідчення (необов’язково)</translation></message>
    <message><source>Invalid character state change</source><translation>Некоректна зміна стану персонажа</translation></message>
    <message><source>Each entry needs a field and new value separated by '|'.</source><translation>Кожен запис має містити поле й нове значення, розділені символом «|».</translation></message>
    <message><source>Ungrouped scenes</source><translation>Сцени поза розділами</translation></message>
    <message><source>Move scene</source><translation>Перемістити сцену</translation></message>
    <message><source>Destination:</source><translation>Місце призначення:</translation></message>
    <message><source>Import scene</source><translation>Імпортувати сцену</translation></message>
    <message><source>Copy this UTF-8 text file into the project? The original file will remain unchanged.</source><translation>Скопіювати цей текстовий файл UTF-8 до проєкту? Початковий файл залишиться без змін.</translation></message>
    <message><source>Rename project item</source><translation>Перейменувати елемент проєкту</translation></message>
    <message><source>Title:</source><translation>Назва:</translation></message>
    <message><source>Duplicate note</source><translation>Дублювати нотатку</translation></message>
    <message><source>Also copy this note's outgoing links?</source><translation>Також скопіювати вихідні посилання цієї нотатки?</translation></message>
    <message><source>Scene: {title} [{id}]</source><translation>Сцена: {title} [{id}]</translation></message>
    <message><source>Note: {title} [{id}]</source><translation>Нотатка: {title} [{id}]</translation></message>
    <message><source>Link note</source><translation>Пов’язати нотатку</translation></message>
    <message><source>There are no other project items to link.</source><translation>Немає інших елементів проєкту для зв’язування.</translation></message>
    <message><source>Link to:</source><translation>Пов’язати з:</translation></message>
    <message><source>Unlink note</source><translation>Видалити зв’язок нотатки</translation></message>
    <message><source>This note has no outgoing links.</source><translation>Ця нотатка не має вихідних посилань.</translation></message>
    <message><source>Missing target: {id}</source><translation>Відсутня ціль: {id}</translation></message>
    <message><source>Remove link to:</source><translation>Видалити посилання на:</translation></message>
    <message><source>Remove chapter</source><translation>Видалити розділ</translation></message>
    <message><source>Move its scenes to the ungrouped manuscript list and remove the empty chapter?</source><translation>Перемістити його сцени до списку сцен поза розділами та видалити порожній розділ?</translation></message>
    <message><source>Remove the empty chapter “{title}”?</source><translation>Видалити порожній розділ «{title}»?</translation></message>
    <message><source>Remove character</source><translation>Видалити персонажа</translation></message>
    <message><source>Remove {name} and its scene associations and relationships? This cannot be undone.</source><translation>Видалити персонажа {name}, його зв’язки зі сценами та стосунки? Цю дію неможливо скасувати.</translation></message>
    <message><source>Remove project item</source><translation>Видалити елемент проєкту</translation></message>
    <message><source>Remove “{title}” from this project?</source><translation>Видалити «{title}» з цього проєкту?</translation></message>
    <message><source>Remove entry, keep text file</source><translation>Видалити запис, залишити текстовий файл</translation></message>
    <message><source>Delete text file</source><translation>Видалити текстовий файл</translation></message>
    <message><source>Delete project text</source><translation>Видалити текст проєкту</translation></message>
    <message><source>Permanently delete {path}? This cannot be undone.</source><translation>Остаточно видалити {path}? Цю дію неможливо скасувати.</translation></message>
    <message><source>Linked project item</source><translation>Пов’язаний елемент проєкту</translation></message>
    <message><source>This item has links. Choose how to handle them.</source><translation>Цей елемент має зв’язки. Виберіть, що з ними зробити.</translation></message>
    <message><source>Remove affected links</source><translation>Видалити пов’язані зв’язки</translation></message>
    <message><source>Keep orphaned links</source><translation>Залишити посилання без цілі</translation></message>
    <message><source>Choose an empty project directory</source><translation>Виберіть порожню теку проєкту</translation></message>
    <message><source>Create project</source><translation>Створити проєкт</translation></message>
    <message><source>Project title:</source><translation>Назва проєкту:</translation></message>
    <message><source>Project could not be opened</source><translation>Не вдалося відкрити проєкт</translation></message>
    <message><source>Filter characters by name, role, or motivation</source><translation>Фільтрувати персонажів за ім’ям, роллю або мотивацією</translation></message>
    <message><source>Filter project characters</source><translation>Фільтрувати персонажів проєкту</translation></message>
    <message><source>Project change failed</source><translation>Не вдалося змінити проєкт</translation></message>
    <message><source>New chapter</source><translation>Новий розділ</translation></message>
    <message><source>Chapter title:</source><translation>Назва розділу:</translation></message>
    <message><source>New scene</source><translation>Нова сцена</translation></message>
    <message><source>Scene title:</source><translation>Назва сцени:</translation></message>
    <message><source>New reference note</source><translation>Нова довідкова нотатка</translation></message>
    <message><source>Note title:</source><translation>Назва нотатки:</translation></message>
    <message><source>Reference note type</source><translation>Тип довідкової нотатки</translation></message>
    <message><source>Type:</source><translation>Тип:</translation></message>
    <message><source>Character</source><translation>Персонаж</translation></message>
    <message><source>Setting</source><translation>Місце дії</translation></message>
    <message><source>Timeline</source><translation>Хронологія</translation></message>
    <message><source>Research</source><translation>Дослідження</translation></message>
    <message><source>General</source><translation>Загальне</translation></message>
    <message><source>New character</source><translation>Новий персонаж</translation></message>
    <message><source>Full name:</source><translation>Повне ім’я:</translation></message>
    <message><source>Unsaved changes</source><translation>Незбережені зміни</translation></message>
    <message><source>Save changes to {name}?</source><translation>Зберегти зміни в документі {name}?</translation></message>
    <message><source>Orphaned link ({item_id})</source><translation>Посилання без цілі ({item_id})</translation></message>
    <message><source>Navigate to:</source><translation>Перейти до:</translation></message>
    <message><source>The link is no longer available.</source><translation>Посилання більше недоступне.</translation></message>
    <message><source>Orphaned link</source><translation>Посилання без цілі</translation></message>
    <message><source>The target was removed. Relink or remove this link.</source><translation>Ціль видалено. Змініть або видаліть це посилання.</translation></message>
    <message><source>Wait for the character profile to finish saving.</source><translation>Дочекайтеся завершення збереження профілю персонажа.</translation></message>
    <message><source>Return to Character Profile</source><translation>Повернутися до профілю персонажа</translation></message>
    <message><source>No canonical file exists for this untitled document.</source><translation>Для цього документа без назви немає основного файлу.</translation></message>
    <message><source>Canonical file is missing: {path}</source><translation>Основний файл відсутній: {path}</translation></message>
    <message><source>{path} (disk)</source><translation>{path} (на диску)</translation></message>
    <message><source>Recovery snapshot</source><translation>Копія для відновлення</translation></message>
    <message><source>The recovery snapshot matches the current canonical file.</source><translation>Копія для відновлення збігається з поточним основним файлом.</translation></message>
    <message><source>Cannot compare with the canonical file: {error}</source><translation>Не вдалося порівняти з основним файлом: {error}</translation></message>
    <message><source>Comparison truncated; additional differences are not shown.</source><translation>Порівняння скорочено; додаткові відмінності не показано.</translation></message>
    <message><source>No readable recovery snapshots are available.</source><translation>Немає доступних копій для відновлення, які можна прочитати.</translation></message>
    <message><source>Recovery restore failed: {error}</source><translation>Не вдалося відновити дані: {error}</translation></message>
    <message><source>Recovery comparison</source><translation>Порівняння копій відновлення</translation></message>
    <message><source>Recovery needs attention</source><translation>Відновлення потребує уваги</translation></message>
    <message><source>{document_id}: an editor for the canonical path is already open; recovered content was opened separately.</source><translation>{document_id}: редактор для основного файлу вже відкрито; відновлений вміст відкрито окремо.</translation></message>
    <message><source>Recovered documents are open and remain unsaved until you save them.</source><translation>Відновлені документи відкрито; вони залишаться незбереженими, доки ви їх не збережете.</translation></message>
    <message><source>Recovery data could not be inspected: {error}</source><translation>Не вдалося перевірити дані відновлення: {error}</translation></message>
    <message><source>No recovery data found.</source><translation>Даних відновлення не знайдено.</translation></message>
    <message><source>Unreadable recovery entry: {path} ({message})</source><translation>Не вдалося прочитати запис відновлення: {path} ({message})</translation></message>
    <message><source>Some damaged snapshots contain readable text. It can be opened separately without trusting their metadata.</source><translation>Деякі пошкоджені копії містять текст, доступний для читання. Його можна відкрити окремо, не довіряючи їхнім метаданим.</translation></message>
    <message><source>Damaged or incomplete snapshots may not contain recoverable text.</source><translation>Пошкоджені або неповні копії можуть не містити тексту, який можна відновити.</translation></message>
    <message><source>Open text from damaged snapshot…</source><translation>Відкрити текст із пошкодженої копії…</translation></message>
    <message><source>Open damaged snapshot text</source><translation>Відкрити текст пошкодженої копії</translation></message>
    <message><source>Choose a damaged snapshot. Its text will open as an unsaved document; metadata is not trusted.</source><translation>Виберіть пошкоджену копію. Її текст відкриється як незбережений документ; метадані не використовуються.</translation></message>
    <message><source>Recovered text is open as an unsaved document.</source><translation>Відновлений текст відкрито як незбережений документ.</translation></message>
    <message><source>Recovery snapshots are captured every 30 seconds while documents are dirty; changes after the latest snapshot and hardware failures may not be recoverable.</source><translation>Копії для відновлення створюються кожні 30 секунд, поки документи мають незбережені зміни; зміни після останньої копії та дані після збою обладнання можуть бути втрачені.</translation></message>
    <message><source>Recover unsaved work</source><translation>Відновити незбережену роботу</translation></message>
    <message><source>Recovery data is available. Choose how to proceed.</source><translation>Доступні дані відновлення. Виберіть подальшу дію.</translation></message>
    <message><source>Restore latest</source><translation>Відновити останню копію</translation></message>
    <message><source>Restore selected snapshot…</source><translation>Відновити вибрану копію…</translation></message>
    <message><source>Restore selected snapshot</source><translation>Відновити вибрану копію</translation></message>
    <message><source>Recovery snapshot:</source><translation>Копія відновлення:</translation></message>
    <message><source>Unfinished recovery write; it may still be in progress.</source><translation>Незавершений запис копії відновлення; можливо, він ще триває.</translation></message>
    <message><source>Inspect / compare</source><translation>Переглянути / порівняти</translation></message>
    <message><source>Locate project…</source><translation>Знайти проєкт…</translation></message>
    <message><source>Discard recovery data</source><translation>Видалити дані відновлення</translation></message>
    <message><source>Defer</source><translation>Відкласти</translation></message>
    <message><source>Recovery comparison failed: {error}</source><translation>Не вдалося порівняти копії відновлення: {error}</translation></message>
    <message><source>Delete local recovery snapshots? Canonical project and document files will not be changed.</source><translation>Видалити локальні копії для відновлення? Основні файли проєкту та документів не зміняться.</translation></message>
    <message><source>Recovery data discarded; canonical files were not changed.</source><translation>Дані відновлення видалено; основні файли не змінено.</translation></message>
    <message><source>Recovery data could not be discarded: {error}</source><translation>Не вдалося видалити дані відновлення: {error}</translation></message>
    <message><source>Locate the original project</source><translation>Знайти початковий проєкт</translation></message>
    <message><source>Export manuscript</source><translation>Експортувати рукопис</translation></message>
    <message><source>Markdown (*.md)</source><translation>Markdown (*.md)</translation></message>
    <message><source>Plain text (*.txt)</source><translation>Звичайний текст (*.txt)</translation></message>
    <message><source>Replace export</source><translation>Замінити експортований файл</translation></message>
    <message><source>Export unsaved content</source><translation>Експортувати незбережений вміст</translation></message>
    <message><source>This export includes unsaved edits currently shown in project tabs. Continue?</source><translation>Експорт міститиме незбережені зміни у вкладках проєкту. Продовжити?</translation></message>
    <message><source>Exporting manuscript…</source><translation>Експортування рукопису…</translation></message>
    <message><source>Manuscript export options</source><translation>Параметри експорту рукопису</translation></message>
    <message><source>Include chapter headings</source><translation>Додавати заголовки розділів</translation></message>
    <message><source>Include scene headings</source><translation>Додавати заголовки сцен</translation></message>
    <message><source>Use scene-break separators (---)</source><translation>Використовувати роздільники сцен (---)</translation></message>
    <message><source>Manuscript exported to {path}</source><translation>Рукопис експортовано до {path}</translation></message>
    <message><source>Export destination is a project source file.</source><translation>Файл призначення експорту є вихідним файлом проєкту.</translation></message>
    <message><source>Export failed</source><translation>Не вдалося експортувати</translation></message>
    <message><source>Compile book as PDF</source><translation>Створити книгу PDF</translation></message>
    <message><source>PDF book (*.pdf)</source><translation>Книга PDF (*.pdf)</translation></message>
    <message><source>Replace compiled book</source><translation>Замінити створену книгу</translation></message>
    <message><source>Replace the existing file {path}?</source><translation>Замінити наявний файл {path}?</translation></message>
    <message><source>Compile unsaved content</source><translation>Створити книгу з незбереженого вмісту</translation></message>
    <message><source>The compiled book will include unsaved scene edits currently shown in project tabs. Continue?</source><translation>Створена книга міститиме незбережені зміни сцен, відкритих у вкладках проєкту. Продовжити?</translation></message>
    <message><source>Compiling book PDF…</source><translation>Створення книги PDF…</translation></message>
    <message><source>Book PDF compiled to {path}</source><translation>Книгу PDF створено: {path}</translation></message>
    <message><source>Book compilation failed</source><translation>Не вдалося створити книгу</translation></message>
    <message>
        <source>Associated scenes</source>
        <translation>Пов’язані сцени</translation>
    </message>
    <message>
        <source>This character has no explicitly associated scenes.</source>
        <translation>Цей персонаж не має явно пов’язаних сцен.</translation>
    </message>
    <message>
        <source>Choose an explicitly associated scene:</source>
        <translation>Оберіть явно пов’язану сцену:</translation>
    </message>
    <message>
        <source>The scene association is no longer available.</source>
        <translation>Зв’язок зі сценою більше недоступний.</translation>
    </message>
    <message><source>Opening {title}…</source><translation>Відкриття: {title}…</translation></message>
    <message><source>Document could not be opened</source><translation>Не вдалося відкрити документ</translation></message>
    <message><source>File not found: %1</source><translation>Файл не знайдено: %1</translation></message>
    <message><source>Invalid project data: %1</source><translation>Некоректні дані проєкту: %1</translation></message>
    <message><source>Invalid project path: %1</source><translation>Неприпустимий шлях проєкту: %1</translation></message>
    <message><source>Could not load revision snapshots: %1</source><translation>Не вдалося завантажити знімки ревізій: %1</translation></message>
    <message><source>Could not compare snapshots: %1</source><translation>Не вдалося порівняти знімки: %1</translation></message>
    <message><source>Project search failed: %1</source><translation>Не вдалося виконати пошук у проєкті: %1</translation></message>
    <message><source>Original project is unavailable; recovered text was opened separately.</source><translation>Початковий проєкт недоступний; відновлений текст відкрито окремо.</translation></message>
    <message><source>The selected directory is a different project.</source><translation>Вибраний каталог містить інший проєкт.</translation></message>
    <message><source>The original project item could not be identified.</source><translation>Не вдалося визначити початковий елемент проєкту.</translation></message>
    <message><source>Resume Daily Goal</source><translation>Відновити щоденну ціль</translation></message>
    <message><source>Daily goal: at least %1/%2</source><translation>Щоденна ціль: щонайменше %1/%2</translation></message>
    <message><source>Daily goal complete %1/%2</source><translation>Щоденну ціль виконано %1/%2</translation></message>
    <message><source>Daily goal: %1/%2</source><translation>Щоденна ціль: %1/%2</translation></message>
    <message><source>Project document autosaved.</source><translation>Документ проєкту автоматично збережено.</translation></message>
    <message><source>Autosave failed; the document remains unsaved.</source><translation>Не вдалося автоматично зберегти; документ залишається незбереженим.</translation></message>
    <message><source>Captured local context at %1:
%2</source><translation>Локальний контекст зафіксовано о %1:
%2</translation></message>
    <message><source>The file changed or was removed on disk: %1</source><translation>Файл змінено або видалено на диску: %1</translation></message>
    <message><source>Project document changed on disk or cannot be verified; reload, compare, or use Save As.</source><translation>Документ проєкту змінився на диску або його неможливо перевірити; перезавантажте, порівняйте або скористайтеся командою «Зберегти як».</translation></message>
    <message><source>Project document could not be verified for safe saving: {error}</source><translation>Не вдалося перевірити документ проєкту для безпечного збереження: {error}</translation></message>
    <message><source>Auto-writer drafts were not applied because the project or an open document changed.</source><translation>Чернетки автопису не застосовано, оскільки проєкт або відкритий документ змінилися.</translation></message>
    <message><source>No Auto-writer drafts were applied.</source><translation>Жодну чернетку автопису не застосовано.</translation></message>
    <message><source>Project translation cancelled. No project files were changed.</source><translation>Переклад проєкту скасовано. Файли проєкту не змінено.</translation></message>
    <message><source>Translation was not applied because the project, settings, or an open document changed.</source><translation>Переклад не застосовано, оскільки проєкт, налаштування або відкритий документ змінилися.</translation></message>
    <message><source>Project title</source><translation>Назва проєкту</translation></message>
    <message><source>Chapter title</source><translation>Назва розділу</translation></message>
    <message><source>Scene title</source><translation>Назва сцени</translation></message>
    <message><source>Scene text</source><translation>Текст сцени</translation></message>
    <message><source>Reference note title</source><translation>Назва довідкової нотатки</translation></message>
    <message><source>Reference note text</source><translation>Текст довідкової нотатки</translation></message>
    <message><source>Review Spelling and Grammar…</source><translation>Переглянути правопис і граматику…</translation></message>
    <message><source>No spelling or grammar findings to review.</source><translation>Немає зауважень до правопису чи граматики для перегляду.</translation></message>
    <message><source>Findings changed; check spelling again.</source><translation>Зауваження змінилися; перевірте правопис знову.</translation></message>
    <message><source>A reference note changed; request completion again.</source><translation>Довідкова нотатка змінилася; запросіть продовження знову.</translation></message>
    <message><source>Only part of the text before the cursor is included.</source><translation>Включено лише частину тексту перед курсором.</translation></message>
    <message><source>Associated character context was truncated.</source><translation>Контекст пов’язаних персонажів скорочено.</translation></message>
    <message><source>Review Completion Context…</source><translation>Переглянути контекст продовження…</translation></message>
    <message><source>The text below is the captured completion context.</source><translation>Нижче наведено зафіксований контекст продовження.</translation></message>
    <message><source>The document has unsaved changes.</source><translation>Документ має незбережені зміни.</translation></message>
    <message><source>unsaved buffer</source><translation>незбережений вміст</translation></message>
    <message><source>truncated</source><translation>скорочено</translation></message>
    <message><source>Notes omitted by the context limit: %1</source><translation>Нотатки, пропущені через обмеження контексту: %1</translation></message>
    <message><source>Completion Reference Notes…</source><translation>Довідкові нотатки для продовження…</translation></message>
    <message><source>Open a project to select completion reference notes.</source><translation>Відкрийте проєкт, щоб вибрати довідкові нотатки для продовження.</translation></message>
    <message><source>Project changed; select reference notes again.</source><translation>Проєкт змінився; виберіть довідкові нотатки знову.</translation></message>
    <message>
        <source>AI consent could not be saved: %1</source>
        <translation>Не вдалося зберегти згоду на використання ШІ: %1</translation>
    </message>
    <message>
        <source>AI context allowed. Please retry the action.</source>
        <translation>Надсилання контексту ШІ дозволено. Повторіть дію.</translation>
    </message>
    <message>
        <source>Reveal Current Document in Project</source>
        <translation>Показати поточний документ у проєкті</translation>
    </message>
    <message>
        <source>The current document is not bound to the open project.</source>
        <translation>Поточний документ не прив’язаний до відкритого проєкту.</translation>
    </message>
    <message>
        <source>The project item is not available in the navigation tree.</source>
        <translation>Елемент проєкту недоступний у дереві навігації.</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="269"/>
        <source>File</source>
        <translation>Файл</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="270"/>
        <source>Edit</source>
        <translation>Редагування</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="271"/>
        <source>Search</source>
        <translation>Пошук</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="272"/>
        <source>View</source>
        <translation>Вигляд</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="273"/>
        <source>Project</source>
        <translation>Проєкт</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="274"/>
        <source>Writing</source>
        <translation>Письмо</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="275"/>
        <source>AI</source>
        <translation>ШІ</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="298"/>
        <source>Pause Daily Goal</source>
        <translation>Призупинити щоденну ціль</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="300"/>
        <source>Set Daily Goal…</source>
        <translation>Налаштувати щоденну ціль…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="304"/>
        <source>Reset Today&apos;s Progress…</source>
        <translation>Скинути сьогоднішній прогрес…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="380"/>
        <location filename="../app/ui/main_window.py" line="381"/>
        <source>Open Recent Project</source>
        <translation>Відкрити недавній проєкт</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="388"/>
        <source>Cancel Project Translation</source>
        <translation>Скасувати переклад проєкту</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="396"/>
        <source>Distraction-free mode</source>
        <translation>Режим без відволікань</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="401"/>
        <source>Exit distraction-free mode</source>
        <translation>Вийти з режиму без відволікань</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="409"/>
        <source>Enable AI</source>
        <translation>Увімкнути ШІ</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="465"/>
        <source>Inspect Recovery…</source>
        <translation>Перевірити відновлення…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="470"/>
        <source>Text Formatting</source>
        <translation>Форматування тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="2115"/>
        <source>No Recent Projects</source>
        <translation>Немає недавніх проєктів</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="2130"/>
        <source>Clear Recent Projects</source>
        <translation>Очистити список недавніх проєктів</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="4513"/>
        <source>Scene summary</source>
        <translation>Підсумок сцени</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="4513"/>
        <source>Continuity review</source>
        <translation>Перевірка узгодженості</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="4661"/>
        <location filename="../app/ui/main_window.py" line="4691"/>
        <source>Language changed</source>
        <translation>Мову змінено</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="4662"/>
        <location filename="../app/ui/main_window.py" line="4692"/>
        <source>The interface language will change after you restart UTextEditor.</source>
        <translation>Мова інтерфейсу зміниться після перезапуску UTextEditor.</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="341"/>
        <source>New Project…</source>
        <translation>Новий проєкт…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="276"/>
        <source>Settings</source>
        <translation>Налаштування</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="277"/>
        <source>Application Language</source>
        <translation>Мова програми</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="341"/>
        <source>Open Project…</source>
        <translation>Відкрити проєкт…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="342"/>
        <source>Close Project</source>
        <translation>Закрити проєкт</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="342"/>
        <source>AI Project Setup…</source>
        <translation>Налаштування проєкту за допомогою ШІ…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="343"/>
        <source>Auto-writer…</source>
        <translation>Автоматичне написання…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="343"/>
        <source>New Chapter…</source>
        <translation>Новий розділ…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="344"/>
        <source>New Scene…</source>
        <translation>Нова сцена…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="344"/>
        <source>New Reference Note…</source>
        <translation>Нова довідкова нотатка…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="345"/>
        <source>New Character…</source>
        <translation>Новий персонаж…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="345"/>
        <source>Import Scene…</source>
        <translation>Імпортувати сцену…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="346"/>
        <source>Rename Selected…</source>
        <translation>Перейменувати вибране…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="346"/>
        <source>Duplicate Selected…</source>
        <translation>Дублювати вибране…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="347"/>
        <source>Remove Selected…</source>
        <translation>Вилучити вибране…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="347"/>
        <source>Link Note…</source>
        <translation>Пов’язати нотатку…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="348"/>
        <source>Unlink Note…</source>
        <translation>Від’єднати нотатку…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="348"/>
        <source>Open Linked Item…</source>
        <translation>Відкрити пов’язаний елемент…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="349"/>
        <source>Move Scene to Chapter…</source>
        <translation>Перемістити сцену до розділу…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="349"/>
        <source>Move Scene Up</source>
        <translation>Перемістити сцену вище</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="350"/>
        <source>Move Scene Down</source>
        <translation>Перемістити сцену нижче</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="350"/>
        <source>Move Chapter Up</source>
        <translation>Перемістити розділ вище</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="351"/>
        <source>Move Chapter Down</source>
        <translation>Перемістити розділ нижче</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="351"/>
        <source>Compile Book as PDF…</source>
        <translation>Зібрати книжку у PDF…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="352"/>
        <source>Export Manuscript…</source>
        <translation>Експортувати рукопис…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="352"/>
        <source>Create Revision Snapshot…</source>
        <translation>Створити знімок редакції…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="353"/>
        <source>Review Revision Snapshots…</source>
        <translation>Переглянути знімки редакцій…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="354"/>
        <source>Translate Project to Ukrainian…</source>
        <translation>Перекласти проєкт українською…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="355"/>
        <source>Translate Project to English…</source>
        <translation>Перекласти проєкт англійською…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="356"/>
        <source>New</source>
        <translation>Створити</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="356"/>
        <source>Open</source>
        <translation>Відкрити</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="356"/>
        <source>Save</source>
        <translation>Зберегти</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="357"/>
        <source>Save As</source>
        <translation>Зберегти як</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="357"/>
        <source>Close Tab</source>
        <translation>Закрити вкладку</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="357"/>
        <source>Quit</source>
        <translation>Вийти</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="358"/>
        <source>Undo</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="358"/>
        <source>Redo</source>
        <translation>Повторити</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="358"/>
        <source>Copy</source>
        <translation>Копіювати</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="359"/>
        <source>Cut</source>
        <translation>Вирізати</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="359"/>
        <source>Paste</source>
        <translation>Вставити</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="359"/>
        <source>Select All</source>
        <translation>Виділити все</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="360"/>
        <source>Find</source>
        <translation>Знайти</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="360"/>
        <source>Replace</source>
        <translation>Замінити</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="360"/>
        <source>Generate..</source>
        <translation>Згенерувати…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="361"/>
        <source>Generate Completion</source>
        <translation>Створити продовження</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="361"/>
        <source>Check Spelling</source>
        <translation>Перевірити правопис</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="362"/>
        <source>Accept Suggestion</source>
        <translation>Прийняти пропозицію</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="362"/>
        <source>Reject Suggestion</source>
        <translation>Відхилити пропозицію</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="363"/>
        <source>Ollama Debug</source>
        <translation>Діагностика Ollama</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="363"/>
        <source>AI Settings…</source>
        <translation>Налаштування ШІ…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="364"/>
        <source>Summarize Selected Scene</source>
        <translation>Підсумувати вибрану сцену</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="365"/>
        <source>Check Continuity Against Selected Notes</source>
        <translation>Перевірити узгодженість із вибраними нотатками</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="366"/>
        <source>Cancel Project Analysis</source>
        <translation>Скасувати аналіз проєкту</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="367"/>
        <source>Cancel Project Setup</source>
        <translation>Скасувати налаштування проєкту</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="367"/>
        <source>Cancel Auto-writer</source>
        <translation>Скасувати автоматичне написання</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="368"/>
        <source>Cancel Text Generation</source>
        <translation>Скасувати створення тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="369"/>
        <source>Format Whole Document…</source>
        <translation>Форматувати весь документ…</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="369"/>
        <source>Uppercase</source>
        <translation>Великі літери</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="370"/>
        <source>lowercase</source>
        <translation>Малі літери</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="370"/>
        <source>Title Case</source>
        <translation>З великої літери</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="371"/>
        <source>Indent Lines</source>
        <translation>Збільшити відступ</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="371"/>
        <source>Outdent Lines</source>
        <translation>Зменшити відступ</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="372"/>
        <source>Trim Trailing Whitespace</source>
        <translation>Вилучити пробіли в кінці рядків</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="3903"/>
        <source>That project item no longer exists. Refreshing the project tree.</source>
        <translation>Цей елемент проєкту більше не існує. Оновлюємо дерево проєкту.</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="4685"/>
        <source>Settings could not be saved</source>
        <translation>Не вдалося зберегти налаштування</translation>
    </message>
    <message>
        <source>AI Settings</source>
        <translation type="vanished">Налаштування ШІ</translation>
    </message>
    <message>
        <source>Instructions that define the AI&apos;s completion role</source>
        <translation type="vanished">Інструкції щодо ролі ШІ під час продовження тексту</translation>
    </message>
    <message>
        <source>Use {context} and {language} placeholders</source>
        <translation type="vanished">Використовуйте заповнювачі {context} і {language}</translation>
    </message>
    <message>
        <source>Enable completion</source>
        <translation type="vanished">Увімкнути продовження тексту</translation>
    </message>
    <message>
        <source>Enable spellchecking</source>
        <translation type="vanished">Увімкнути перевірку правопису</translation>
    </message>
    <message>
        <source>Automatic spellcheck</source>
        <translation type="vanished">Автоматична перевірка правопису</translation>
    </message>
    <message>
        <location filename="../app/ui/main_window.py" line="282"/>
        <source>System default</source>
        <translation>Мова системи</translation>
    </message>
    <message>
        <source>Wrap long lines</source>
        <translation type="vanished">Переносити довгі рядки</translation>
    </message>
    <message>
        <source>Show line numbers</source>
        <translation type="vanished">Показувати номери рядків</translation>
    </message>
    <message>
        <source>Automatically save project scenes and notes</source>
        <translation type="vanished">Автоматично зберігати сцени й нотатки проєкту</translation>
    </message>
    <message>
        <source>Ollama host</source>
        <translation type="vanished">Адреса Ollama</translation>
    </message>
    <message>
        <source>Text used for AI requests is sent to this configured Ollama host.</source>
        <translation type="vanished">Текст для запитів ШІ надсилається на вказаний сервер Ollama.</translation>
    </message>
    <message>
        <source>Model</source>
        <translation type="vanished">Модель</translation>
    </message>
    <message>
        <source>Test connection</source>
        <translation type="vanished">Перевірити з’єднання</translation>
    </message>
    <message>
        <source>Autosave after idle (ms)</source>
        <translation type="vanished">Автозбереження після простою (мс)</translation>
    </message>
    <message>
        <source>Connection</source>
        <translation type="vanished">З’єднання</translation>
    </message>
    <message>
        <source>Writing language</source>
        <translation type="vanished">Мова тексту</translation>
    </message>
    <message>
        <source>Interface language</source>
        <translation type="vanished">Мова інтерфейсу</translation>
    </message>
    <message>
        <source>Interface language changes take effect after restart.</source>
        <translation type="vanished">Зміна мови інтерфейсу набуде чинності після перезапуску.</translation>
    </message>
    <message>
        <source>Font</source>
        <translation type="vanished">Шрифт</translation>
    </message>
    <message>
        <source>Font size</source>
        <translation type="vanished">Розмір шрифту</translation>
    </message>
    <message>
        <source>Tab width</source>
        <translation type="vanished">Ширина табуляції</translation>
    </message>
    <message>
        <source>AI assistance</source>
        <translation type="vanished">Допомога ШІ</translation>
    </message>
    <message>
        <source>Completion delay (ms)</source>
        <translation type="vanished">Затримка продовження тексту (мс)</translation>
    </message>
    <message>
        <source>Maximum suggestion length</source>
        <translation type="vanished">Максимальна довжина пропозиції</translation>
    </message>
    <message>
        <source>Temperature</source>
        <translation type="vanished">Температура</translation>
    </message>
    <message>
        <source>Context size (chars)</source>
        <translation type="vanished">Розмір контексту (символів)</translation>
    </message>
    <message>
        <source>Advanced prompt instructions. Most users can leave these unchanged.</source>
        <translation type="vanished">Додаткові інструкції для запитів. Зазвичай їх не потрібно змінювати.</translation>
    </message>
    <message>
        <source>AI role</source>
        <translation type="vanished">Роль ШІ</translation>
    </message>
    <message>
        <source>Context template</source>
        <translation type="vanished">Шаблон контексту</translation>
    </message>
    <message>
        <source>Advanced prompts</source>
        <translation type="vanished">Додаткові інструкції</translation>
    </message>
    <message>
        <source>Reset to defaults</source>
        <translation type="vanished">Відновити типові значення</translation>
    </message>
    <message>
        <source>Enter both a host and model.</source>
        <translation type="vanished">Укажіть адресу сервера й модель.</translation>
    </message>
    <message>
        <source>Testing model connection…</source>
        <translation type="vanished">Перевірка з’єднання з моделлю…</translation>
    </message>
    <message>
        <source>Connected; model “%1” is available.</source>
        <translation type="vanished">З’єднання встановлено; модель «%1» доступна.</translation>
    </message>
    <message>
        <source>Could not connect or find “%1”. Check Ollama is running and run `ollama pull %1` if needed.</source>
        <translation type="vanished">Не вдалося з’єднатися або знайти модель «%1». Перевірте, чи запущено Ollama, і за потреби виконайте `ollama pull %1`.</translation>
    </message>
    <message><source>Search Project Text…</source><translation>Пошук у тексті проєкту…</translation></message>
    <message><source>Move Items</source><translation>Перемістити елементи</translation></message>
    <message><source>Links</source><translation>Зв’язки</translation></message>
    <message><source>Revisions</source><translation>Редакції</translation></message>
    <message><source>Export</source><translation>Експорт</translation></message>
    <message><source>Project AI</source><translation>ШІ проєкту</translation></message>
    <message><source>Requires an open project.</source><translation>Потрібен відкритий проєкт.</translation></message>
    <message><source>Requires an open project and a suitable selected item.</source><translation>Потрібні відкритий проєкт і відповідний вибраний елемент.</translation></message>
    <message><source>Open linked item</source><translation>Відкрити пов’язаний елемент</translation></message>
    <message><source>This item has no links.</source><translation>Цей елемент не має зв’язків.</translation></message>
    <message><source>Quick Open…</source><translation>Швидке відкриття…</translation></message>
    <message><source>Open Tabs…</source><translation>Відкриті вкладки…</translation></message>
    <message><source>Open Recent File</source><translation>Відкрити нещодавній файл</translation></message>
    <message><source>No Recent Files</source><translation>Немає нещодавніх файлів</translation></message>
    <message><source>Clear Recent Files</source><translation>Очистити список нещодавніх файлів</translation></message>
    <message><source>Open Tabs</source><translation>Відкриті вкладки</translation></message>
    <message><source>Untitled</source><translation>Без назви</translation></message>
    <message><source>Search open tabs</source><translation>Пошук відкритих вкладок</translation></message>
    <message><source>Matching open tabs</source><translation>Знайдені відкриті вкладки</translation></message>
    <message><source>Quick Open</source><translation>Швидке відкриття</translation></message>
    <message><source>Open a project first.</source><translation>Спочатку відкрийте проєкт.</translation></message>
    <message><source>Ungrouped</source><translation>Без розділу</translation></message>
    <message><source>Search Project Text</source><translation>Пошук у тексті проєкту</translation></message>
    <message><source>Open a project before searching.</source><translation>Відкрийте проєкт перед пошуком.</translation></message>
    <message><source>Wait for the current search to finish.</source><translation>Зачекайте завершення поточного пошуку.</translation></message>
    <message><source>Enter text to search.</source><translation>Введіть текст для пошуку.</translation></message>
    <message><source>Searching…</source><translation>Пошук…</translation></message>
    <message><source>Project changed. Search again.</source><translation>Проєкт змінився. Повторіть пошук.</translation></message>
    <message><source>The result no longer exists. Search again.</source><translation>Результат більше не існує. Повторіть пошук.</translation></message>
    <message><source>The result could not be opened.</source><translation>Не вдалося відкрити результат.</translation></message>
    <message><source>The document changed. Search again.</source><translation>Документ змінився. Повторіть пошук.</translation></message>
    <message><source>Review External Changes…</source><translation>Переглянути зовнішні зміни…</translation></message>
    <message><source>Review External Changes</source><translation>Перегляд зовнішніх змін</translation></message>
    <message><source>Open a saved document before reviewing disk changes.</source><translation>Відкрийте збережений документ, перш ніж переглядати зміни на диску.</translation></message>
    <message><source>Save file</source><translation>Зберегти файл</translation></message>
    <message><source>Resolve the conflict markers before staging the merge.</source><translation>Усуньте позначки конфліктів перед застосуванням злиття.</translation></message>
    <message><source>The disk version changed during review. Please review it again.</source><translation>Версія на диску змінилася під час перегляду. Перегляньте її знову.</translation></message>
    <message><source>Version staged in the editor. Save to write it to disk.</source><translation>Версію підготовлено в редакторі. Збережіть документ, щоб записати її на диск.</translation></message>
    <message><source>Use File &gt; Review External Changes… to compare versions and choose how to proceed.</source><translation>Виберіть «Файл &gt; Переглянути зовнішні зміни…», щоб порівняти версії та вибрати подальшу дію.</translation></message>
    <message><source>Translate the complete project from {source} to {target}?

This includes the project title, chapter/scene/reference-note titles, every scene and reference note, and all character profile, relationship and scene-development text. Stable IDs, file paths, ordering, links, and note types will be preserved. A local revision snapshot is created first, and no project files are changed unless every translation succeeds.

Text is sent to the configured Ollama destination:
{host} — {model}</source><translation>Перекласти весь проєкт: {source} → {target}?

Переклад охоплює назву проєкту, назви розділів, сцен і довідкових нотаток, тексти всіх сцен і нотаток, а також усі текстові поля профілів персонажів, їхніх стосунків і розвитку в сценах. Стабільні ID, шляхи файлів, порядок, зв’язки й типи нотаток зберігаються. Спочатку створюється локальна копія ревізії; файли проєкту зміняться лише після успішного перекладу всіх полів.

Текст надсилається до налаштованого сервера Ollama:
{host} — {model}</translation></message>
    <message><source>Auto-writer will {operation} using the project outline, scene text, reference notes in full, all character profiles and relationships as background, explicit scene associations, your optional instructions, and current AI settings.

Destination: {host} — model {model}

Generation sends project text and reference notes to this configured model. A complete local revision snapshot is created before generation. All scene changes are applied together only after every scene succeeds and you review the drafts. Refine mode may replace existing text.</source><translation>Автоматичне написання буде {operation}, використовуючи план проєкту, текст сцен, усі довідкові нотатки повністю, усі профілі персонажів і стосунки як тло, явні зв’язки зі сценами, ваші необов’язкові вказівки та поточні налаштування ШІ.

Призначення: {host} — модель {model}

Для генерації текст проєкту та довідкові нотатки надсилаються цій налаштованій моделі. Перед генеруванням створюється повний локальний знімок редакції. Усі зміни сцен застосовуються разом лише після успішного генерування всіх сцен і перегляду чернеток. Режим покращення може замінити наявний текст.</translation></message>

    <message><source>Inspect Inline Retrieval Context…</source><translation>Переглянути контекст пошуку inline-підказки…</translation></message>
    <message>
        <source>Generate with Project Context…</source>
        <translation>Генерувати з контекстом проєкту…</translation>
    </message>
    <message><source>Review retrieved context for scene analysis</source><translation>Переглядати знайдений контекст для аналізу сцен</translation></message>
    <message><source>Set an explicit Ollama token window before using retrieval.</source><translation>Перед використанням пошуку явно задайте вікно токенів Ollama.</translation></message>
    <message><source>Retrieved context will be reviewed separately before Send; required inputs cannot be excluded.</source><translation>Перед надсиланням знайдений контекст буде показано окремо; обов’язкові вхідні дані не можна виключити.</translation></message>
</context>
<context>
    <name>QuickOpenDialog</name>
    <message><source>Quick Open</source><translation>Швидке відкриття</translation></message>
    <message><source>Search project items</source><translation>Пошук елементів проєкту</translation></message>
    <message><source>Matching project items</source><translation>Знайдені елементи проєкту</translation></message>
    <message><source>Scene</source><translation>Сцена</translation></message>
    <message><source>Chapter</source><translation>Розділ</translation></message>
    <message><source>Reference note</source><translation>Довідкова нотатка</translation></message>
    <message><source>Character</source><translation>Персонаж</translation></message>
    <message><source>Tab</source><translation>Вкладка</translation></message>
</context>
<context>
    <name>ProjectSearchPanel</name>
    <message><source>Press Down to move to search results.</source><translation>Натисніть стрілку вниз, щоб перейти до результатів пошуку.</translation></message>
    <message><source>Use arrow keys to choose a result and Enter to open it.</source><translation>Клавішами зі стрілками виберіть результат і натисніть Enter, щоб відкрити його.</translation></message>
    <message><source>Search project text</source><translation>Пошук у тексті проєкту</translation></message>
    <message><source>Search</source><translation>Пошук</translation></message>
    <message><source>Cancel</source><translation>Скасувати</translation></message>
    <message><source>Project search results</source><translation>Результати пошуку в проєкті</translation></message>
    <message><source>Scene</source><translation>Сцена</translation></message>
    <message><source>Reference note</source><translation>Довідкова нотатка</translation></message>
    <message><source>Search cancelled.</source><translation>Пошук скасовано.</translation></message>
    <message><source>Result limit reached.</source><translation>Досягнуто обмеження кількості результатів.</translation></message>
    <message><source>Search finished.</source><translation>Пошук завершено.</translation></message>
    <message><source>Additional unreadable files omitted: %1</source><translation>Додаткових нечитабельних файлів не показано: %1</translation></message>
</context>
<context>
    <name>ConflictDialog</name>
    <message><source>Review External Changes</source><translation>Перегляд зовнішніх змін</translation></message>
    <message><source>Review the versions and resolve any conflict markers before staging a merge. Nothing is saved until you save the document.</source><translation>Перегляньте версії та усуньте позначки конфліктів перед застосуванням злиття. Нічого не буде записано, доки ви не збережете документ.</translation></message>
    <message><source>Saved base</source><translation>Збережена основа</translation></message>
    <message><source>Disk version</source><translation>Версія на диску</translation></message>
    <message><source>Open buffer</source><translation>Відкритий буфер</translation></message>
    <message><source>Proposed merge</source><translation>Запропоноване злиття</translation></message>
    <message><source>Conflicting changes are marked in the proposed merge.</source><translation>Суперечливі зміни позначено в запропонованому злитті.</translation></message>
    <message><source>Stage Merge</source><translation>Застосувати злиття</translation></message>
    <message><source>Reload Disk Version</source><translation>Перезавантажити версію з диска</translation></message>
    <message><source>Save Elsewhere…</source><translation>Зберегти в іншому місці…</translation></message>
</context>
<context>
    <name>ProjectBriefDialog</name>
    <message><source>English</source><translation>Англійська</translation></message>
    <message><source>Ukrainian</source><translation>Українська</translation></message>
    <message><source>Writing language: %1</source><translation>Мова тексту: %1</translation></message>
    <message><source>Auto-pilot is refining the plan and drafting new scenes. Cancel leaves project files unchanged…</source><translation>Автопілот уточнює план і створює чернетки нових сцен. Скасування залишає файли проєкту без змін…</translation></message>
    <message><source>Suggestions added to the template. Review and edit them before continuing.</source><translation>Пропозиції додано до шаблону. Перегляньте й відредагуйте їх перед продовженням.</translation></message>
    <message>
        <source>Asking the model for suggestions…</source>
        <translation>Запит пропозицій у моделі…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_brief_dialog.py" line="55"/>
        <source>Set up writing project</source>
        <translation>Налаштування письмового проєкту</translation>
    </message>
    <message>
        <location filename="../app/ui/project_brief_dialog.py" line="59"/>
        <source>Edit this template with the details you know. Leave anything undecided as a prompt, or use Suggest to ask the configured AI to propose ideas for gaps. Review suggestions before continuing.</source>
        <translation>Заповніть шаблон відомими подробицями. Невизначені пункти залиште як запитання або натисніть «Запропонувати», щоб налаштований ШІ доповнив пропуски. Перегляньте пропозиції, перш ніж продовжити.</translation>
    </message>
    <message>
        <location filename="../app/ui/project_brief_dialog.py" line="68"/>
        <source>Suggest</source>
        <translation>Запропонувати</translation>
    </message>
    <message>
        <location filename="../app/ui/project_brief_dialog.py" line="72"/>
        <source>Auto-pilot: refine plan and write</source>
        <translation>Автопілот: уточнити план і написати</translation>
    </message>
    <message>
        <location filename="../app/ui/project_brief_dialog.py" line="80"/>
        <source>Continue to outline</source>
        <translation>До плану</translation>
    </message>
    <message>
        <location filename="../app/ui/project_brief_dialog.py" line="81"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <source>Set an explicit Ollama token window before using planning retrieval.</source>
        <translation>Перед використанням пошуку контексту для планування явно задайте вікно токенів Ollama.</translation>
    </message>
    <message>
        <source>Confirm retrieved Auto-pilot</source>
        <translation>Підтвердження Auto-pilot із пошуком контексту</translation>
    </message>
    <message>
        <source>Auto-pilot will review project passages before planning and each new scene. After all requests succeed, it automatically appends the complete plan, scene drafts and character notes without a final draft approval. Existing files are preserved. Cancel or failure before application adds nothing. Continue?</source>
        <translation>Auto-pilot запропонує перегляд уривків проєкту перед плануванням і кожною новою сценою. Після успішного завершення всіх запитів він автоматично додасть увесь план, чернетки сцен і нотатки персонажів без фінального затвердження чернеток. Наявні файли зберігаються. Скасування або помилка до застосування не додають нічого. Продовжити?</translation>
    </message>
    <message>
        <source>Review planning context</source>
        <translation>Перегляд контексту планування</translation>
    </message>
    <message>
        <source>The brief and compact character motivations are required. Retrieved passages are partial project records; invented plans and earlier generated drafts are provisional. No embeddings are sent. Source exclusions require rebuilding before Send.</source>
        <translation>Задум і стислий виклад мотивацій персонажів є обов’язковими. Знайдені уривки охоплюють лише частину проєкту; запропоновані плани та раніше згенеровані чернетки є попередніми. Запити векторизації не надсилаються. Після виключення джерел перебудуйте контекст перед надсиланням.</translation>
    </message>
    <message>
        <source>Planning retrieval failed; no generated changes were applied: %1</source>
        <translation>Помилка пошуку контексту для планування; згенеровані зміни не застосовано: %1</translation>
    </message>
    <message>
        <source>Applying the complete retrieved Auto-pilot batch…</source>
        <translation>Застосування всієї порції змін Auto-pilot із пошуком контексту…</translation>
    </message>
    <message>
        <source>Approved retrieved outline added; existing manuscript text was preserved.</source>
        <translation>Затверджений план із пошуком контексту додано; наявний текст рукопису збережено.</translation>
    </message>
    <message>
        <source>Review retrieved project context for planning and Auto-pilot</source>
        <translation>Перегляд знайденого контексту проєкту для планування й Auto-pilot</translation>
    </message>
</context>
<context>
    <name>ProjectSetupDialog</name>
    <message><source>Valid outline: {chapters} chapters, {scenes} empty scenes.</source><translation>Коректний план: розділів — {chapters}, порожніх сцен — {scenes}.</translation></message>
    <message>
        <location filename="../app/ui/project_setup_dialog.py" line="18"/>
        <source>Review AI project outline</source>
        <translation>Перегляд плану проєкту від ШІ</translation>
    </message>
    <message>
        <location filename="../app/ui/project_setup_dialog.py" line="22"/>
        <source>Edit the outline before applying it. Use &apos;# Chapter title&apos; and &apos;- Scene title&apos; lines. Applying creates empty scene files only; the AI has not written manuscript prose.</source>
        <translation>Відредагуйте план перед застосуванням. Використовуйте рядки «# Назва розділу» та «- Назва сцени». Будуть створені лише порожні файли сцен; ШІ не писав текст рукопису.</translation>
    </message>
    <message>
        <location filename="../app/ui/project_setup_dialog.py" line="36"/>
        <source>Apply outline</source>
        <translation>Застосувати план</translation>
    </message>
    <message>
        <location filename="../app/ui/project_setup_dialog.py" line="37"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
</context>
<context>
    <name>ProjectView</name>
    <message><source>Assign Character to Selected Scenes…</source><translation>Призначити персонажа вибраним сценам…</translation></message>
    <message><source>Assign to Scenes…</source><translation>Призначити сценам…</translation></message>
    <message><source>Move Selected Scenes…</source><translation>Перенести вибрані сцени…</translation></message>
    <message><source>Generate Selected Scene…</source><translation>Створити чернетку вибраної сцени…</translation></message>
    <message><source>Regenerate Selected Scene…</source><translation>Перегенерувати вибрану сцену…</translation></message>
    <message><source>Unavailable — </source><translation>Недоступно — </translation></message>
    <message><source>Missing target %1</source><translation>Відсутня ціль %1</translation></message>
    <message><source>Missing source %1</source><translation>Відсутнє джерело %1</translation></message>
    <message><source>Links:</source><translation>Зв’язки:</translation></message>
    <message><source>Project navigation</source><translation>Навігація проєктом</translation></message>
    <message>
        <source>Open Associated Scene…</source>
        <translation>Відкрити пов’язану сцену…</translation>
    </message>
    <message>
        <source>New Character…</source>
        <translation>Новий персонаж…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="49"/>
        <source>Ungrouped scenes</source>
        <translation>Сцени без розділу</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="55"/>
        <source>Reference notes</source>
        <translation>Довідкові нотатки</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="78"/>
        <source>Characters (%1)</source>
        <translation>Персонажі (%1)</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="85"/>
        <source>%1 — %2</source>
        <translation>%1 — %2</translation>
    </message>
    <message numerus="yes">
        <location filename="../app/ui/project_view.py" line="110"/>
        <source>%n words</source>
        <translation>
            <numerusform>%n слово</numerusform>
            <numerusform>%n слова</numerusform>
            <numerusform>%n слів</numerusform>
        </translation>
    </message>
    <message numerus="yes">
        <location filename="../app/ui/project_view.py" line="112"/>
        <source>At least %n words</source>
        <translation>
            <numerusform>Щонайменше %n слово</numerusform>
            <numerusform>Щонайменше %n слова</numerusform>
            <numerusform>Щонайменше %n слів</numerusform>
        </translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="213"/>
        <source>New Chapter</source>
        <translation>Новий розділ</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="214"/>
        <source>New Scene</source>
        <translation>Нова сцена</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="215"/>
        <source>New Reference Note</source>
        <translation>Нова довідкова нотатка</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="216"/>
        <source>Open</source>
        <translation>Відкрити</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="217"/>
        <source>Find Scenes Mentioning Character…</source>
        <translation>Знайти сцени зі згадкою персонажа…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="218"/>
        <source>Import Character Profile…</source>
        <translation>Імпортувати профіль персонажа…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="219"/>
        <source>Export Character Profile…</source>
        <translation>Експортувати профіль персонажа…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="220"/>
        <source>Add Relationship…</source>
        <translation>Додати зв’язок…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="221"/>
        <source>Manage Relationships…</source>
        <translation>Керувати зв’язками…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="222"/>
        <source>Duplicate</source>
        <translation>Дублювати</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="223"/>
        <source>Remove</source>
        <translation>Вилучити</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="224"/>
        <source>Rename</source>
        <translation>Перейменувати</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="225"/>
        <source>Move Up</source>
        <translation>Перемістити вище</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="226"/>
        <source>Move Down</source>
        <translation>Перемістити нижче</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="227"/>
        <source>Move to Chapter…</source>
        <translation>Перемістити до розділу…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="228"/>
        <source>Summarize Scene…</source>
        <translation>Підсумувати сцену…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="229"/>
        <source>Associate Characters…</source>
        <translation>Пов’язати персонажів…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="230"/>
        <source>Link Note…</source>
        <translation>Пов’язати нотатку…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="231"/>
        <source>Unlink Note…</source>
        <translation>Від’єднати нотатку…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="232"/>
        <source>Open Linked Item…</source>
        <translation>Відкрити пов’язаний елемент…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="233"/>
        <source>Check Continuity with Selected Scene…</source>
        <translation>Перевірити узгодженість із вибраною сценою…</translation>
    </message>
    <message>
        <location filename="../app/ui/project_view.py" line="234"/>
        <source>Import Scene…</source>
        <translation>Імпортувати сцену…</translation>
    </message>
</context>
<context>
    <name>RevisionHistoryDialog</name>
    <message><source>Changed manifest fields: %1</source><translation>Змінені поля маніфесту: %1</translation></message>
    <message><source>Item ID: %1</source><translation>Ідентифікатор елемента: %1</translation></message>
    <message><source>Character Association Added</source><translation>Зв’язок із персонажем додано</translation></message>
    <message><source>Character Association Removed</source><translation>Зв’язок із персонажем видалено</translation></message>
    <message><source>Character Association Changed</source><translation>Зв’язок із персонажем змінено</translation></message>
    <message><source>Character ID: %1</source><translation>Ідентифікатор персонажа: %1</translation></message>
    <message><source>Details Changed</source><translation>Деталі змінено</translation></message>
    <message><source>Character %1</source><translation>Персонаж: %1</translation></message>
    <message><source>Relationship %1</source><translation>Стосунки: %1</translation></message>
    <message><source>Path Changed</source><translation>Шлях змінено</translation></message>
    <message><source>Project %1</source><translation>Проєкт: %1</translation></message>
    <message><source>Path: %1 → %2</source><translation>Шлях: %1 → %2</translation></message>
    <message><source>Title: %1 → %2</source><translation>Назва: %1 → %2</translation></message>
    <message><source>Chapter Changed</source><translation>Розділ змінено</translation></message>
    <message><source>Chapter: %1 → %2</source><translation>Розділ: %1 → %2</translation></message>
    <message><source>Ungrouped</source><translation>Поза розділами</translation></message>
    <message><source>Chapter %1</source><translation>Розділ: %1</translation></message>
    <message><source>Link %1</source><translation>Зв’язок: %1</translation></message>
    <message><source>No chapter, scene, reference-note or link changes between these snapshots.</source><translation>Між цими знімками немає змін розділів, сцен, довідкових нотаток або зв’язків.</translation></message>
    <message><source>Previous Page</source><translation>Попередня сторінка</translation></message>
    <message><source>Next Page</source><translation>Наступна сторінка</translation></message>
    <message><source>Revision preview and comparison</source><translation>Попередній перегляд і порівняння редакцій</translation></message>
    <message><source>Delete Selected…</source><translation>Видалити вибране…</translation></message>
    <message><source>Delete revision snapshot</source><translation>Видалити знімок редакції</translation></message>
    <message><source>Delete snapshot ‘%1’ captured at %2? This cannot be undone.</source><translation>Видалити знімок «%1», створений %2? Цю дію неможливо скасувати.</translation></message>
    <message>
        <location filename="../app/ui/revision_history_dialog.py" line="24"/>
        <location filename="../app/ui/revision_history_dialog.py" line="29"/>
        <source>Revision snapshots</source>
        <translation>Знімки редакцій</translation>
    </message>
    <message>
        <location filename="../app/ui/revision_history_dialog.py" line="27"/>
        <source>Loading revision snapshots…</source>
        <translation>Завантаження знімків редакцій…</translation>
    </message>
    <message>
        <location filename="../app/ui/revision_history_dialog.py" line="32"/>
        <source>Compare Selected</source>
        <translation>Порівняти вибране</translation>
    </message>
    <message>
        <location filename="../app/ui/revision_history_dialog.py" line="36"/>
        <source>Revision comparison</source>
        <translation>Порівняння редакцій</translation>
    </message>
    <message>
        <source>%1 — %2 (%3 scenes, %4 notes)</source>
        <translation>%1 — %2 (сцен: %3, нотаток: %4)</translation>
    </message>
    <message>
        <source>%1 snapshot(s) loaded</source>
        <translation>Завантажено знімків: %1</translation>
    </message>
    <message>
        <source>; %1 unreadable</source>
        <translation>; не вдалося прочитати: %1</translation>
    </message>
    <message>
        <source>No valid snapshots; %1 unreadable</source>
        <translation>Немає придатних знімків; не вдалося прочитати: %1</translation>
    </message>
    <message>
        <source>No revision snapshots yet.</source>
        <translation>Знімків редакцій ще немає.</translation>
    </message>
    <message>
        <source>No scene or reference-note changes between these snapshots.</source>
        <translation>Між цими знімками немає змін сцен або довідкових нотаток.</translation>
    </message>
    <message>
        <source>Snapshots compared; no changes found.</source>
        <translation>Знімки порівняно; змін не знайдено.</translation>
    </message>
    <message>
        <source>Added</source>
        <translation>Додано</translation>
    </message>
    <message>
        <source>Removed</source>
        <translation>Видалено</translation>
    </message>
    <message>
        <source>Moved</source>
        <translation>Переміщено</translation>
    </message>
    <message>
        <source>Title Changed</source>
        <translation>Назву змінено</translation>
    </message>
    <message>
        <source>Text Changed</source>
        <translation>Текст змінено</translation>
    </message>
    <message>
        <source>Type Changed</source>
        <translation>Тип змінено</translation>
    </message>
    <message>
        <source>Reference Note %1</source>
        <translation>Довідкова нотатка: %1</translation>
    </message>
    <message>
        <source>Type: %1 → %2</source>
        <translation>Тип: %1 → %2</translation>
    </message>
    <message>
        <source>unknown</source>
        <translation>невідомо</translation>
    </message>
    <message>
        <source>%1 project item change(s) found.</source>
        <translation>Знайдено змін елементів проєкту: %1</translation>
    </message>
    <message>
        <source>Comparing snapshots…</source>
        <translation>Порівняння знімків…</translation>
    </message>
</context>
<context>
    <name>SettingsDialog</name>
    <message><source>Use hybrid retrieval for manual RAG completion</source><translation>Гібридний пошук для ручного RAG-продовження тексту</translation></message>
    <message><source>Embedding host</source><translation>Адреса векторизації</translation></message>
    <message><source>Embedding model (installed separately)</source><translation>Модель векторизації (встановлюється окремо)</translation></message>
    <message><source>Embedding text is sent only after a separate destination confirmation. Models are never downloaded automatically. Failures use a disclosed lexical fallback.</source><translation>Текст для векторизації надсилається лише після окремого підтвердження адреси. Моделі ніколи не завантажуються автоматично. У разі збою програма повідомляє про перехід до лексичного пошуку.</translation></message>
    <message><source>Server default</source><translation>Типове значення сервера</translation></message>
    <message><source>Ollama context window (tokens)</source><translation>Вікно контексту Ollama (токени)</translation></message>
    <message><source>An explicit window uses an approximate request budget and checks model capacity. Server default leaves capacity unchecked. Larger windows require more memory.</source><translation>Явно задане вікно використовує приблизний бюджет запиту та перевірку місткості моделі. Типове значення сервера залишає місткість неперевіреною. Більші вікна потребують більше пам’яті.</translation></message>
    <message><source>Invalid Ollama host</source><translation>Некоректна адреса Ollama</translation></message>
    <message><source>Enter an HTTP or HTTPS host URL without credentials or a path.</source><translation>Введіть адресу HTTP або HTTPS без облікових даних і шляху.</translation></message>
    <message><source>Invalid context template</source><translation>Некоректний шаблон контексту</translation></message>
    <message><source>The context template must include {context}.</source><translation>Шаблон контексту має містити {context}.</translation></message>
    <message><source>Include project context in automatic completions</source><translation>Додавати контекст проєкту до автоматичних продовжень</translation></message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="35"/>
        <source>AI Settings</source>
        <translation>Налаштування ШІ</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="43"/>
        <source>Instructions that define the AI&apos;s completion role</source>
        <translation>Інструкції щодо ролі ШІ під час продовження тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="46"/>
        <source>Use {context} and {language} placeholders</source>
        <translation>Використовуйте заповнювачі {context} і {language}</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="49"/>
        <source>Enable completion</source>
        <translation>Увімкнути продовження тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="65"/>
        <source>Enable spellchecking</source>
        <translation>Увімкнути перевірку правопису</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="67"/>
        <source>Automatic spellcheck</source>
        <translation>Автоматична перевірка правопису</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="71"/>
        <source>Automatic</source>
        <translation>Автоматично</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="76"/>
        <source>System default</source>
        <translation>Мова системи</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="91"/>
        <source>Wrap long lines</source>
        <translation>Переносити довгі рядки</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="93"/>
        <source>Show line numbers</source>
        <translation>Показувати номери рядків</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="95"/>
        <source>Automatically save project scenes and notes</source>
        <translation>Автоматично зберігати сцени й нотатки проєкту</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="105"/>
        <source>Ollama host</source>
        <translation>Адреса Ollama</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="107"/>
        <source>Text used for AI requests is sent to this configured Ollama host.</source>
        <translation>Текст для запитів ШІ надсилається на вказаний сервер Ollama.</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="109"/>
        <source>Model</source>
        <translation>Модель</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="110"/>
        <source>Test connection</source>
        <translation>Перевірити з’єднання</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="115"/>
        <source>Autosave after idle (ms)</source>
        <translation>Автозбереження після простою (мс)</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="116"/>
        <source>Connection</source>
        <translation>З’єднання</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="120"/>
        <source>Writing language</source>
        <translation>Мова тексту</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="121"/>
        <source>Interface language</source>
        <translation>Мова інтерфейсу</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="122"/>
        <source>Interface language changes take effect after restart.</source>
        <translation>Зміна мови інтерфейсу набуде чинності після перезапуску.</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="123"/>
        <source>Font</source>
        <translation>Шрифт</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="124"/>
        <source>Font size</source>
        <translation>Розмір шрифту</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="125"/>
        <source>Tab width</source>
        <translation>Ширина табуляції</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="128"/>
        <source>Writing</source>
        <translation>Письмо</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="133"/>
        <source>Completion delay (ms)</source>
        <translation>Затримка продовження тексту (мс)</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="134"/>
        <source>Maximum suggestion length</source>
        <translation>Максимальна довжина пропозиції</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="135"/>
        <source>Temperature</source>
        <translation>Температура</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="136"/>
        <source>Context size (chars)</source>
        <translation>Розмір контексту (символів)</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="139"/>
        <source>AI assistance</source>
        <translation>Допомога ШІ</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="144"/>
        <source>Advanced prompt instructions. Most users can leave these unchanged.</source>
        <translation>Додаткові інструкції для запитів. Зазвичай їх не потрібно змінювати.</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="146"/>
        <source>AI role</source>
        <translation>Роль ШІ</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="147"/>
        <source>Context template</source>
        <translation>Шаблон контексту</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="148"/>
        <source>Advanced prompts</source>
        <translation>Додаткові інструкції</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="155"/>
        <source>OK</source>
        <translation>Гаразд</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="156"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="158"/>
        <source>Reset to defaults</source>
        <translation>Відновити типові значення</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="167"/>
        <source>Enter both a host and model.</source>
        <translation>Укажіть адресу сервера й модель.</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="169"/>
        <source>Testing model connection…</source>
        <translation>Перевірка з’єднання з моделлю…</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="175"/>
        <source>Connected; model “%1” is available.</source>
        <translation>З’єднання встановлено; модель «%1» доступна.</translation>
    </message>
    <message>
        <location filename="../app/ui/settings_dialog.py" line="181"/>
        <source>Could not connect or find “%1”. Check Ollama is running and run `ollama pull %1` if needed.</source>
        <translation>Не вдалося з’єднатися або знайти модель «%1». Перевірте, чи запущено Ollama, і за потреби виконайте `ollama pull %1`.</translation>
    </message>

    <message><source>Use retrieval for automatic inline completion</source><translation>Використовувати пошук контексту для автоматичних inline-підказок</translation></message>
    <message><source>Use hybrid retrieval for RAG completion</source><translation>Використовувати гібридний пошук для RAG-продовження тексту</translation></message>
</context>
<context>
    <name>WritingGoalDialog</name>
    <message>
        <location filename="../app/ui/writing_goal_dialog.py" line="15"/>
        <source>Daily writing goal</source>
        <translation>Щоденна ціль письма</translation>
    </message>
    <message>
        <location filename="../app/ui/writing_goal_dialog.py" line="18"/>
        <source>Off</source>
        <translation>Вимкнено</translation>
    </message>
    <message>
        <location filename="../app/ui/writing_goal_dialog.py" line="26"/>
        <source>Daily word goal</source>
        <translation>Щоденна ціль слів</translation>
    </message>
    <message>
        <location filename="../app/ui/writing_goal_dialog.py" line="27"/>
        <source>Measure</source>
        <translation>Показник</translation>
    </message>
    <message>
        <location filename="../app/ui/writing_goal_dialog.py" line="34"/>
        <source>OK</source>
        <translation>Гаразд</translation>
    </message>
    <message>
        <location filename="../app/ui/writing_goal_dialog.py" line="35"/>
        <source>Cancel</source>
        <translation>Скасувати</translation>
    </message>
    <message>
        <source>Active scene/document words</source>
        <translation>Слова в активній сцені або документі</translation>
    </message>
    <message>
        <source>Project manuscript words</source>
        <translation>Слова в рукописі проєкту</translation>
    </message>
    <message>
        <source>Words newly written today</source>
        <translation>Слова, написані сьогодні</translation>
    </message>
</context>
<context>
    <name>AIActivityPanel</name>
    <message><source>AI activity</source><translation>Активність ШІ</translation></message>
    <message><source>AI tasks for this session. Manuscript text is not shown.</source><translation>Завдання ШІ поточного сеансу. Текст рукопису не показується.</translation></message>
    <message><source>AI tasks</source><translation>Завдання ШІ</translation></message>
    <message><source>Cancel task</source><translation>Скасувати завдання</translation></message>
    <message><source>Show progress</source><translation>Показати перебіг</translation></message>
    <message><source>Retry</source><translation>Повторити</translation></message>
    <message><source>Reopen the original document before retrying.</source><translation>Відкрийте початковий документ перед повторною спробою.</translation></message>
    <message><source>Show AI activity</source><translation>Показати активність ШІ</translation></message>
    <message><source>AI tasks in progress</source><translation>Завдання ШІ виконуються</translation></message>
    <message><source>Queued</source><translation>У черзі</translation></message>
    <message><source>Running</source><translation>Виконується</translation></message>
    <message><source>Cancelling…</source><translation>Скасування…</translation></message>
    <message><source>Cancelling after the current request…</source><translation>Скасування після поточного запиту…</translation></message>
    <message><source>Cancelled</source><translation>Скасовано</translation></message>
    <message><source>Completed</source><translation>Завершено</translation></message>
    <message><source>Failed — check the workflow message</source><translation>Помилка — перегляньте повідомлення завдання</translation></message>
    <message><source>Discarded: context changed</source><translation>Відхилено: контекст змінився</translation></message>
    <message><source>Character development</source><translation>Розвиток персонажа</translation></message>
    <message><source>Character suggestions</source><translation>Пропозиції для персонажа</translation></message>
    <message><source>Text generation</source><translation>Генерування тексту</translation></message>
    <message><source>Project analysis</source><translation>Аналіз проєкту</translation></message>
    <message><source>Text completion</source><translation>Продовження тексту</translation></message>
    <message><source>Spellcheck</source><translation>Перевірка правопису</translation></message>
    <message><source>Project outline</source><translation>План проєкту</translation></message>
    <message><source>Story suggestions</source><translation>Пропозиції для історії</translation></message>
    <message><source>Auto-pilot generation</source><translation>Генерування автопілотом</translation></message>
    <message><source>Auto-writer</source><translation>Автописьменник</translation></message>
    <message><source>Project translation</source><translation>Переклад проєкту</translation></message>
    <message><source>Applying changes…</source><translation>Застосування змін…</translation></message>
    <message><source>Test AI connection</source><translation>Перевірка з’єднання із ШІ</translation></message>
    <message><source>AI connection</source><translation>З’єднання із ШІ</translation></message>
    <message><source>%1 of %2 completed — %3</source><translation>Завершено %1 з %2 — %3</translation></message>
</context>
<context>
    <name>CompletionNotesDialog</name>
    <message><source>Completion Reference Notes</source><translation>Довідкові нотатки для продовження</translation></message>
    <message><source>Select reference notes to include in project-scene completions for this session.</source><translation>Виберіть довідкові нотатки для продовження сцен проєкту в цьому сеансі.</translation></message>
    <message><source>Reference notes included in completions</source><translation>Довідкові нотатки, включені до продовжень</translation></message>
</context>
<context>
    <name>CompletionContextDialog</name>
    <message><source>Review completion context</source><translation>Перегляд контексту продовження</translation></message>
    <message><source>Destination: %1</source><translation>Адреса: %1</translation></message>
    <message><source>Captured completion context</source><translation>Зафіксований контекст продовження</translation></message>
    <message><source>Send completion request</source><translation>Надіслати запит на продовження</translation></message>
</context>
<context>
    <name>SpellcheckReviewDialog</name>
    <message><source>Review spelling and grammar</source><translation>Перегляд правопису та граматики</translation></message>
    <message><source>Select the corrections to apply. Cancel leaves the document unchanged.</source><translation>Виберіть виправлення для застосування. Скасування не змінює документ.</translation></message>
    <message><source>Spelling and grammar findings</source><translation>Зауваження до правопису та граматики</translation></message>
</context>
<context>
    <name>ProjectTranslationReviewDialog</name>
    <message><source>Review project translation</source><translation>Перегляд перекладу проєкту</translation></message>
    <message><source>Review the complete translation. Apply commits all items together.</source><translation>Перегляньте повний переклад. Застосування зберігає всі елементи разом.</translation></message>
    <message><source>Translation items</source><translation>Елементи перекладу</translation></message>
    <message><source>Original text</source><translation>Початковий текст</translation></message>
    <message><source>Translated text</source><translation>Перекладений текст</translation></message>
    <message><source>Original</source><translation>Оригінал</translation></message>
    <message><source>Translation</source><translation>Переклад</translation></message>
    <message><source>Full name</source><translation>Повне ім’я</translation></message>
    <message><source>Display name</source><translation>Ім’я для показу</translation></message>
    <message><source>Aliases</source><translation>Псевдоніми</translation></message>
    <message><source>Role</source><translation>Роль</translation></message>
    <message><source>Description</source><translation>Опис</translation></message>
    <message><source>Primary motivation</source><translation>Головна мотивація</translation></message>
    <message><source>Secondary motivations</source><translation>Другорядні мотивації</translation></message>
    <message><source>Desires</source><translation>Бажання</translation></message>
    <message><source>Needs</source><translation>Потреби</translation></message>
    <message><source>Obstacles</source><translation>Перешкоди</translation></message>
    <message><source>Risks they accept</source><translation>Ризики, на які погоджується</translation></message>
    <message><source>Things they refuse to do</source><translation>Те, чого не робитиме</translation></message>
    <message><source>Internal conflicts</source><translation>Внутрішні конфлікти</translation></message>
    <message><source>Background</source><translation>Минуле</translation></message>
    <message><source>Personality</source><translation>Особистість</translation></message>
    <message><source>Goals</source><translation>Цілі</translation></message>
    <message><source>Knowledge and secrets</source><translation>Знання й таємниці</translation></message>
    <message><source>Arc notes</source><translation>Нотатки про розвиток</translation></message>
    <message><source>Age</source><translation>Вік</translation></message>
    <message><source>Occupation</source><translation>Заняття</translation></message>
    <message><source>Origin and culture</source><translation>Походження й культура</translation></message>
    <message><source>Appearance</source><translation>Зовнішність</translation></message>
    <message><source>History</source><translation>Історія</translation></message>
    <message><source>Status and affiliations</source><translation>Суспільний статус і належність</translation></message>
    <message><source>Personality traits</source><translation>Риси характеру</translation></message>
    <message><source>Strengths</source><translation>Сильні сторони</translation></message>
    <message><source>Weaknesses</source><translation>Слабкі сторони</translation></message>
    <message><source>Fears</source><translation>Страхи</translation></message>
    <message><source>Values and beliefs</source><translation>Цінності й переконання</translation></message>
    <message><source>Habits</source><translation>Звички</translation></message>
    <message><source>Emotional triggers</source><translation>Емоційні подразники</translation></message>
    <message><source>Contradictions</source><translation>Суперечності</translation></message>
    <message><source>Speech patterns</source><translation>Особливості мовлення</translation></message>
    <message><source>Attitudes</source><translation>Ставлення</translation></message>
    <message><source>Status</source><translation>Стан</translation></message>
    <message><source>Notes</source><translation>Нотатки</translation></message>
    <message><source>Statement</source><translation>Твердження</translation></message>
    <message><source>Initial worldview</source><translation>Початковий світогляд</translation></message>
    <message><source>Initial state</source><translation>Початковий стан</translation></message>
    <message><source>Desired transformation</source><translation>Бажане перетворення</translation></message>
    <message><source>Lessons</source><translation>Уроки</translation></message>
    <message><source>Turning points</source><translation>Поворотні моменти</translation></message>
    <message><source>Expected end state</source><translation>Очікуваний кінцевий стан</translation></message>
    <message><source>Current state</source><translation>Поточний стан</translation></message>
    <message><source>Unresolved conflicts</source><translation>Невирішені конфлікти</translation></message>
    <message><source>Relationship type</source><translation>Тип зв’язку</translation></message>
    <message><source>Emotional attitude</source><translation>Емоційне ставлення</translation></message>
    <message><source>Shared secrets or conflicts</source><translation>Спільні таємниці або конфлікти</translation></message>
    <message><source>Development notes</source><translation>Нотатки про розвиток</translation></message>
    <message><source>Scene purpose</source><translation>Мета в сцені</translation></message>
    <message><source>Scene-relevant goals</source><translation>Цілі, важливі для сцени</translation></message>
    <message><source>State changes</source><translation>Зміни стану</translation></message>
    <message><source>Value</source><translation>Значення</translation></message>
    <message><source>Previous value</source><translation>Попереднє значення</translation></message>
    <message><source>Evidence</source><translation>Свідчення</translation></message>
    <message><source>Character profile</source><translation>Профіль персонажа</translation></message>
    <message><source>Character relationship</source><translation>Стосунки персонажа</translation></message>
    <message><source>Scene development</source><translation>Розвиток у сценах</translation></message>
</context>
<context>
    <name>AutoWriterReviewDialog</name>
    <message><source>Validated passages from the exact generation request (partial evidence only)</source><translation>Перевірені уривки з точного запиту генерації (лише часткові докази)</translation></message>
    <message><source>Captured source evidence</source><translation>Захоплені докази з джерел</translation></message>
    <message><source>Partial retrieval cannot establish project-wide consistency or prove that evidence is absent.</source><translation>Частковий пошук не може підтвердити узгодженість усього проєкту або довести відсутність доказів.</translation></message>
    <message><source>Review Auto-writer drafts</source><translation>Перегляд чернеток автопису</translation></message>
    <message><source>Select drafts to apply together. Later drafts may depend on earlier drafts, including drafts you reject.</source><translation>Виберіть чернетки для спільного застосування. Пізніші чернетки можуть залежати від попередніх, зокрема відхилених.</translation></message>
    <message><source>Scene drafts</source><translation>Чернетки сцен</translation></message>
    <message><source>Draft preview</source><translation>Перегляд чернетки</translation></message>
</context>
<context>
    <name>SettingsDialog</name>
    <message><source>Show streaming preview for generated text</source><translation>Показувати поступовий перегляд згенерованого тексту</translation></message>
</context>
<context>
    <name>StreamingPreviewDialog</name>
    <message><source>Generating text</source><translation>Генерування тексту</translation></message>
    <message><source>This preview is provisional. Review the finished draft before inserting it.</source><translation>Цей перегляд попередній. Перегляньте готову чернетку перед вставленням.</translation></message>
    <message><source>Provisional generated text</source><translation>Попередній згенерований текст</translation></message>
    <message><source>Cancel</source><translation>Скасувати</translation></message>
</context>
<context>
    <name>MainWindow</name>
    <message><source>Markdown Preview</source><translation>Перегляд Markdown</translation></message>
</context>
<context>
    <name>MarkdownPreview</name>
    <message><source>Preview shows only the beginning of this document; external resources are disabled.</source><translation>Перегляд показує лише початок документа; зовнішні ресурси вимкнено.</translation></message>
    <message><source>Markdown preview</source><translation>Перегляд Markdown</translation></message>
    <message><source>No active document.</source><translation>Немає активного документа.</translation></message>
    <message><source>Document is too large to preview safely.</source><translation>Документ завеликий для безпечного перегляду.</translation></message>
    <message><source>Updating preview…</source><translation>Оновлення перегляду…</translation></message>
    <message><source>Read-only preview; external resources are disabled.</source><translation>Перегляд лише для читання; зовнішні ресурси вимкнено.</translation></message>
    <message><source>Could not render this Markdown preview.</source><translation>Не вдалося створити перегляд Markdown.</translation></message>
</context>
<context>
    <name>PdfOptionsDialog</name>
    <message><source>Include chapter headings</source><translation>Додавати заголовки розділів</translation></message>
    <message><source>Scenes to include</source><translation>Сцени для включення</translation></message>
    <message><source>Scenes to include (unchecked scenes are omitted):</source><translation>Сцени для включення (непозначені сцени буде пропущено):</translation></message>
    <message><source>Include scene headings</source><translation>Додавати заголовки сцен</translation></message>
    <message><source>Book PDF options</source><translation>Параметри книги PDF</translation></message>
    <message><source>Title</source><translation>Назва</translation></message>
    <message><source>Author</source><translation>Автор</translation></message>
    <message><source>Page size</source><translation>Розмір сторінки</translation></message>
    <message><source>OK</source><translation>Гаразд</translation></message>
    <message><source>Cancel</source><translation>Скасувати</translation></message>
</context>
<context>
    <name>MainWindow</name>
    <message><source>Navigation Back</source><translation>Назад у навігації</translation></message>
    <message><source>Navigation Forward</source><translation>Уперед у навігації</translation></message>
    <message><source>No available navigation history.</source><translation>Немає доступних записів історії навігації.</translation></message>
</context>
<context>
    <name>CharacterDialog</name>
    <message><source>No portrait</source><translation>Портрет відсутній</translation></message>
    <message><source>Loading portrait…</source><translation>Завантаження портрета…</translation></message>
    <message><source>Character portrait</source><translation>Портрет персонажа</translation></message>
    <message><source>Choose Portrait…</source><translation>Вибрати портрет…</translation></message>
    <message><source>Remove Portrait</source><translation>Видалити портрет</translation></message>
    <message><source>Portrait</source><translation>Портрет</translation></message>
    <message><source>Suggest Scene Development with AI…</source><translation>Запропонувати розвиток у сцені за допомогою ШІ…</translation></message>
    <message><source>Choose portrait</source><translation>Вибрати портрет</translation></message>
    <message><source>Images (*.png *.jpg *.jpeg)</source><translation>Зображення (*.png *.jpg *.jpeg)</translation></message>
    <message><source>Portrait could not be loaded.</source><translation>Не вдалося завантажити портрет.</translation></message>
    <message><source>Portrait error</source><translation>Помилка портрета</translation></message>
    <message><source>No open associated scene</source><translation>Немає відкритої пов’язаної сцени</translation></message>
    <message><source>Open a scene associated with this character before requesting suggestions.</source><translation>Перш ніж запитувати пропозиції, відкрийте сцену, пов’язану з цим персонажем.</translation></message>
    <message><source>Choose an open associated scene:</source><translation>Виберіть відкриту пов’язану сцену:</translation></message>
    <message><source>Empty scene</source><translation>Порожня сцена</translation></message>
    <message><source>The selected scene has no text to review.</source><translation>Вибрана сцена не містить тексту для перегляду.</translation></message>
    <message><source>Send this profile and the selected scene excerpt to %1 (model %2)? Requests and responses appear in AI diagnostics.</source><translation>Надіслати цей профіль і уривок вибраної сцени до %1 (модель %2)? Запити та відповіді відображаються в діагностиці ШІ.</translation></message>
    <message><source>Context changed</source><translation>Контекст змінився</translation></message>
    <message><source>The profile, scene, or project changed. Please try again.</source><translation>Профіль, сцена або проєкт змінилися. Спробуйте ще раз.</translation></message>
    <message><source>No suggestions</source><translation>Немає пропозицій</translation></message>
    <message><source>The model returned no supported character updates.</source><translation>Модель не повернула підтримуваних оновлень персонажа.</translation></message>
    <message><source>Review character development</source><translation>Переглянути розвиток персонажа</translation></message>
    <message><source>Select individual suggestions to stage in the profile. Save the profile to keep them.</source><translation>Виберіть окремі пропозиції для внесення до профілю. Збережіть профіль, щоб їх залишити.</translation></message>
    <message><source>Character development failed</source><translation>Не вдалося запропонувати розвиток персонажа</translation></message>
</context>
<context>
    <name>MainWindow</name>
    <message><source>Open failed</source><translation>Не вдалося відкрити</translation></message>
    <message><source>Open file</source><translation>Відкрити файл</translation></message>
    <message><source>Opening file…</source><translation>Відкриття файлу…</translation></message>
    <message><source>Save failed</source><translation>Не вдалося зберегти</translation></message>
    <message><source>That file is already open in another tab.</source><translation>Цей файл уже відкрито в іншій вкладці.</translation></message>
    <message><source>Another tab is already saving to that file.</source><translation>Інша вкладка вже зберігає дані в цей файл.</translation></message>
    <message><source>Writing Goal History…</source><translation>Історія цілі письма…</translation></message>
    <message><source>Clear Writing Goal History…</source><translation>Очистити історію цілі письма…</translation></message>
    <message><source>Clear writing goal history</source><translation>Очистити історію цілі письма</translation></message>
    <message><source>Remove all locally stored goal progress? Manuscript text and the goal settings will not change.</source><translation>Видалити весь локально збережений прогрес цілі? Текст рукопису та налаштування цілі не зміняться.</translation></message>
    <message><source>The file is being saved. Try opening it again when saving finishes.</source><translation>Файл зберігається. Спробуйте відкрити його знову після завершення збереження.</translation></message>
    <message><source>Saving file…</source><translation>Збереження файлу…</translation></message>
    <message><source>Old recovery data could not be removed: {error}</source><translation>Не вдалося видалити старі дані відновлення: {error}</translation></message>
    <message><source>Autosave failed: {error}</source><translation>Не вдалося автоматично зберегти: {error}</translation></message>
</context>
<context>
    <name>AutoWriterReviewDialog</name>
    <message><source>Use arrow keys to choose a draft and Space to include or exclude it.</source><translation>Виберіть чернетку клавішами зі стрілками та натисніть пробіл, щоб включити або виключити її.</translation></message>
</context>
<context>
    <name>SpellcheckReviewDialog</name>
    <message><source>Use arrow keys to choose a finding and Space to include or exclude it.</source><translation>Виберіть зауваження клавішами зі стрілками та натисніть пробіл, щоб включити або виключити його.</translation></message>
</context>
<context>
    <name>AIDebugWindow</name>
    <message><source>Ollama Debug</source><translation>Діагностика Ollama</translation></message>
    <message><source>Requests can contain document text. This debug history is kept only in memory.</source><translation>Запити можуть містити текст документа. Ця історія діагностики зберігається лише в пам’яті.</translation></message>
    <message><source>Copy</source><translation>Копіювати</translation></message>
    <message><source>Clear</source><translation>Очистити</translation></message>
</context>
<context>
    <name>ExportPreviewDialog</name>
    <message><source>Preview manuscript export</source><translation>Попередній перегляд експорту рукопису</translation></message>
    <message><source>Review the captured export. Export writes this version without saving source documents.</source><translation>Перегляньте зафіксований результат експорту. Експорт запише цю версію без збереження вихідних документів.</translation></message>
    <message><source>Captured manuscript export</source><translation>Зафіксований результат експорту рукопису</translation></message>
    <message><source>Only the beginning is displayed; export includes the entire captured manuscript.</source><translation>Показано лише початок; експорт міститиме весь зафіксований рукопис.</translation></message>
    <message><source>Export</source><translation>Експортувати</translation></message>
</context>
<context>
    <name>WritingGoalHistoryDialog</name>
    <message><source>Writing goal history</source><translation>Історія цілі письма</translation></message>
    <message><source>Approximate newly written words across stored document identities, by local date. Undo and redo can change counts; only an enabled, unpaused goal records progress. Document and project counts are the last complete observations for each local day; older observations may be unavailable.</source><translation>Приблизна кількість нових слів за збереженими ідентифікаторами документів і місцевою датою. Скасування та повторення можуть змінювати кількість; прогрес записується лише для ввімкненої та непризупиненої цілі. Кількість слів документа й проєкту — останнє повне значення за кожну місцеву дату; давніші значення можуть бути недоступні.</translation></message>
    <message><source>Local date</source><translation>Місцева дата</translation></message>
    <message><source>Measure</source><translation>Показник</translation></message>
    <message><source>Approximate words</source><translation>Приблизна кількість слів</translation></message>
    <message><source>Daily writing goal history</source><translation>Щоденна історія цілі письма</translation></message>
    <message><source>Newly written words</source><translation>Нові написані слова</translation></message>
    <message><source>All stored documents</source><translation>Усі збережені документи</translation></message>
    <message><source>Active document words</source><translation>Слова активного документа</translation></message>
    <message><source>Project manuscript words</source><translation>Слова рукопису проєкту</translation></message>
    <message><source>Document or project</source><translation>Документ або проєкт</translation></message>
    <message><source>Words</source><translation>Слова</translation></message>
    <message><source>Close</source><translation>Закрити</translation></message>
</context>
<context>
    <name>RetrievalIndexDialog</name>
    <message><source>Retrieval Index</source><translation>Індекс пошуку контексту</translation></message>
    <message><source>This local cache contains saved manuscript and character text and can be rebuilt from project files. Unsaved edits are not stored. Index maintenance is local.</source><translation>Цей локальний кеш містить збережені тексти рукопису й персонажів; його можна перебудувати з файлів проєкту. Незбережені зміни не зберігаються в кеші. Обслуговування індексу виконується локально.</translation></message>
    <message><source>Checking index…</source><translation>Перевірка індексу…</translation></message>
    <message><source>Retrieval index status</source><translation>Стан індексу пошуку контексту</translation></message>
    <message><source>Cache directory: {path}</source><translation>Каталог кешу: {path}</translation></message>
    <message><source>Check Status</source><translation>Перевірити стан</translation></message>
    <message><source>Refresh</source><translation>Оновити</translation></message>
    <message><source>Rebuild</source><translation>Перебудувати</translation></message>
    <message><source>Delete Cache</source><translation>Видалити кеш</translation></message>
    <message><source>Cancel Operation</source><translation>Скасувати операцію</translation></message>
    <message><source>Close</source><translation>Закрити</translation></message>
    <message><source>Cancelling…</source><translation>Скасування…</translation></message>
    <message><source>Working…</source><translation>Виконується…</translation></message>
    <message><source>Ready: {sources} sources, {chunks} passages. Refresh to check saved changes.</source><translation>Готово: {sources} джерел, {chunks} фрагментів. Оновіть індекс, щоб перевірити збережені зміни.</translation></message>
    <message><source>Incomplete: {sources} sources, {chunks} passages. Some sources were omitted.</source><translation>Неповний індекс: {sources} джерел, {chunks} фрагментів. Деякі джерела пропущено.</translation></message>
    <message><source>No index. Refresh or rebuild to create it from saved project files.</source><translation>Індексу немає. Оновіть або перебудуйте його зі збережених файлів проєкту.</translation></message>
    <message><source>SQLite FTS5 is unavailable. Editing and existing AI workflows remain available.</source><translation>SQLite FTS5 недоступний. Редагування та наявні функції ШІ залишаються доступними.</translation></message>
    <message><source>Index format changed. Refresh or rebuild before using it.</source><translation>Формат індексу змінився. Оновіть або перебудуйте його перед використанням.</translation></message>
    <message><source>Index could not be read. Try rebuilding it.</source><translation>Не вдалося прочитати індекс. Спробуйте перебудувати його.</translation></message>
    <message><source>{count} additional source diagnostics.</source><translation>Додаткових діагностичних повідомлень джерел: {count}.</translation></message>
    <message><source>Index operation failed: {error}</source><translation>Не вдалося виконати операцію з індексом: {error}</translation></message>
    <message><source>Operation cancelled. Check status before retrying.</source><translation>Операцію скасовано. Перевірте стан перед повторною спробою.</translation></message>
    <message><source>Project changed. Close and reopen index maintenance.</source><translation>Проєкт змінився. Закрийте й повторно відкрийте обслуговування індексу.</translation></message>
</context>
<context>
    <name>RAGCompletionDialog</name>
    <message><source>Retrieval mode: %1</source><translation>Режим пошуку контексту: %1</translation></message>
    <message><source>Embedding destination</source><translation>Адреса векторизації</translation></message>
    <message><source>Send the query and eligible project passages (including unsaved text) to %1 using %2 for embeddings? This destination may be remote. Requests appear in AI diagnostics. Saved-source vectors are cached locally; unsaved vectors stay in memory. Rebuilding can send newly included sources. No model is downloaded. Generation requires its separate review afterwards.</source><translation>Надіслати запит і дозволені уривки проєкту (включно з незбереженим текстом) до %1 для векторизації моделлю %2? Адреса може бути віддаленою. Запити відображаються в діагностиці ШІ. Вектори збережених джерел кешуються локально; вектори незбереженого тексту залишаються в пам’яті. Перебудова може надсилати нові включені джерела. Моделі не завантажуються. Подальша генерація потребує окремого перегляду.</translation></message>
    <message><source>--- SOURCE MANIFEST (not sent) ---</source><translation>--- МАНІФЕСТ ДЖЕРЕЛ (не надсилається) ---</translation></message>
    <message>
        <source>Review the exact prompt and source manifest below. Buffer revisions identify open text; null revisions identify disk text. Budget values are conservative token estimates, not exact tokenizer counts. Coverage notices and omitted sources are listed in the manifest. Check sources to exclude, then rebuild before sending.</source>
        <translation>Перегляньте точний запит і маніфест джерел нижче. Ревізії буфера позначають відкритий текст; null позначає текст із диска. Значення бюджету — консервативна оцінка токенів, а не точний підрахунок токенізатором. Маніфест містить повідомлення про покриття та пропущені джерела. Позначте джерела для виключення й перебудуйте контекст перед надсиланням.</translation>
    </message>
    <message>
        <source>Sources to exclude</source>
        <translation>Джерела для виключення</translation>
    </message>
    <message>
        <source>Rebuild context</source>
        <translation>Перебудувати контекст</translation>
    </message>
    <message>
        <source>RAG completion requires an open project scene.</source>
        <translation>Для RAG-продовження тексту відкрийте сцену проєкту.</translation>
    </message>
    <message>
        <source>Set an explicit Ollama token window in AI Settings before using RAG completion.</source>
        <translation>Перед використанням RAG-продовження тексту задайте явне токенне вікно Ollama в налаштуваннях ШІ.</translation>
    </message>
    <message>
        <source>Project sources changed; review a new completion context.</source>
        <translation>Джерела проєкту змінилися; перегляньте новий контекст продовження тексту.</translation>
    </message>
    <message>
        <source>Captured role instructions</source>
        <translation>Збережені інструкції ролі</translation>
    </message>
    <message>
        <source>Token budget: window %1; output reserve %2; safety %3; message overhead %4; estimated remaining %5.</source>
        <translation>Бюджет токенів: вікно %1; резерв відповіді %2; запас %3; накладні витрати повідомлення %4; орієнтовний залишок %5.</translation>
    </message>
    <message>
        <source>Project generation requires an open project and an explicit Ollama token window.</source>
        <translation>Для генерації з контекстом проєкту потрібні відкритий проєкт і явно задане вікно контексту Ollama в токенах.</translation>
    </message>
    <message>
        <source>Generate with Project Context…</source>
        <translation>Генерувати з контекстом проєкту…</translation>
    </message>
    <message>
        <source>Describe what you want the AI to write:</source>
        <translation>Опишіть, що має написати ШІ:</translation>
    </message>
    <message>
        <source>Current scene context</source>
        <translation>Контекст поточної сцени</translation>
    </message>
    <message>
        <source>Include the selected text, or the whole current scene when nothing is selected, as required context? No uses only your prompt to search the project.</source>
        <translation>Включити виділений текст або всю поточну сцену, якщо нічого не виділено, як обов’язковий контекст? «Ні» використовує лише ваш запит для пошуку в проєкті.</translation>
    </message>
</context>
<context>
    <name>AutoWriterContextReview</name>
    <message><source>Auto-writer keeps all full reference notes, profiles and recorded development in the mandatory prompt. The manifest describes optional manuscript retrieval; omitting a reference from that search does not remove it from the prompt. Earlier generated drafts are provisional and may later be rejected.</source><translation>Автоматичне написання зберігає всі повні довідкові нотатки, профілі та записаний розвиток в обов’язковому запиті. Маніфест описує додатковий пошук у рукописі; пропуск довідкового джерела в цьому пошуку не вилучає його із запиту. Згенеровані раніше чернетки ще не прийняті й можуть бути відхилені.</translation></message>
    <message><source>Review Auto-writer context</source><translation>Перегляд контексту автоматичного написання</translation></message>
    <message><source>Review analysis and character context</source><translation>Перегляд контексту аналізу та персонажів</translation></message>
    <message><source>Required inputs cannot be excluded. Background coverage is partial. Earlier manuscript order does not prove story chronology; mentions do not establish presence or knowledge. Only the selected scene excerpt can support arc updates. No embeddings are sent.</source><translation>Обов’язкові вхідні дані не можна виключити. Охоплення фонових джерел часткове. Попереднє місце в рукописі не доводить хронологію подій; згадки не встановлюють присутність чи знання. Лише вибраний уривок сцени може підтверджувати зміни арки. Ембединги не надсилаються.</translation></message>
</context>
<context>
    <name>InlineRetrieval</name>
    <message><source>Automatic embedding destination</source><translation>Адреса автоматичних ембедингів</translation></message>
    <message><source>Allow automatic query embeddings at the destination below? Only existing saved-source vectors are reused; typing never creates document vectors. The query may include unsaved text and associated character names. This host may be remote; requests appear in AI diagnostics. Declining keeps lexical retrieval for this settings session. No model is downloaded.</source><translation>Дозволити автоматичні ембединги запитів за вказаною нижче адресою? Використовуються лише готові вектори збережених джерел; набір тексту не створює векторів документів. Запит може містити незбережений текст та імена пов’язаних персонажів. Сервер може бути віддаленим; запити відображаються в діагностиці ШІ. Відмова залишає лексичний пошук на час цього сеансу налаштувань. Моделі не завантажуються.</translation></message>
    <message><source>Automatic retrieval needs an explicit Ollama token window; suggestion skipped.</source><translation>Для автоматичного пошуку явно задайте вікно токенів Ollama; підказку пропущено.</translation></message>
    <message><source>Open project buffers exceed automatic capture limits; suggestion skipped.</source><translation>Відкриті буфери проєкту перевищують межі автоматичного захоплення; підказку пропущено.</translation></message>
    <message><source>Project sources changed; automatic suggestion discarded.</source><translation>Джерела проєкту змінилися; автоматичну підказку відкинуто.</translation></message>
    <message><source>Automatic context capture expired; suggestion skipped.</source><translation>Час захоплення автоматичного контексту вичерпано; підказку пропущено.</translation></message>
    <message><source>No retrieved inline suggestion is displayed.</source><translation>Зараз немає показаної inline-підказки з пошуком контексту.</translation></message>
    <message><source>Apply exclusions for future suggestions</source><translation>Застосувати виключення для наступних підказок</translation></message>
</context>
<context>
    <name>AutoWriterContextReview</name>
    <message><source>Review translation context</source><translation>Перегляд контексту перекладу</translation></message>
    <message><source>The full target and approved glossary are required. Optional passages are usage examples only. Exclusions persist for this run. No embeddings are sent.</source><translation>Повний цільовий текст і погоджений словник є обов’язковими. Додаткові уривки — лише приклади вживання. Виключення діють протягом цього запуску. Запити векторизації не надсилаються.</translation></message>
    <message><source>Review spelling dictionary</source><translation>Перегляд словника правопису</translation></message>
    <message><source>Only the target text, names and reference-note titles are sent. No manuscript examples or embeddings are included. Dictionary matches never hide validated corrections.</source><translation>Надсилаються лише цільовий текст, імена та заголовки довідкових нотаток. Приклади з рукопису й запити векторизації не додаються. Збіги зі словником не приховують перевірені виправлення.</translation></message>
</context>
<context>
    <name>MainWindow</name>
    <message><source>Review glossary and retrieved translation context</source><translation>Перегляд словника та знайденого контексту перекладу</translation></message>
    <message><source>Set an explicit Ollama token window before using retrieved translation context.</source><translation>Перш ніж використовувати знайдений контекст перекладу, задайте явне контекстне вікно Ollama в токенах.</translation></message>
    <message><source>Set an explicit Ollama token window before using a spelling dictionary.</source><translation>Перш ніж використовувати словник правопису, задайте явне контекстне вікно Ollama в токенах.</translation></message>
</context>
<context>
    <name>SettingsDialog</name>
    <message><source>Review project dictionary for manual spellcheck</source><translation>Перегляд словника проєкту під час ручної перевірки правопису</translation></message>
    <message><source>Default off. Manual checks of project documents can review names and reference-note titles. Automatic checks and standalone files send target text only. An explicit token window is required.</source><translation>Типово вимкнено. Під час ручної перевірки документів проєкту можна переглянути імена та заголовки довідкових нотаток. Автоматичні перевірки й окремі файли надсилають лише цільовий текст. Потрібне явно задане контекстне вікно в токенах.</translation></message>
</context>
<context>
    <name>TranslationGlossaryDialog</name>
    <message><source>Review translation glossary</source><translation>Перегляд словника перекладу</translation></message>
    <message><source>Edit approved translations for names and reference-note titles. Unchanged values preserve the original spelling. Ambiguous names require your review. These decisions apply to every translated item in this run; reference examples are reviewed separately.</source><translation>Укажіть погоджені переклади імен і заголовків довідкових нотаток. Незмінені значення зберігають оригінальне написання. Неоднозначні імена потребують вашої перевірки. Ці рішення діють для кожного елемента перекладу протягом запуску; довідкові приклади переглядаються окремо.</translation></message>
    <message><source>Translation glossary</source><translation>Словник перекладу</translation></message>
    <message><source>Source term</source><translation>Вихідний термін</translation></message>
    <message><source>Approved translation</source><translation>Погоджений переклад</translation></message>
    <message><source>Review</source><translation>Перевірка</translation></message>
    <message><source>Ambiguous name</source><translation>Неоднозначне ім’я</translation></message>
</context>
<context>
    <name>BulkSceneDialog</name>
    <message><source>Apply batch</source><translation>Застосувати зміни</translation></message>
    <message><source>Assign Character to Scenes</source><translation>Призначити персонажа сценам</translation></message>
    <message><source>At end</source><translation>У кінці</translation></message>
    <message><source>Before %1</source><translation>Перед %1</translation></message>
    <message><source>Change only presence on existing associations</source><translation>Змінити лише присутність у наявних зв’язках</translation></message>
    <message><source>Character:</source><translation>Персонаж:</translation></message>
    <message><source>Destination:</source><translation>Місце призначення:</translation></message>
    <message><source>Insertion position:</source><translation>Позиція вставлення:</translation></message>
    <message><source>Mentioned, not present</source><translation>Згадано, але не присутній</translation></message>
    <message><source>Move Selected Scenes</source><translation>Перенести вибрані сцени</translation></message>
    <message><source>Not associated</source><translation>Немає зв’язку</translation></message>
    <message><source>Presence:</source><translation>Присутність:</translation></message>
    <message><source>Present</source><translation>Присутній</translation></message>
    <message><source>Purpose for new associations:</source><translation>Мета для нових зв’язків:</translation></message>
    <message><source>Scenes and current status</source><translation>Сцени та їхній поточний стан</translation></message>
    <message><source>Scenes selected: %1</source><translation>Вибрано сцен: %1</translation></message>
    <message><source>These associations are author assertions, not inferred name matches.</source><translation>Ці зв’язки задає автор, а не пошук збігів за іменем.</translation></message>
    <message><source>Ungrouped scenes</source><translation>Сцени поза розділами</translation></message>
</context>
<context>
    <name>SetupDraftReview</name>
    <message><source>Apply reviewed additions</source><translation>Застосувати переглянуті доповнення</translation></message>
    <message><source>Review Auto-pilot scene drafts</source><translation>Переглянути чернетки Auto-pilot</translation></message>
</context>
<context>
    <name>SetupProposalReview</name>
    <message><source>%1 chapters, %2 scenes, %3 notes, %4 character profiles.</source><translation>Розділів: %1, сцен: %2, нотаток: %3, профілів персонажів: %4.</translation></message>
    <message><source>Add the proposed character profiles</source><translation>Додати запропоновані профілі персонажів</translation></message>
    <message><source>Add the proposed notes</source><translation>Додати запропоновані нотатки</translation></message>
    <message><source>Approve proposal</source><translation>Схвалити пропозицію</translation></message>
    <message><source>Auto-pilot drafts only the scenes you approve.</source><translation>Auto-pilot створить чернетки лише для схвалених сцен.</translation></message>
    <message><source>Confirm structured setup</source><translation>Підтвердити налаштування проєкту</translation></message>
    <message><source>Creating a snapshot and applying the reviewed setup…</source><translation>Створюється знімок і застосовуються схвалені зміни…</translation></message>
    <message><source>Drafting the approved scenes…</source><translation>Створюються чернетки схвалених сцен…</translation></message>
    <message><source>Editable project proposal</source><translation>Пропозиція для проєкту, доступна для редагування</translation></message>
    <message><source>Retrieved passages will be reviewed before every request.</source><translation>Знайдені уривки можна буде переглянути перед кожним запитом.</translation></message>
    <message><source>Review the proposed project additions</source><translation>Переглянути запропоновані доповнення проєкту</translation></message>
    <message><source>Reviewed project additions saved.</source><translation>Переглянуті доповнення проєкту збережено.</translation></message>
    <message><source>Send the brief, outline and compact character summary to %1 using %2? Nothing is applied until you approve the additions.</source><translation>Надіслати опис, план і стислий огляд персонажів на %1 за допомогою моделі %2? Нічого не буде застосовано без вашого схвалення.</translation></message>
    <message><source>Setup additions were not applied</source><translation>Доповнення проєкту не застосовано</translation></message>
    <message><source>These are proposed additions only. Edit titles, notes, or character fields below. Remove individual entries to leave them out; keep at least one chapter and scene.</source><translation>Це лише запропоновані доповнення. Нижче можна редагувати назви, нотатки й поля персонажів. Непотрібні записи можна видалити; залиште принаймні один розділ і одну сцену.</translation></message>
</context>
<context>
    <name>SceneDraftOptions</name>
    <message><source>Choose a project scene and enable AI first.</source><translation>Виберіть сцену проєкту й увімкніть ШІ.</translation></message>
    <message><source>Generate scene</source><translation>Створити чернетку сцени</translation></message>
    <message><source>Optional instructions for this scene</source><translation>Необов’язкові вказівки для цієї сцени</translation></message>
    <message><source>Preparing the selected scene draft…</source><translation>Готується чернетка вибраної сцени…</translation></message>
    <message><source>Regenerate scene</source><translation>Перегенерувати сцену</translation></message>
    <message><source>Retrieval is off. Only bounded, explicitly captured scene context is included.</source><translation>Пошук вимкнено. Додано лише явно зібраний обмежений контекст сцени.</translation></message>
    <message><source>Review context</source><translation>Переглянути контекст</translation></message>
    <message><source>Review retrieved project passages</source><translation>Переглянути знайдені уривки проєкту</translation></message>
    <message><source>Scene draft staged. Save it explicitly when ready.</source><translation>Чернетку внесено в редактор. Збережіть її вручну, коли будете готові.</translation></message>
    <message><source>Scene draft was not applied</source><translation>Чернетку сцени не застосовано</translation></message>
    <message><source>Send the original scene as reference (unchecked: a fresh draft)</source><translation>Надіслати оригінал як довідку (без позначки: нова чернетка з нуля)</translation></message>
    <message><source>Set an explicit Ollama token window before enabling scene retrieval.</source><translation>Установіть явне токенне вікно Ollama, перш ніж увімкнути пошук контексту сцени.</translation></message>
    <message><source>The scene is open with unbound edits; no draft was inserted.</source><translation>Сцену відкрито з незбереженими змінами поза проєктом. Чернетку не вставлено.</translation></message>
    <message><source>The selected scene is no longer available.</source><translation>Вибрана сцена більше недоступна.</translation></message>
</context>
<context>
    <name>SceneDraftReview</name>
    <message><source>Generate again</source><translation>Згенерувати ще раз</translation></message>
    <message><source>Original scene</source><translation>Оригінальна сцена</translation></message>
    <message><source>Proposed scene</source><translation>Запропонована сцена</translation></message>
    <message><source>Replace in editor</source><translation>Замінити в редакторі</translation></message>
    <message><source>Review one scene draft</source><translation>Переглянути чернетку окремої сцени</translation></message>
    <message><source>The accepted draft stays unsaved until you save the scene.</source><translation>Прийнята чернетка залишиться незбереженою, доки ви не збережете сцену.</translation></message>
</context>
</TS>
