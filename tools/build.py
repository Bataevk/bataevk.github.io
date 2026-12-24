# Builds index.html (Russian) and en/index.html (English), plus sitemap.xml and robots.txt.
# Usage: python3 tools/build.py   (edit the content here, not in the html, then rebuild)
# Each language has its own address: search engines index one language per page.
import json, os, re, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://bataevk.github.io'
LANG, A = 'ru', 'assets'   # set per page in the loop at the bottom
TG = 'https://t.me/bis_job'
GH = 'https://github.com/Bataevk'
ITCH = 'https://bis21.itch.io'
FL = 'https://foolore.ai'
YT = 'https://www.youtube.com/@%D0%9B%D0%B5%D0%BD%D0%B8%D0%B2%D0%B0%D1%8F%D0%B2%D0%B0%D1%84%D0%BB%D1%8F'
DRIVE = 'https://drive.google.com/drive/folders/1vX9Awkf_83Oz_TfGdN15URZUiTn4Z7JE?usp=sharing'
# four covers shown in the YouTube block, files yt-1..4.webp
VIDEOS = [('eYb_6ZUh_RI', 'Злодей не по сценарию, главы 1–60', 'Villain off the script, chapters 1–60'),
          ('oc1y_fuOaXo', 'Неудачник ест книги, главы 1–40', 'The loser who eats books, chapters 1–40'),
          ('yQJB8ma5yyo', 'Слабак разносит всех, когда напьётся, главы 1–15', 'The weakling who wins when drunk, chapters 1–15'),
          ('ni_Khvi9aw8', 'Сын рабов мечтает стать простолюдином, главы 1–15', 'A slave’s son who dreams of being a commoner, chapters 1–15')]

def L(ru, en=None):
    return ru if en is None or LANG == 'ru' else en

MONTHS = {'ru': 'янв фев мар апр май июн июл авг сен окт ноя дек'.split(), 'en': 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()}

def when(span):
    one = lambda t: L('сейчас', 'now') if t == 'now' else f'{MONTHS[LANG][int(t[:2]) - 1]} 20{t[3:]}'
    return ' — '.join(map(one, span.split('-')))

# Title strips in em: top, bottom, then the x-shift in each of the three frames. The line box is 0.86em high.
TITLE_STRIPS = [(-.3, .20, 0, 0, 0), (.20, .31, 0, -.13, 0), (.31, .53, 0, 0, 0), (.53, .63, .17, 0, -.11), (.63, 1.16, 0, 0, 0)]

def gl(t):
    out = f'<span class="sr">{t}</span>'
    for top, bottom, a, b, c in TITLE_STRIPS:
        move = f';--a:{a}em;--b:{b}em;--c:{c}em' if a or b or c else ''
        out += f'<span class="gl{" m" if move else ""}" aria-hidden="true" data-t="{t}" style="--t:{top:g}em;--u:{.86 - bottom - .008:.3f}em{move}"></span>'
    return out

def head(ru, en):
    return f'<header class="sec-head"><h2>{gl(L(ru, en))}</h2></header>'

# The surname behind the figure: horizontal strips (top, bottom, x-shift in each of the three frames).
# The frames change twice a second together with the photo, see "glitch clock" in site.css.
STRIPS = [(0, 20, 0, 0, 12), (20, 40, -30, 0, 0), (40, 84, 0, 0, 0), (84, 100, 0, -24, 38), (100, 138, 0, 0, 0),
          (138, 150, 42, 0, 0), (150, 190, 0, 0, 0), (190, 212, 0, 28, -24), (212, 250, 0, 0, 0)]

def word(text):
    defs = ''.join(f'<clipPath id="w{i}"><rect x="-100" y="{a}" width="1200" height="{b - a + .4}"/></clipPath>' for i, (a, b, *_) in enumerate(STRIPS))
    strips = ''.join(f'<g class="strip" style="--a:{x}px;--b:{y}px;--c:{z}px"><use href="#w-name" clip-path="url(#w{i})"/></g>' for i, (_, _, x, y, z) in enumerate(STRIPS))
    return (f'<svg class="word" viewBox="0 0 1000 250" preserveAspectRatio="none"><defs>{defs}'
            f'<text id="w-name" class="glyphs" x="0" y="249" textLength="1000" lengthAdjust="spacingAndGlyphs">{text}</text></defs>{strips}</svg>')

SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M4 12h15M13 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="square"/></symbol>
  <symbol id="i-out" viewBox="0 0 24 24"><path d="M7 17 17 7M9 7h8v8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="square"/></symbol>
  <symbol id="i-github" viewBox="0 0 24 24"><path fill="currentColor" d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></symbol>
  <symbol id="i-telegram" viewBox="0 0 24 24"><path fill="currentColor" d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z"/></symbol>
  <symbol id="i-yt" viewBox="0 0 24 24"><path fill="currentColor" d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.2 3.6z"/></symbol>
</svg>'''

def body():
    return f'''
<header class="top">
  <a class="logo" href="#top" aria-label="{L('Наверх', 'Back to top')}"><img src="{A}/img/icon-192.png" alt="" width="42" height="42"></a>
  <nav class="nav" aria-label="{L('Разделы', 'Sections')}">
    <a href="#startups">{L('Стартапы', 'Startups')}</a>
    <a href="#games">{L('Игры', 'Games')}</a>
    <a href="#youtube">YouTube</a>
    <a href="#work">{L('Опыт', 'Work')}</a>
    <a href="#contact">{L('Связь', 'Contact')}</a>
  </nav>
  <div class="lang">
    <a href="{'./' if LANG == 'ru' else '../'}" lang="ru" hreflang="ru" aria-label="Русский"{' aria-current="page"' if LANG == 'ru' else ''}>RU</a>
    <a href="{'en/' if LANG == 'ru' else './'}" lang="en" hreflang="en" aria-label="English"{' aria-current="page"' if LANG == 'en' else ''}>EN</a>
  </div>
</header>

<main id="top">

<section class="hero">
  <div class="panel" aria-hidden="true">
    <img class="ink i1" src="{A}/img/ink-sky.png" alt=""><img class="ink i2" src="{A}/img/ink-stones.png" alt=""><img class="ink i3" src="{A}/img/ink-beach.png" alt="">
    <span class="sun"></span>
  </div>
  <h1><span class="first">{L('Илья', 'Ilya')}</span> <span class="sr">{L('Батаев', 'Bataev')}</span></h1>
  <div class="big" aria-hidden="true">{word(L('БАТАЕВ', 'BATAEV'))}</div>
  <div class="me" role="img" aria-label="{L('Илья Батаев', 'Ilya Bataev')}"></div>
  <div class="hero-l">
    <p class="role">AI Engineer</p>
    <p class="intro">{L('Строю стартапы и игры, проектирую AI‑системы, которые помнят и отвечают. А ещё мой AI‑пайплайн пересказывает манхву на YouTube.',
                        'I build startups and games and design AI systems that remember and answer back. My AI pipeline also retells manhwa on YouTube.')}</p>
    <div class="cta">
      <a class="btn solid" href="{TG}" target="_blank" rel="noopener">{L('Пиши в TG', 'Text me on TG')}<svg><use href="#i-arrow"/></svg></a>
      <a class="btn line" href="{GH}" target="_blank" rel="noopener"><svg><use href="#i-github"/></svg>GitHub</a>
    </div>
  </div>
  <dl class="hero-r">
    <div><dt>{L('Основатель', 'Founder')}</dt><dd>Foolore</dd></div>
    <div><dt>{L('Сооснователь', 'Co-founder')}</dt><dd>I&amp;I Technologies</dd></div>
  </dl>
</section>

<section id="startups" class="sec">
  {head('Стартапы', 'Startups')}
  <div class="body">
  <article class="foolore">
    <a class="shot" href="{FL}" target="_blank" rel="noopener" aria-label="foolore.ai">
      <img src="{A}/img/foolore.webp" alt="{L('Главная страница foolore.ai', 'foolore.ai home page')}" width="1920" height="1200" loading="lazy">
    </a>
    <div class="foolore-copy">
      <h3 class="fl-name">Foolore<span>.ai</span></h3>
      <p class="tag">{L('Истории, которые отвечают.', 'Stories that answer back.')}</p>
      <p>{L('Выбираешь книгу и входишь в неё. Пишешь своими словами, что делаешь, а мир отвечает и всё помнит: персонажи со своим характером, последствия, удача. «Дракула», «Алиса в Стране чудес» и другие миры.',
            'Pick a book and walk in. Say what you do in your own words, and the world answers and remembers: characters with character, consequences, luck. Dracula, Alice in Wonderland and more.')}</p>
      <ul class="facts">
        <li><b>{L('Доступ', 'Access')}</b><span>{L('ранний, бесплатно', 'early, free')}</span></li>
        <li><b>{L('Браузер', 'Browser')}</b><span>{L('уже работает', 'live now')}</span></li>
        <li><b>iOS &amp; Android</b><span>{L('в тестировании', 'in testing')}</span></li>
        <li><b>{L('Моя роль', 'My role')}</b><span>{L('основатель и основной разработчик', 'founder and lead developer')}</span></li>
      </ul>
      <a class="btn solid" href="{FL}" target="_blank" rel="noopener">{L('Играть на foolore.ai', 'Play on foolore.ai')}<svg><use href="#i-out"/></svg></a>
    </div>
  </article>
  <article class="company"><img class="ink" src="{A}/img/ink-beach.png" alt="" loading="lazy">
    <h3 class="co-name">I&amp;I Technologies</h3>
    <p>{L('Сооснователь. Компания основана совместно с партнёром.', 'Co-founder. Company established jointly with a partner.')}</p>
  </article>
  </div>
</section>

<section id="games" class="sec">
  {head('Игры', 'Games')}
  <div class="body">
  <div class="games">
    <article class="game">
      <span class="gnum">#1</span>
      <h3 class="gname">Crumple Crew</h3>
      <p class="gstatus">{L('Активная разработка · демо скоро', 'In active development · demo soon')}</p>
      <p class="gtxt">{L('Настольная гонка с картами бонусов на бумажном поле. Играют компанией за одним экраном.', 'A board race with bonus cards on a paper world. Played together on one screen.')}</p>
      <!-- TODO: trailer goes here on release day (YouTube/Steam embed or assets/video/*.mp4) -->
      <div class="trailer"><img src="{A}/img/crumple-crew.webp" alt="Crumple Crew" width="1120" height="642" loading="lazy"><span class="tr-label">{L('Трейлер скоро', 'Trailer soon')}</span></div>
      <p class="platforms"><span>Steam</span><span>itch.io</span></p>
    </article>
    <article class="game">
      <span class="gnum">#2</span>
      <h3 class="gname">Fogfields</h3>
      <p class="gstatus">{L('Мобильная игра · в разработке', 'Mobile game · in development')}</p>
      <p class="gtxt">{L('Уютная головоломка: собираешь цифры в тумане, открываешь под ними землю и растишь на ней поселение.', 'A cozy puzzle: line up the numbers in the fog, uncover the land beneath and grow a settlement on it.')}</p>
      <div class="phones">
        <img src="{A}/img/fogfields-day.webp" alt="{L('Fogfields: деревня днём, пряничные домики, грядки и кафе у озера', 'Fogfields: the village by day, gingerbread houses, garden beds and a cafe by the lake')}" width="560" height="1011" loading="lazy">
        <img src="{A}/img/fogfields-dusk.webp" alt="{L('Fogfields: сумерки, амбар на берегу озера', 'Fogfields: dusk, a barn on the lake shore')}" width="560" height="1011" loading="lazy">
        <img src="{A}/img/fogfields-night.webp" alt="{L('Fogfields: ночь, маяк среди тумана и цифр', 'Fogfields: night, a lighthouse among fog and numbers')}" width="560" height="1011" loading="lazy">
      </div>
    </article>
  </div>
  <a class="btn line more" href="{ITCH}" target="_blank" rel="noopener">{L('Другие игры на itch.io', 'More games on itch.io')}<svg><use href="#i-out"/></svg></a>
  </div>
</section>

<section id="youtube" class="sec band">
  {head('YouTube', 'YouTube')}
  <div class="body">
  <div class="yt">
    <div class="yt-copy">
      <div class="yt-id"><img src="{A}/img/yt-avatar.webp" alt="" width="360" height="360" loading="lazy"><h3 class="yt-name">{L('Ленивая<br>вафля', 'Lazy<br>Waffle')}</h3></div>
      <p>{L('Вам лень читать манхву. Мне лень её пересказывать. ИИ не умеет лениться — на нём всё и держится.', 'You’re too lazy to read manhwa. I’m too lazy to retell it. AI can’t be lazy, so it runs the whole thing.')}</p>
      <p>{L('Пересказы длинных тайтлов с озвучкой и кадрами из оригинала. Сделано нейросетями под присмотром одной вафли.', 'Recaps of long titles with voice-over and original panels. Made by neural networks, supervised by one waffle.')}</p>
      <a class="btn solid" href="{YT}" target="_blank" rel="noopener"><svg><use href="#i-yt"/></svg>{L('Смотреть на YouTube', 'Watch on YouTube')}</a>
    </div>
    <div class="thumbs">
      {''.join(f'<a href="https://www.youtube.com/watch?v={v}" target="_blank" rel="noopener"><img src="{A}/img/yt-{n}.webp" alt="{L(*t)}" width="800" height="450" loading="lazy"></a>' for n, (v, *t) in enumerate(VIDEOS, 1))}
    </div>
  </div>
  </div>
</section>

<section id="work" class="sec">
  {head('Опыт', 'Work')}
  <div class="body">
  <p class="total" data-time-total="work"></p>
  <ol class="jobs">
    <li class="job">
      <p class="when"><span class="now">{L('сейчас', 'now')}</span><span data-time="10.25-now">{when("10.25-now")}</span></p>
      <div class="job-body">
        <h3>{L('AI-разработчик', 'AI Developer')} <span class="co">Okkam</span></h3>
        <p class="formal">{L('Должность по договору: промпт-инженер', 'Contract title: Prompt Engineer')}</p>
        <p>{L('Разработка AI-агентов и ответственность за продукты:', 'Development of AI agents, with responsibility for the following products:')}</p>
        <ul class="duties">
          <li><b>SAMBA</b><span>{L('агентный сервис для рекламных задач: сбор брифа, анализ конкурентов и аудитории, консультации по базе знаний', 'agent service for advertising tasks: brief collection, competitor and audience analysis, knowledge base consulting')}</span></li>
          <li><b>A1</b><span>{L('агент для работы с данными: вопрос на обычном языке преобразуется в проверяемый SQL-запрос', 'data agent: a plain-language question is turned into a validated SQL query')}</span></li>
          <li><b>{L('MCP-серверы', 'MCP servers')}</b><span>{L('инструменты, через которые агенты получают доступ к базам знаний и аналитике', 'tools that give the agents access to knowledge bases and analytics')}</span></li>
          <li><b>{L('Биллинг', 'Billing')}</b><span>{L('учёт расходов на модели и инструменты, лимиты пользователей', 'tracking of model and tool costs, user limits')}</span></li>
        </ul>
        <p class="stack">LangGraph · MCP · RAG · FastAPI · PostgreSQL · RabbitMQ · Kubernetes</p>
      </div>
    </li>
    <li class="job">
      <p class="when" data-time="06.24-05.25">{when("06.24-05.25")}</p>
      <div class="job-body">
        <h3>{L('AI-разработчик', 'AI Developer')} <span class="co">Nordavind</span></h3>
        <p>{L('Ответственность за AI‑проекты в составе небольшой команды: ассистент «Ask Handy» и поиск по корпоративным документам на базе RAG.',
              'Responsible for AI projects within a small team: the «Ask Handy» assistant and RAG-based search over corporate documents.')}</p>
        <p class="stack">LangGraph · RAG · Query Chains · Neo4j · ChromaDB · FastAPI · Docker</p>
      </div>
    </li>
    <li class="job">
      <p class="when" data-time="06.19-08.21">{when("06.19-08.21")}</p>
      <div class="job-body">
        <h3>{L('Стажёр IT-отдела', 'IT Intern')} <span class="co">Golibas Telecom</span></h3>
        <p>{L('Первый опыт в IT: сетевая инфраструктура, основы администрирования и первые скрипты на Python.', 'First IT job: network infrastructure, administration basics and first Python automation scripts.')}</p>
      </div>
    </li>
  </ol>
  </div>
</section>

<section id="study" class="sec">
  {head('Учёба и преподавание', 'Study &amp; teaching')}
  <div class="body">
  <div class="cols">
    <ul class="rows">
      <li><span class="yr">2025–2026</span><h3>{L('НИУ ИТМО', 'ITMO University')}</h3><p>{L('Магистратура «Проектирование и разработка систем ИИ», обучение прекращено в апреле 2026', 'MSc in AI systems design, discontinued in April 2026')}</p></li>
      <li><span class="yr">2021–2025</span><h3>{L('Университет «Дубна»', 'Dubna State University')}</h3><p>{L('Бакалавр с отличием: информатика и ВТ', 'BSc with honors: computer science')}</p></li>
      <li><span class="yr">2024–2025</span><h3>{L('МФТИ', 'MIPT')}</h3><p>{L('Переподготовка: анализ больших данных', 'Retraining: big data analysis')}</p></li>
      <li><span class="yr">2023</span><h3>{L('Геймдизайн и разработка игр', 'Game design &amp; development')}</h3><p>{L('Повышение квалификации в университете «Дубна», 36 часов', 'Professional development course at Dubna State University, 36 hours')}</p><a class="doc" href="{A}/img/gamedev-certificate.webp" target="_blank" rel="noopener">{L('Удостоверение', 'Certificate')}<svg><use href="#i-out"/></svg></a></li>
    </ul>
    <ul class="rows">
      <li><span class="yr">{L('2024–2025', '2024–2025')}</span><h3>{L('«Алгоритмика»', 'Algorithmics')}</h3><p>{L('Преподавание Python, руководство проектами школьников по анализу данных и ML', 'Python teaching, supervision of student data and ML projects')}</p></li>
      <li><span class="yr">{L('Лето 2025', 'Summer 2025')}</span><h3>{L('Летняя школа «Дубна»', 'Dubna summer school')}</h3><p>{L('Интенсив по классическому RAG для старшеклассников', 'Classic RAG crash course for high school students')}</p></li>
    </ul>
  </div>
  </div>
</section>

<section id="awards" class="sec">
  {head('Достижения', 'Achievements')}
  <div class="body">
  <ul class="wins">
    <li><b>{L('Победитель', 'Winner')}</b><h3>{L('Хакатон DubnaTECH', 'DubnaTECH hackathon')}</h3><span>2024</span></li>
    <li><b>{L('Финалист', 'Finalist')}</b><h3>{L('«Я — профессионал»', '«I am a Professional»')}</h3><span>{L('2025, направления «ИИ» и «Программная инженерия»', '2025, AI and software engineering tracks')}</span></li>
    <li><b>{L('Финалист', 'Finalist')}</b><h3>{L('Олимпиада «Волга-IT»', 'Volga-IT olympiad')}</h3><span>{L('2023, ИИ и анализ данных', '2023, AI and data analysis')}</span></li>
    <li><b>{L('С отличием', 'With honors')}</b><h3>{L('Красный диплом', 'Bachelor’s degree')}</h3><span>{L('2025, университет «Дубна»', '2025, Dubna State University')}</span></li>
  </ul>
  <a class="doc drive" href="{DRIVE}" target="_blank" rel="noopener">{L('Дипломы и грамоты на Google Диске', 'Diplomas and certificates on Google Drive')}<svg><use href="#i-out"/></svg></a>
  </div>
</section>

<section id="skills" class="sec">
  {head('Скиллы', 'Skills')}
  <div class="body">
  <div class="skills">
    <span class="hot">Python</span><span>LangGraph</span><span class="hot">RAG</span><span>GraphRAG</span><span>LangChain</span>
    <span class="hot">Multi-agent</span><span>PyTorch</span><span>TensorFlow</span><span>Scikit-learn</span><span>LLM Fine-tuning</span>
    <span>Neo4j</span><span>ChromaDB</span><span>PostgreSQL</span><span>FastAPI</span><span>Docker</span><span>Git</span>
    <span>C++</span><span>C#</span><span>HTML / CSS / JS</span>
  </div>
  </div>
</section>

</main>

<footer id="contact" class="outro">
  <div class="outro-copy">
    <h2>{gl(L('Есть идея?', 'Got an idea?'))}</h2>
    <a class="btn solid" href="{TG}" target="_blank" rel="noopener"><svg><use href="#i-telegram"/></svg>@bis_job</a>
    <div class="links">
      <a href="{GH}" target="_blank" rel="noopener">GitHub</a>
      <a href="{YT}" target="_blank" rel="noopener">YouTube</a>
      <a href="{ITCH}" target="_blank" rel="noopener">itch.io</a>
      <a href="mailto:botai.i@yandex.ru">Email</a>
    </div>
  </div>
  <div class="outro-photo"><img src="{A}/img/sunset.webp" alt="{L('Илья Батаев на берегу моря на закате', 'Ilya Bataev by the sea at sunset')}" width="1200" height="1600" loading="lazy"></div>
  <p class="copy">© {L('Илья Батаев', 'Ilya Bataev')}, 2026. {L('Моя локация: Батуми, Грузия', 'My location: Batumi, Georgia')}</p>
</footer>
'''


def person():
    org = lambda name, url=None: {'@type': 'Organization', 'name': name, **({'url': url} if url else {})}
    return json.dumps({'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': page_url(LANG), 'inLanguage': LANG, 'mainEntity': {
        '@type': 'Person', '@id': f'{SITE}/#person', 'name': L('Илья Батаев', 'Ilya Bataev'),
        'alternateName': ['Илья Батаев', 'Батаев Илья', 'Ilya Bataev', 'Bataevk'], 'url': f'{SITE}/', 'image': f'{SITE}/assets/img/og.jpg',
        'jobTitle': L('AI-разработчик', 'AI Engineer'), 'description': DESC[LANG],
        'worksFor': org('Okkam'), 'affiliation': [org('Foolore', FL), org('I&I Technologies')],
        'alumniOf': {'@type': 'CollegeOrUniversity', 'name': L('Государственный университет «Дубна»', 'Dubna State University'), 'url': 'https://uni-dubna.ru/'},
        'hasCredential': [
            {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'degree', 'name': L('Диплом бакалавра с отличием, информатика и вычислительная техника', 'Bachelor’s degree with honors, computer science'),
             'recognizedBy': {'@type': 'CollegeOrUniversity', 'name': L('Государственный университет «Дубна»', 'Dubna State University')}},
            {'@type': 'EducationalOccupationalCredential', 'credentialCategory': 'certificate', 'name': L('Профессиональная переподготовка: анализ больших данных', 'Professional retraining: big data analysis'),
             'recognizedBy': {'@type': 'CollegeOrUniversity', 'name': L('МФТИ', 'MIPT')}}],
        'award': [L('Финалист всероссийского конкурса «Я — профессионал», 2025: искусственный интеллект и программная инженерия', 'Finalist of the all-Russian contest “I am a Professional”, 2025: AI and software engineering'),
                  L('Победитель хакатона DubnaTECH, 2024', 'Winner of the DubnaTECH hackathon, 2024'),
                  L('Финалист олимпиады «Волга-IT», 2023: ИИ и анализ данных', 'Finalist of the Volga-IT olympiad, 2023: AI and data analysis')],
        'knowsAbout': ['LangGraph', 'RAG', 'Multi-agent systems', 'LLM', 'Python', L('Разработка игр', 'Game development')],
        'sameAs': [GH, TG, YT, ITCH]}}, ensure_ascii=False).replace('<', '\\u003c')

def page_url(lang):
    return f'{SITE}/' if lang == 'ru' else f'{SITE}/en/'

TITLE = {'ru': 'Илья Батаев — AI-разработчик, основатель Foolore', 'en': 'Ilya Bataev — AI Engineer, Founder of Foolore'}
DESC = {'ru': 'Илья Батаев, AI-разработчик: мультиагентные системы и RAG. Основатель Foolore, сооснователь I&I Technologies, автор игр Crumple Crew и Fogfields.',
        'en': 'Ilya Bataev, AI engineer: multi-agent systems and RAG. Founder of Foolore, co-founder of I&I Technologies, maker of Crumple Crew and Fogfields.'}

# Picks the language before anything is painted. Order: the visitor's own RU/EN click, then the browser's languages, then English.
# Search robots are skipped: Googlebot runs scripts with an English browser and would never see the Russian page.
# Both pages compute the same answer, so they cannot bounce a visitor back and forth.
# Back, forward and reload are left alone: Back must open the page the visitor really came from.
# A same-site referrer means a click on RU/EN, so the switch works even with storage blocked.
LANG_JS = """(() => {
    document.addEventListener('click', (e) => {
      const a = e.target.closest('.lang a');
      try { if (a) localStorage.setItem('lang', a.lang); } catch {}
    });
    if (/bot|crawl|spider|slurp|google-inspectiontool|googleother|lighthouse|facebookexternalhit/i.test(navigator.userAgent)) return;
    if (document.referrer.startsWith(location.origin + '/')) return;
    const nav = performance.getEntriesByType('navigation')[0];
    if (nav && nav.type !== 'navigate') return;
    const root = document.documentElement;
    let want;
    try { want = localStorage.getItem('lang'); } catch {}
    if (want !== 'ru' && want !== 'en') want = (navigator.languages || [navigator.language || '']).map((l) => l.slice(0, 2).toLowerCase()).find((l) => l === 'ru' || l === 'en') || 'en';
    if (want === root.lang) return;
    root.style.visibility = 'hidden';
    setTimeout(() => { root.style.visibility = ''; }, 3000);
    location.replace((want === 'en' ? 'en/' : '../') + location.search + location.hash);
  })();"""


def page():
    esc = lambda t: t.replace('&', '&amp;').replace('"', '&quot;')
    title, desc, font = esc(TITLE[LANG]), esc(DESC[LANG]), L('cyrillic', 'latin')
    og = f'{SITE}/assets/img/{L("og.jpg", "og-en.jpg")}'
    return f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
  <meta charset="UTF-8">
  <script>{LANG_JS}</script>
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="google-site-verification" content="5FmSj3t4otWxib8zz_itQSgs6f2B27klmRjczwmj70Q">
  <meta name="yandex-verification" content="e1a1df1f8a701386">
  <link rel="canonical" href="{page_url(LANG)}">
  <link rel="alternate" hreflang="ru" href="{page_url('ru')}">
  <link rel="alternate" hreflang="en" href="{page_url('en')}">
  <link rel="alternate" hreflang="x-default" href="{page_url('en')}">
  <meta property="og:type" content="profile">
  <meta property="og:url" content="{page_url(LANG)}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{og}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:locale" content="{L('ru_RU', 'en_US')}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.ico?v=2" sizes="48x48">
  <link rel="icon" href="{A}/img/icon-32.png?v=2" type="image/png" sizes="32x32">
  <link rel="icon" href="{A}/img/icon-192.png?v=2" type="image/png" sizes="192x192">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <meta name="theme-color" content="#0d0c0b">
  <link rel="preload" href="{A}/fonts/fira-sans-extra-condensed-{font}-900-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{A}/img/me-glitch.webp" as="image">
  <link rel="stylesheet" href="{A}/fonts.css">
  <link rel="stylesheet" href="{A}/base.css">
  <link rel="stylesheet" href="{A}/site.css">
  <script src="{A}/site.js" defer></script>
  <script type="application/ld+json">{person()}</script>
</head>
<body>
{SPRITE}
{body()}
</body>
</html>
'''

def put(path, text):
    os.makedirs(os.path.dirname(f'{R}/{path}'), exist_ok=True)
    open(f'{R}/{path}', 'w', encoding='utf-8').write(text)

for LANG, A, path in (('ru', 'assets', 'index.html'), ('en', '../assets', 'en/index.html')):
    put(path, re.sub(r'\n *<!--.*?-->', '', page(), flags=re.S))   # comments stay in this file

alts = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{h}" href="{page_url(l)}"/>' for h, l in (('ru', 'ru'), ('en', 'en'), ('x-default', 'en')))
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()   # UTC, so the date is never in the future
put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
    + ''.join(f'\n  <url>\n    <loc>{page_url(l)}</loc>\n    <lastmod>{today}</lastmod>{alts}\n  </url>' for l in ('ru', 'en')) + '\n</urlset>\n')
put('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: {SITE}/sitemap.xml\n')
print('built')
