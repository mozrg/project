(() => {
  const STORAGE_KEY = 'gamedoc_v2';
  const THEME_KEY = 'gamedoc_theme_v2';
  let canEdit = true; // false — режим просмотра

  const ICONS = {
    page: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>`,
    plus: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>`,
    up: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="18 15 12 9 6 15"/></svg>`,
    down: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>`,
    x: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
    check: `<svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`,
    arrowRight: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>`,
    sun: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>`,
    moon: `<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>`,
    text: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M17 6.1H3M21 12.1H3M15.1 18H3"/></svg>`,
    checklist: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="6" height="6" rx="1"/><path d="m3 17 2 2 4-4M13 6h8M13 12h8M13 18h8"/></svg>`,
    logic: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="M9 6h5a4 4 0 0 1 4 4v5"/><path d="m15 12 3 3 3-3"/></svg>`,
    table: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/></svg>`,
    code: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>`,
    callout: `<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>`,
    maximize: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>`,
    minimize: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 14 10 14 10 20"/><polyline points="20 10 14 10 14 4"/><line x1="14" y1="10" x2="21" y2="3"/><line x1="3" y1="21" x2="10" y2="14"/></svg>`,
    center: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>`,
    minus: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="5" y1="12" x2="19" y2="12"/></svg>`,
    trash: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>`
  };

  const SECTIONS = [
    { id: 'stages', name: 'Этапы разработки' },
    { id: 'ideas', name: 'Идеи и механики' },
    { id: 'logic', name: 'Логика и системы' }
  ];

  const KANBAN_COLS = [
    { id: 'todo', title: 'В планах', dot: 'dot-idea' },
    { id: 'progress', title: 'В работе', dot: 'dot-progress' },
    { id: 'done', title: 'Готово', dot: 'dot-done' }
  ];

  function uid(prefix = 'id') {
    return `${prefix}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
  }

  function createElectronicsPage() {
    return {
      id: 'page_electronics_catalog',
      sectionId: 'ideas',
      title: 'Электроника',
      summary: 'Полный каталог реалистичной электроники по категориям — без искусственных уровней, с опорой на реальные параметры (Вт, °C, дБ, нм, мАч) и оборудование.',
      status: 'progress',
      tags: ['Реализм', 'Каталог', 'Инженерия'],
      blocks: [
        {
          id: uid('b'),
          type: 'callout',
          title: 'Главный принцип: реализм вместо уровней',
          content: 'В игре нет искусственных «Уровень 1 / 2 / 3». Прогресс строится через реальные инженерные ограничения: нужное оборудование (паяльник → паяльный фен → SMD-установщик → литограф), физическую совместимость деталей и лимиты по питанию, температуре и размерам.'
        },
        {
          id: uid('b'),
          type: 'table',
          title: '1. Элементная база (Компоненты)',
          headers: ['Подкатегория', 'Компоненты', 'Реальные параметры', 'Оборудование'],
          rows: [
            ['Пассивные элементы', 'Резисторы, конденсаторы (керамика / электролит), дроссели, предохранители', 'Номинал, макс. ток и напряжение, ресурс', 'Паяльник / SMD-станок'],
            ['Полупроводники', 'Диоды, MOSFET, контроллеры VRM, микроконтроллеры (MCU), чипы DRAM / NAND, кристаллы CPU / GPU', 'Техпроцесс (нм), частота, TDP (Вт)', 'Фен / SMD-станок / Литограф'],
            ['Платы и коммутация', 'Текстолит (1–12 слоёв PCB), разъёмы (USB-C, PCIe, HDMI, SATA), шлейфы, термопаста, термопрокладки', 'Число слоёв, пропускная способность', 'Фрезер / Травление / Печь оплавления']
          ]
        },
        {
          id: uid('b'),
          type: 'table',
          title: '2. Электропитание и охлаждение',
          headers: ['Подкатегория', 'Устройства', 'Реальные параметры', 'Роль в игре'],
          rows: [
            ['Блоки питания', 'БП ATX / SFX, внешние адаптеры, ИБП (UPS)', 'Мощность (Вт), КПД (80+ Bronze–Titanium)', 'Питают ПК и станки в цеху'],
            ['Аккумуляторы', 'Li-Ion 18650, плоские Li-Po, платы защиты BMS, повербанки', 'Ёмкость (мАч), ток отдачи (А), циклы', 'Ноутбуки, смартфоны, дроны'],
            ['Воздушное охлаждение', 'Алюминиевые и медные радиаторы, теплотрубки, вентиляторы 80–140 мм', 'Отвод тепла (Вт TDP), поток (CFM), шум (дБ)', 'Базовое охлаждение плат и ПК'],
            ['Жидкостное (СЖО)', 'Водоблок, помпа, радиатор 240 / 360 мм, трубки и фитинги', 'Максимальный отвод тепла, низкий шум', 'Горячие CPU/GPU и стенды разгона']
          ]
        },
        {
          id: uid('b'),
          type: 'table',
          title: '3. Комплектующие ПК (PC Hardware)',
          headers: ['Деталь', 'Состав', 'Ключевые параметры', 'Инженерные ограничения'],
          rows: [
            ['Материнская плата', 'Многослойная PCB + чипсет + сокет + VRM + разъёмы', 'Форм-фактор (ITX / mATX / ATX), сокет, фазы VRM', 'Должна совпадать по сокету с CPU и по размеру с корпусом'],
            ['Процессор (CPU)', 'Кремниевый кристалл + подложка + крышка IHS', 'Ядра, частота (ГГц), техпроцесс (нм), TDP (Вт)', 'Требует совместимый сокет и достаточное охлаждение'],
            ['Видеокарта (GPU)', 'PCB + GPU-кристалл + чипы VRAM + зона VRM + охлаждение', 'Мощность, VRAM (ГБ), TDP (Вт), длина (мм)', 'Слабый VRM выгорает под нагрузкой; длина ограничена корпусом'],
            ['ОЗУ и накопители', 'PCB + чипы DRAM (DDR4 / DDR5) или NAND + контроллер', 'Объём (ГБ), частота / скорость чтения (МБ/с)', 'Быстрые NVMe греются без радиатора и троттлят'],
            ['Корпус', 'Шасси + передняя панель + посадочные места под кулеры', 'Форм-фактор, продуваемость, макс. длина GPU', 'Напрямую влияет на температуру внутри сборки']
          ]
        },
        {
          id: uid('b'),
          type: 'table',
          title: '4. Дисплеи, датчики, периферия и аудио',
          headers: ['Направление', 'Устройства', 'Ключевые параметры', 'Применение'],
          rows: [
            ['Дисплеи и оптика', 'Матрицы TN / IPS / VA / OLED, тачскрины, модули камер', 'Разрешение, Гц, яркость (нит), оптика', 'Мониторы, ноутбуки, смартфоны, консоли'],
            ['Датчики и связь', 'Гироскоп, термодатчик, Wi-Fi / BT модуль, радиоприёмник, микрофон', 'Точность, дальность, потребление (Вт)', 'Дроны, смартфоны, умная техника'],
            ['Периферия', 'Клавиатуры (мембрана / механика), мыши, мониторы', 'Тип свитчей, DPI сенсора, отклик (мс)', 'Хороший старт для ручной сборки и магазина'],
            ['Аудиотехника', 'Наушники, колонки, ЦАП / усилители, микрофоны', 'Импеданс (Ом), чистота звука, шум', 'Стабильный спрос и высокая маржа']
          ]
        },
        {
          id: uid('b'),
          type: 'table',
          title: '5. Готовые устройства и промышленная электроника',
          headers: ['Устройство', 'Из чего собирается', 'Главная сложность', 'Применение в игре'],
          rows: [
            ['ПК в сборе', 'Материнка + CPU + GPU + RAM + SSD + БП + Охлаждение + Корпус', 'Совместимость, баланс БП и охлаждения', 'Заказы, продажа, тесты в бенчмарке'],
            ['Ноутбук', 'Компактная плата + CPU + матрица + Li-Po + тонкие трубки', 'Жёсткий лимит по толщине и отводу тепла', 'Дорогой потребительский сегмент'],
            ['Смартфон / Планшет', 'Сверхплотная PCB + SoC + OLED + камера + Li-Po + модем', 'Нужен точный SMD-монтаж и чистая сборка', 'Массовые серии под своим брендом'],
            ['Игровая консоль', 'Кастомный APU + охлаждение + корпус + геймпад', 'Баланс цена / мощность / тишина', 'Крупные контракты и предзаказы'],
            ['Дрон (БПЛА)', 'Полётный контроллер + ESC + 4 мотора + Li-Po + камера + радио', 'Баланс тяги, веса и ёмкости батареи', 'Можно реально запускать и тестировать в полёте'],
            ['Серверная стойка', 'Серверные платы + мощные БП + ускорители + шасси 1U–4U', 'Высокое тепловыделение и питание', 'Корпоративные тендеры и свой дата-центр'],
            ['Промышленный ПЛК', 'Микроконтроллер + силовые реле + датчики + корпус', 'Надёжность 24/7 без перегрева', 'Ставится на собственные станки для автоматизации цеха']
          ]
        },
        {
          id: uid('b'),
          type: 'logic',
          title: 'Схема инженерной логики (тест платы)',
          view: { x: 24, y: 20, scale: 0.95 },
          nextNum: 7,
          nodes: [
            { id: 'en1', num: 1, x: 40, y: 20, kind: 'event', text: 'Собранная плата или ПК ставится на стресс-тест' },
            { id: 'en2', num: 2, x: 40, y: 145, kind: 'condition', text: 'Блок питания тянет пиковую мощность (Вт)?' },
            { id: 'en3', num: 3, x: 350, y: 145, kind: 'note', text: 'Защита БП срабатывает, система вырубается' },
            { id: 'en4', num: 4, x: 40, y: 275, kind: 'condition', text: 'Охлаждение справляется с TDP и фазами VRM?' },
            { id: 'en5', num: 5, x: 350, y: 245, kind: 'action', text: 'Тест пройден: рейтинг FPS / °C / дБ, чертёж готов' },
            { id: 'en6', num: 6, x: 350, y: 345, kind: 'note', text: 'Троттлинг или выгорание MOSFET / кристалла' }
          ],
          edges: [
            { id: 'ee1', from: 'en1', to: 'en2', label: 'запуск' },
            { id: 'ee2', from: 'en2', to: 'en3', label: 'не хватает Вт' },
            { id: 'ee3', from: 'en2', to: 'en4', label: 'хватает' },
            { id: 'ee4', from: 'en4', to: 'en5', label: 'в норме' },
            { id: 'ee5', from: 'en4', to: 'en6', label: 'перегрев' }
          ]
        }
      ]
    };
  }

  function createProgressionMarketsPage() {
    return {
      id: 'page_progression_markets',
      sectionId: 'ideas',
      title: 'Прогрессия, конкуренция и мировые рынки',
      summary: 'Бесконечная органическая прогрессия без искусственных этапов и финала: специализации, R&D, честные доли рынка, 5 мировых регионов и внутренние рынки внутри них.',
      status: 'progress',
      tags: ['Прогрессия', 'Конкуренция', 'Регионы', 'Экономика'],
      blocks: [
        {
          id: 'b_prog_callout_1',
          type: 'callout',
          title: 'Главный принцип: бесконечная прогрессия вместо этапов',
          content: 'В игре нет искусственных «Этапов 1 / 2 / 3» и финального экрана. Развитие идёт органически: от гаражного мастера к собственному бренду, сети цехов и глобальному игроку. Всегда есть куда расширяться, какие технологии обгонять и с кем соревноваться — как с NPC-корпорациями, так и с другими игроками.'
        },
        {
          id: 'b_prog_vectors_tbl',
          type: 'table',
          title: '1. Пять векторов бесконечного роста',
          headers: ['Вектор', 'Как развивается игрок', 'Почему игра не заканчивается'],
          rows: [
            ['Свободная специализация', 'Можно стать бутик-инженером (штучные топовые ПК), брендом гаджетов (смартфоны, GPU, консоли), B2B-поставщиком комплектующих или холдингом полного цикла', 'Всегда можно открыть новое направление или перестроить бизнес под свежий тренд'],
            ['Вертикальная интеграция', 'Закупка деталей → собственные PCB и SMD-линии → наём инженеров и складов → собственное производство чипов, памяти, батарей или экранов', 'Контроль цепочки снижает себестоимость и позволяет самому зарабатывать на дефиците'],
            ['Гонка технологий (R&D)', 'Эволюция техпроцесса (14 нм → 7 нм → 3 нм → 1.4 нм…), рост FPS/Вт, снижение шума (дБ) и температур (°C), выпуск новых поколений (Gen 1 → Gen 2 → Pro)', 'Старые модели морально устаревают — чтобы держать лидерство, нужно постоянно вкладываться в R&D'],
            ['Экспансия по миру', 'Старт в своём городе → выход на внутренние рынки регионов (логистика, пошлины, сертификация) → аренда местных складов и сборочных цехов в других частях света', 'Десятки субрегионов с разными вкусами, климатом, законами и ценами'],
            ['Риски масштаба', 'Зарплаты, кВт-нагрузка цехов, сбои поставок, отзыв бракованной партии (Recall), региональные кризисы и смена спроса', 'Даже у крупной компании есть реальные вызовы и риск проиграть гонку конкурентам']
          ]
        },
        {
          id: 'b_prog_competition_txt',
          type: 'text',
          title: '2. Честная доля рынка и формы конкуренции',
          content: 'Как работает доля рынка:\nЛюбой конкретный рынок (например, «Видеокарты в Западной Европе» или «Повербанки в Западной Африке») — это 100% текущего спроса, который распределяется между всеми представленными на нём брендами (игроками и NPC).\n• Если конкурент выпустил более выгодный, мощный или тихий продукт — спрос перетекает к нему, его доля на этом рынке растёт, а доли остальных из-за этого пропорционально снижаются.\n• Если сам рынок растёт (например, бум ИИ дата-центров в США), твоя доля в % может слегка просесть, но фактические продажи в штуках и прибыль при этом вырастут.\n\nС чем и кем игрок бодается:\n• Тендеры на перебивание (Аукцион контрактов): корпорации и сети выкладывают крупный заказ с жёсткими требованиями (объём, TDP, шум, сроки, бюджет). Несколько игроков и NPC подают заявки со своими прототипами и ценой — побеждает лучшее соотношение цены, характеристик и репутации.\n• Живые рейтинги бенчмарков (TechBench): рекорды по мощности GPU, тишине ПК, автономности смартфона, соотношению цена/производительность. При побитии рекорда приходит уведомление.\n• Ценовые войны и перехват поставок: при дефиците компонентов сильные игроки могут выкупать остатки у поставщиков или сбивать цены за счёт собственной компонентной базы.'
        },
        {
          id: 'b_prog_start_tbl',
          type: 'table',
          title: '3. Домашний рынок (Старт)',
          headers: ['Рынок', 'Спрос и потребности', 'Логистика и требования', 'Конкуренция'],
          rows: [
            ['Локальный город', 'Ремонт, повербанки, периферия, бюджетные и средние ПК, мелкие партии для офисов и комп. клубов', 'Нет пошлин и международной доставки; стартовые заказы через ПК и местных клиентов', 'Низкая (мелкие частные мастера), но ограниченный потолок объёма']
          ]
        },
        {
          id: 'b_prog_asia_tbl',
          type: 'table',
          title: '4. Азия (внутренние рынки)',
          headers: ['Рынок внутри региона', 'Главные потребности', 'Особенности, климат и пошлины', 'Конкуренция'],
          rows: [
            ['Восточная Азия (Китай, Япония, Южная Корея, Тайвань)', 'Смартфоны, компактные сборки, топовые экраны, комплектующие и чипы', 'Самые дешёвые поставщики деталей и комплектующих рядом; гигантские объёмы продаж', 'Максимальная ценовая и технологическая конкуренция, низкая маржа на 1 шт.'],
            ['Юго-Восточная Азия (Вьетнам, Таиланд, Индонезия, Малайзия)', 'Мобильный гейминг, доступные смартфоны, массовые сборки для киберкафе, бюджетные GPU и БП', 'Быстрорастущий спрос, чувствительность к цене, умеренная логистика', 'Высокая в бюджетном сегменте, сильный акцент на цену'],
            ['Южная Азия (Индия и соседи)', 'Массовые бюджетные смартфоны, надёжные повербанки, ИБП (UPS), недорогие ноутбуки для учёбы и работы', 'Нестабильные электросети — высокий спрос на защиту питания; колоссальный объём рынка', 'Высокая среди массовых брендов, но много свободных ниш в надёжности'],
            ['Ближний Восток', 'Премиальные игровые ПК, флагманские смартфоны, серверы и мощные системы охлаждения (СЖО)', 'Жаркий климат (строгие требования к температурам °C), высокий средний чек', 'Средняя; клиенты готовы переплачивать за статус, дизайн и холодные сборки']
          ]
        },
        {
          id: 'b_prog_europe_tbl',
          type: 'table',
          title: '5. Европа (внутренние рынки)',
          headers: ['Рынок внутри региона', 'Главные потребности', 'Особенности, стандарты и пошлины', 'Конкуренция'],
          rows: [
            ['Западная и Северная Европа (Германия, Франция, Британия, Скандинавия)', 'Тихие и энергоэффективные ПК (FPS/Вт), БП 80+ Gold/Platinum, премиальная периферия и аудио', 'Жёсткая сертификация по КПД, шуму (дБ), нагреву и ремонтопригодности — «печки» не пройдут контроль', 'Высокая в премиуме, зато отличная маржа за качественную инженерию'],
            ['Центральная и Восточная Европа', 'ПК-гейминг, среднесегментные видеокарты, материнки, ОЗУ, механические клавиатуры', 'Главный критерий — «лучшее соотношение цена / производительность», умеренные пошлины', 'Средняя / высокая; выигрывают сбалансированные сборки без лишней переплаты'],
            ['Южная Европа (Италия, Испания, Греция и др.)', 'Смартфоны, ноутбуки, домашние консоли, мониторы и тихое охлаждение под тёплый климат', 'Стандартные евро-требования к гарантии и энергоэффективности', 'Средняя, хороший баланс цены и качества']
          ]
        },
        {
          id: 'b_prog_namerica_tbl',
          type: 'table',
          title: '6. Северная Америка (внутренние рынки)',
          headers: ['Рынок внутри региона', 'Главные потребности', 'Особенности, гарантии и пошлины', 'Конкуренция'],
          rows: [
            ['США — Техно-хабы (Западное и Восточное побережья)', 'Серверные стойки, ИИ-ускорители, DDR5/HBM память, топовые рабочие станции', 'Крупнейшие тендеры и бюджеты, но суровые штрафы и массовые возвраты при браке', 'Очень высокая со стороны крупных корпораций; решают репутация и техпроцесс'],
            ['США (массовый рынок) и Канада', 'Флагманские игровые GPU, мощные ПК, игровые консоли, OLED-мониторы, кастомная периферия', 'Высокий средний чек, требовательность к сервису и быстрой доставке', 'Высокая; сильные бренды и активные ценовые войны'],
            ['Мексика и Центральная Америка', 'Доступные смартфоны, игровые ПК начального и среднего уровня, периферия, роутеры', 'Удобная логистика рядом с США, выгодное место для сборочного цеха', 'Средняя; отличный плацдарм перед штурмом США']
          ]
        },
        {
          id: 'b_prog_samerica_tbl',
          type: 'table',
          title: '7. Южная Америка (внутренние рынки)',
          headers: ['Рынок внутри региона', 'Главные потребности', 'Особенности, пошлины и локализация', 'Конкуренция'],
          rows: [
            ['Бразилия', 'Огромный игровой рынок: видеокарты, ПК, консоли, периферия и смартфоны', 'Очень высокие ввозные пошлины — выгодно открыть местный сборочный цех, чтобы снизить налоги и цену', 'Средняя; локальные производители имеют сильное преимущество перед импортом'],
            ['Южный конус (Аргентина, Чили, Уругвай)', 'Долговечные и ремонтопригодные комплектующие, апгрейд старых ПК, ОЗУ, SSD, БП', 'Покупатели ценят ресурс, гарантию и адекватную цену', 'Умеренная; гиганты часто держат завышенные цены'],
            ['Андский регион (Колумбия, Перу, Эквадор)', 'Бюджетные и средние смартфоны, ноутбуки, повербанки, сетевое оборудование', 'Сложная логистика в горные районы, чувствительность к конечной цене', 'Низкая / средняя — удобно заходить с надёжным средним сегментом']
          ]
        },
        {
          id: 'b_prog_africa_tbl',
          type: 'table',
          title: '8. Африка (внутренние рынки)',
          headers: ['Рынок внутри региона', 'Главные потребности', 'Особенности, сети и климат', 'Конкуренция'],
          rows: [
            ['Северная Африка (Египет, Марокко, Тунис)', 'Бюджетные ПК, игровые клубы, смартфоны, Wi-Fi роутеры, периферия', 'Удобная и недорогая логистика из Европы, стабильный рост спроса', 'Низкая / средняя — хороший первый внешний рынок'],
            ['Западная и Восточная Африка (Нигерия, Кения, Гана и др.)', 'Автономность: мощные повербанки, ИБП (UPS), литиевые батареи, солнечные контроллеры, доступные смартфоны', 'Жаркий климат и перебои электросетей — критична надёжная защита питания (BMS / БП) и пылезащита', 'Низкая со стороны мировых гигантов — огромный потенциал быстрого роста доли'],
            ['Южная Африка (ЮАР и соседи)', 'Игровые ПК, офисные серверы, мощные ИБП, блоки питания с защитой от скачков сети', 'Наиболее платёжеспособный корпоративный и игровой сегмент на континенте', 'Средняя; ценят качество защиты питания и стабильность под нагрузкой']
          ]
        },
        {
          id: 'b_prog_market_graph',
          type: 'logic',
          title: 'Схема выхода на новый региональный рынок и борьбы за долю',
          view: { x: 36, y: 16, scale: 0.85 },
          nextNum: 9,
          nodes: [
            { id: 'pm_n1', num: 1, x: 20, y: 20, kind: 'event', text: 'Выбор региона и внутреннего рынка\n(например, Западная Европа или Бразилия)' },
            { id: 'pm_n2', num: 2, x: 20, y: 150, kind: 'condition', text: 'Устройство проходит требования рынка?\n(°C, шум дБ, КПД, защита питания)' },
            { id: 'pm_n3', num: 3, x: 330, y: 150, kind: 'note', text: 'Отказ сертификации или штрафы — нужна доработка в R&D' },
            { id: 'pm_n4', num: 4, x: 20, y: 295, kind: 'action', text: 'Выбор логистики:\nпрямой экспорт (пошлины) или местный склад / цех' },
            { id: 'pm_n5', num: 5, x: 20, y: 435, kind: 'event', text: 'Выход на рынок (100% спроса делится между брендами)' },
            { id: 'pm_n6', num: 6, x: 330, y: 330, kind: 'action', text: 'Продукт сильнее конкурентов → твоя доля растёт, приходят крупные тендеры' },
            { id: 'pm_n7', num: 7, x: 330, y: 455, kind: 'condition', text: 'У конкурентов выросла доля → твоя просела: ответ через R&D, цену или другой подрынок' },
            { id: 'pm_n8', num: 8, x: 330, y: 590, kind: 'note', text: 'Массовый брак партии → Recall (отзыв), возвраты и удар по бренду в регионе' }
          ],
          edges: [
            { id: 'pm_e1', from: 'pm_n1', to: 'pm_n2', label: 'анализ' },
            { id: 'pm_e2', from: 'pm_n2', to: 'pm_n3', label: 'не проходит' },
            { id: 'pm_e3', from: 'pm_n2', to: 'pm_n4', label: 'проходит' },
            { id: 'pm_e4', from: 'pm_n4', to: 'pm_n5', label: 'запуск' },
            { id: 'pm_e5', from: 'pm_n5', to: 'pm_n6', label: 'высокий спрос' },
            { id: 'pm_e6', from: 'pm_n5', to: 'pm_n7', label: 'устарел / дорого' },
            { id: 'pm_e7', from: 'pm_n5', to: 'pm_n8', label: 'брак в серии' }
          ]
        }
      ]
    };
  }

  function applyProgressionMigration(s) {
    if (!s || !Array.isArray(s.pages)) return false;
    if (s.migrations && s.migrations.progression_markets_v1) return false;
    if (!s.pages.some(p => p.id === 'page_progression_markets')) {
      s.pages.push(createProgressionMarketsPage());
    }
    s.migrations = { ...(s.migrations || {}), progression_markets_v1: true };
    return true;
  }

  function createStarterData() {
    const stage1Id = 'page_stage_1';
    return {
      projectTitle: 'Tech Foundry',
      activeView: 'page',
      activePageId: stage1Id,
      migrations: { electronics_catalog_v1: true, progression_markets_v1: true },
      pages: [
        {
          id: stage1Id,
          sectionId: 'stages',
          title: 'Этап 1: Гараж',
          summary: 'Первые 15–20 минут игры: ручная сборка базовых деталей, первые заказы и покупка первого станка.',
          status: 'progress',
          tags: ['Этап 1', 'MVP'],
          blocks: [
            {
              id: uid('b'),
              type: 'text',
              title: 'Описание этапа',
              content: 'Игрок начинает в небольшом гараже с верстаком, полкой базового сырья и компьютером для приёма заказов. Главная задача этапа — познакомить с крафтом электроники руками и довести до покупки первого автоматического станка.'
            },
            {
              id: uid('b'),
              type: 'checklist',
              title: 'Шаги реализации',
              items: [
                { id: uid('c'), text: 'Собрать карту гаража: верстак, склад сырья, зона отгрузки, терминал', done: false },
                { id: uid('c'), text: 'Сделать покупку базового сырья (кремний, медь, текстолит)', done: false },
                { id: uid('c'), text: 'Добавить мини-игру пайки прототипа на верстаке', done: false },
                { id: uid('c'), text: 'Добавить стартовые детали: плата, чип, ОЗУ, бюджетная видеокарта', done: false },
                { id: uid('c'), text: 'Добавить покупку первого авто-станка для перехода ко 2-му этапу', done: false }
              ]
            },
            {
              id: uid('b'),
              type: 'logic',
              title: 'Игровая логика (Если → То)',
              rows: [
                {
                  id: uid('l'),
                  condition: 'Игрок кладёт сырьё на верстак и проходит пайку',
                  result: 'Создаётся прототип детали со случайным качеством и чертежом'
                },
                {
                  id: uid('l'),
                  condition: 'Деталь собрана без охлаждения или с ошибкой',
                  result: 'На тестовом стенде она перегревается, заказ не засчитывается'
                },
                {
                  id: uid('l'),
                  condition: 'Накоплено 500$ с первых заказов',
                  result: 'Открывается покупка первого автоматического станка'
                }
              ]
            },
            {
              id: uid('b'),
              type: 'table',
              title: 'Стартовая электроника',
              headers: ['Деталь', 'Крафт', 'Цена', 'Заметка'],
              rows: [
                ['Печатная плата', 'Текстолит + Медь', '25$', 'База для большинства схем'],
                ['Простой чип', 'Кремний + Плата', '60$', 'Основа для ОЗУ и GPU'],
                ['ОЗУ 4 GB', 'Плата + 2 Чипа', '140$', 'Первый крупный заказ'],
                ['Бюджетная GPU', 'Плата + Чип + Кулер', '320$', 'Финал первого этапа']
              ]
            }
          ]
        },
        {
          id: 'page_stage_2',
          sectionId: 'stages',
          title: 'Этап 2: Мастерская и станки',
          summary: 'Автоматизация базовых деталей, электросеть базы и ручная сборка смартфонов, ПК и консолей.',
          status: 'draft',
          tags: ['Этап 2'],
          blocks: [
            {
              id: uid('b'),
              type: 'callout',
              title: 'Ключевое правило',
              content: 'Прототип нового устройства собирается руками один раз, после чего его чертёж загружается в станок для серийного выпуска.'
            }
          ]
        },
        {
          id: 'page_stage_3',
          sectionId: 'stages',
          title: 'Этап 3: Корпорация',
          summary: 'Роботы-помощники, серверные стойки, VR, дроны и квантовые компьютеры.',
          status: 'idea',
          tags: ['Этап 3'],
          blocks: [
            {
              id: uid('b'),
              type: 'text',
              title: 'Наброски лейтгейма',
              content: 'Серверные стойки приносят очки исследований, дроны и роботы ускоряют логистику на заводе, а лучшие сборки попадают в рейтинг сервера.'
            }
          ]
        },
        createElectronicsPage(),
        createProgressionMarketsPage(),
        {
          id: 'page_luau',
          sectionId: 'logic',
          title: 'Архитектура Luau',
          summary: 'Хранение рецептов, инвентаря и DataStore в Roblox Studio.',
          status: 'idea',
          tags: ['Luau'],
          blocks: [
            {
              id: uid('b'),
              type: 'code',
              title: 'ItemsConfig.lua',
              content: `local Items = {\n  BasicPCB = {\n    Name = "Печатная плата",\n    Tier = 1,\n    Price = 25,\n    Recipe = { Copper = 1, Fiberglass = 1 }\n  },\n  StarterGPU = {\n    Name = "Бюджетная GPU",\n    Tier = 2,\n    Price = 320,\n    Recipe = { BasicPCB = 1, SimpleChip = 1, Fan = 1 }\n  }\n}\n\nreturn Items`
            }
          ]
        }
      ],
      kanban: [
        {
          id: uid('t'),
          column: 'todo',
          title: 'Расписать пошагово Этап 1',
          note: 'Сырьё, верстак, первые 4 детали и цены'
        },
        {
          id: uid('t'),
          column: 'todo',
          title: 'Продумать мини-игру пайки',
          note: 'Короткая механика на точность или тайминг'
        },
        {
          id: uid('t'),
          column: 'progress',
          title: 'Составить дерево электроники',
          note: 'От базовых плат до смартфонов, дронов и роботов'
        },
        {
          id: uid('t'),
          column: 'done',
          title: 'Определить формат игры',
          note: 'Гибрид: прототип руками → серийный выпуск на станках'
        }
      ]
    };
  }

  let state = loadState();
  let searchQuery = '';
  let saveTimer = null;

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.pages)) {
          if (!parsed.migrations || !parsed.migrations.electronics_catalog_v1) {
            const template = createElectronicsPage();
            const existing = parsed.pages.find(
              p => (p.title || '').trim().toLowerCase() === 'электроника'
            );

            if (existing) {
              const hasUserContent = (existing.blocks || []).some(b => {
                if (b.type === 'text' || b.type === 'callout' || b.type === 'code') {
                  return Boolean((b.content || '').trim());
                }
                if (b.type === 'checklist') return (b.items || []).some(i => (i.text || '').trim());
                if (b.type === 'logic') return (b.rows || []).some(r => (r.condition || '').trim() || (r.result || '').trim());
                if (b.type === 'table') return (b.rows || []).some(r => r.some(c => (c || '').trim()));
                return false;
              });

              if (!existing.summary) existing.summary = template.summary;
              if (!existing.tags || !existing.tags.length) existing.tags = template.tags;
              existing.status = existing.status === 'draft' ? template.status : existing.status;

              if (hasUserContent) {
                existing.blocks = [...(existing.blocks || []), ...template.blocks];
              } else {
                existing.blocks = template.blocks;
              }
            } else {
              parsed.pages.push(template);
            }

            parsed.migrations = { ...(parsed.migrations || {}), electronics_catalog_v1: true };
            try {
              localStorage.setItem(STORAGE_KEY, JSON.stringify(parsed));
            } catch (_) {}
          }
          if (applyProgressionMigration(parsed)) {
            try {
              localStorage.setItem(STORAGE_KEY, JSON.stringify(parsed));
            } catch (_) {}
          }
          return normalizeState(parsed);
        }
      }
    } catch (_) {}
    return createStarterData();
  }

  function normalizeState(s) {
    if (!Array.isArray(s.kanban)) s.kanban = [];
    s.pages.forEach(p => {
      if (!Array.isArray(p.blocks)) p.blocks = [];
      if (!Array.isArray(p.tags)) p.tags = [];
    });
    if (!s.pages.some(p => p.id === s.activePageId)) s.activePageId = s.pages[0] ? s.pages[0].id : null;
    if (!s.activeView) s.activeView = 'page';
    if (!s.projectTitle) s.projectTitle = 'Проект';
    return s;
  }

  function blockText(b) {
    const parts = [b.title, b.content];
    (b.items || []).forEach(i => parts.push(i.text));
    (b.nodes || []).forEach(n => parts.push(n.text));
    (b.headers || []).forEach(h => parts.push(h));
    (b.notes || []).forEach(n => parts.push(n.title, n.content));
    (b.rows || []).forEach(r => Array.isArray(r) ? parts.push(...r) : parts.push(r.condition, r.result));
    return parts.filter(Boolean).join(' ').toLowerCase();
  }

  let dragBlockId = null;

  function clearDropMarks() {
    document.querySelectorAll('.merge-target,.drop-before,.drop-after')
      .forEach(el => el.classList.remove('merge-target', 'drop-before', 'drop-after'));
  }

  function dropZone(e, wrap, block, page) {
    const r = wrap.getBoundingClientRect();
    const y = (e.clientY - r.top) / r.height;
    const src = page.blocks.find(b => b.id === dragBlockId);
    if (block.type === 'table' && src && (src.type === 'text' || src.type === 'callout') && y > 0.25 && y < 0.75) return 'merge';
    return y < 0.5 ? 'before' : 'after';
  }

  function moveByDrop(page, srcId, target, zone) {
    const from = page.blocks.findIndex(b => b.id === srcId);
    if (from < 0) return;
    const [src] = page.blocks.splice(from, 1);
    if (zone === 'merge') {
      if (!Array.isArray(target.notes)) target.notes = [];
      target.notes.push({ id: uid('n'), kind: src.type, title: src.title || '', content: src.content || '' });
      saveState();
      renderBlocks(page);
      showToast('Заметка объединена с таблицей', () => {
        target.notes.pop();
        page.blocks.splice(from, 0, src);
        saveState();
        renderBlocks(page);
      });
      return;
    }
    let to = page.blocks.indexOf(target);
    if (zone === 'after') to++;
    page.blocks.splice(to, 0, src);
    saveState();
    renderBlocks(page);
  }

  function refreshBody(wrap, fn, block) {
    while (wrap.children.length > 1) wrap.lastElementChild.remove();
    fn(wrap, block);
  }

  function saveState(immediate = false) {
    if (!canEdit) return;
    hasUnsaved = true;
    const wrap = document.getElementById('saveStatus');
    const txt = document.getElementById('saveStatusText');
    wrap.classList.add('saving');
    txt.textContent = 'Сохранение...';

    const commit = () => {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
        syncServer();
        wrap.classList.remove('saving');
        const now = new Date();
        const hh = String(now.getHours()).padStart(2, '0');
        const mm = String(now.getMinutes()).padStart(2, '0');
        const destination = serverOn && !cloudStorage ? 'в папку data' : 'в браузере';
        txt.textContent = `Сохранено ${destination}, ${hh}:${mm}`;
      } catch (_) {
        txt.textContent = 'Ошибка сохранения';
      }
    };

    clearTimeout(saveTimer);
    if (immediate) commit();
    else saveTimer = setTimeout(commit, 220);
  }

  // --- Автосохранение на диск через локальный сервер (server.js) ---
  let serverOn = false;
  let cloudStorage = false;
  let syncBusy = false;
  let syncDirty = false;
  let hasUnsaved = false;
  const locallyDeletedIds = new Set();

  async function pullExternalPages() {
    if (!serverOn || syncBusy) return;
    try {
      const r = await fetch('/api/project', { cache: 'no-store' });
      if (!r.ok) return;
      const data = await r.json();
      if (!data || !Array.isArray(data.pages)) return;
      const existingIds = new Set(state.pages.map(p => p.id));
      const added = data.pages.filter(p => p && p.id && !existingIds.has(p.id) && !locallyDeletedIds.has(p.id));
      if (added.length) {
        added.forEach(p => {
          if (!Array.isArray(p.blocks)) p.blocks = [];
          if (!Array.isArray(p.tags)) p.tags = [];
          state.pages.push(p);
        });
        try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (_) {}
        renderSidebar();
        showToast('Подгружены новые страницы из папки data');
      }
    } catch (_) {}
  }

  async function syncServer() {
    if (!serverOn || !canEdit) return;
    if (syncBusy) { syncDirty = true; return; }
    syncBusy = true;
    try {
      do {
        syncDirty = false;
        const r = await fetch('/api/project', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(state)
        });
        if (!r.ok) throw new Error('save failed');
        if (!syncDirty) {
          hasUnsaved = false;
          if (cloudStorage) document.getElementById('saveStatusText').textContent = 'Сохранено на сервере';
        }
      } while (syncDirty);
    } catch (_) {
      serverOn = false;
      document.getElementById('saveStatusText').textContent = 'Сервер недоступен — сохранено в браузере';
      showToast('Сервер остановлен: правки пока только в браузере');
    }
    syncBusy = false;
  }

  function applyReadonly() {
    if (canEdit) return;
    document.querySelectorAll('input:not([type=file]):not(#searchInput):not(#editPassword), textarea').forEach(el => { if (!el.readOnly) el.readOnly = true; });
    document.querySelectorAll('select').forEach(el => { if (!el.disabled) el.disabled = true; });
  }

  function setAccess(edit) {
    canEdit = edit;
    document.body.classList.toggle('readonly', !edit);
    document.getElementById('viewBadge').classList.toggle('hidden', edit);
    applyReadonly();
  }

  function setupAuthBtn() {
    const button = document.getElementById('authBtn');
    const dialog = document.getElementById('loginDialog');
    const form = document.getElementById('loginForm');
    const input = document.getElementById('editPassword');
    const error = document.getElementById('loginError');
    const submit = document.getElementById('loginSubmit');
    const messages = {
      wrong_password: 'Неверный пароль',
      too_many_attempts: 'Слишком много попыток. Попробуйте позже.',
      auth_not_configured: 'Пароль редактора ещё не задан на сервере.',
      storage_not_configured: 'Хранилище правок ещё не подключено.',
    };
    const unavailable = 'Вход временно недоступен. Попробуйте позже.';

    button.classList.remove('hidden');
    button.querySelector('span').textContent = canEdit ? 'Выйти из режима правки' : 'Войти для редактирования';
    button.onclick = async () => {
      if (!canEdit) {
        form.reset();
        error.textContent = '';
        dialog.showModal();
        return;
      }
      try {
        const r = await fetch('/api/logout', { method: 'POST' });
        if (r.ok) return location.reload();
      } catch (_) {}
      showToast('Не удалось выйти из режима правки');
    };

    document.getElementById('loginCancel').onclick = () => dialog.close();
    dialog.onclose = () => form.reset();
    form.onsubmit = async event => {
      event.preventDefault();
      if (submit.disabled) return;
      submit.disabled = true;
      error.textContent = '';
      try {
        const r = await fetch('/api/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ password: input.value })
        });
        const data = await r.json();
        if (r.ok && data.ok === true) return location.reload();
        error.textContent = messages[data.error] || unavailable;
      } catch (_) {
        error.textContent = unavailable;
      } finally {
        submit.disabled = false;
        input.value = '';
        if (dialog.open) input.focus();
      }
    };
  }

  async function initServer() {
    const txt = document.getElementById('saveStatusText');
    if (location.protocol === 'file:') {
      txt.textContent = 'Только в браузере — запустите start.bat';
      return;
    }
    try {
      const me = await fetch('/api/me', { cache: 'no-store' }).then(r => r.json());
      if (typeof me.edit !== 'boolean') throw new Error('no server');
      cloudStorage = me.cloud === true;
      setAccess(me.edit);
      setupAuthBtn();
      const r = await fetch('/api/project', { cache: 'no-store' });
      if (r.status !== 200 && r.status !== 404) throw new Error('no project');
      serverOn = true;
      if (r.status === 200) {
        const data = await r.json();
        if (data && Array.isArray(data.pages) && data.pages.length) {
          state = normalizeState(data);
          const migrated = applyProgressionMigration(state);
          try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (_) {}
          renderAll();
          if (migrated) syncServer();
        }
      } else {
        syncServer();
      }
      window.addEventListener('focus', pullExternalPages);
      document.addEventListener('visibilitychange', () => { if (!document.hidden) pullExternalPages(); });
      const destination = cloudStorage ? 'на сервере' : 'в папку data';
      txt.textContent = canEdit ? `Сохраняется ${destination}` : 'Режим просмотра';
    } catch (_) {
      if (document.getElementById('authBtn').classList.contains('hidden')) setAccess(false);
      txt.textContent = 'Сервер недоступен';
    }
  }

  function showToast(msg, undo) {
    const el = document.getElementById('toast');
    el.textContent = msg;
    if (undo) {
      const b = document.createElement('button');
      b.className = 'toast-action';
      b.textContent = 'Отменить';
      b.addEventListener('click', () => { undo(); el.classList.add('hidden'); });
      el.appendChild(b);
    }
    el.classList.remove('hidden');
    clearTimeout(el._t);
    el._t = setTimeout(() => el.classList.add('hidden'), undo ? 6000 : 2200);
  }

  function getActivePage() {
    return state.pages.find(p => p.id === state.activePageId) || state.pages[0] || null;
  }

  function autoResize(el) {
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${el.scrollHeight}px`;
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  // --- Sidebar ---
  function renderSidebar() {
    const titleIn = document.getElementById('projectTitleInput');
    if (document.activeElement !== titleIn) {
      titleIn.value = state.projectTitle || 'Проект';
    }

    const kanbanBtn = document.getElementById('kanbanNavBtn');
    kanbanBtn.classList.toggle('active', state.activeView === 'kanban');
    document.getElementById('kanbanCountBadge').textContent = state.kanban.length;

    const container = document.getElementById('sectionsContainer');
    container.innerHTML = '';

    const q = searchQuery.trim().toLowerCase();

    SECTIONS.forEach(sec => {
      const group = document.createElement('div');
      group.className = 'nav-section';

      const head = document.createElement('div');
      head.className = 'nav-section-head';
      head.innerHTML = `<span>${sec.name}</span>`;

      const addBtn = document.createElement('button');
      addBtn.className = 'nav-add';
      addBtn.title = `Новая страница в «${sec.name}»`;
      addBtn.innerHTML = ICONS.plus;
      addBtn.addEventListener('click', () => createPage(sec.id));
      head.appendChild(addBtn);
      group.appendChild(head);

      const pages = state.pages.filter(p => {
        if (p.sectionId !== sec.id) return false;
        if (!q) return true;
        return (
          (p.title || '').toLowerCase().includes(q) ||
          (p.summary || '').toLowerCase().includes(q) ||
          (p.tags || []).some(t => t.toLowerCase().includes(q)) ||
          (p.blocks || []).some(b => blockText(b).includes(q))
        );
      });

      pages.forEach(page => {
        const row = document.createElement('button');
        row.className = 'nav-row';
        if (state.activeView === 'page' && state.activePageId === page.id) {
          row.classList.add('active');
        }
        row.innerHTML = `
          <span class="nav-icon">${ICONS.page}</span>
          <span class="nav-text"></span>
          <span class="nav-dot dot-${page.status || 'draft'}"></span>
        `;
        row.querySelector('.nav-text').textContent = page.title || 'Без названия';
        row.addEventListener('click', () => {
          state.activeView = 'page';
          state.activePageId = page.id;
          saveState(true);
          renderAll();
          closeMobileSidebar();
        });
        group.appendChild(row);
      });

      container.appendChild(group);
    });

    if (q && !container.querySelector('.nav-row')) {
      const empty = document.createElement('div');
      empty.className = 'nav-empty';
      empty.textContent = 'Ничего не найдено';
      container.appendChild(empty);
    }
  }

  function renderBreadcrumbs() {
    const el = document.getElementById('breadcrumbs');
    if (state.activeView === 'kanban') {
      el.innerHTML = `<span>${escapeHtml(state.projectTitle)}</span><span>/</span><strong>Доска задач</strong>`;
      return;
    }
    const page = getActivePage();
    if (!page) {
      el.innerHTML = `<strong>Нет страниц</strong>`;
      return;
    }
    const sec = SECTIONS.find(s => s.id === page.sectionId);
    el.innerHTML = `<span>${escapeHtml(sec ? sec.name : 'Раздел')}</span><span>/</span><strong>${escapeHtml(page.title || 'Без названия')}</strong>`;
  }

  // --- Main Editor ---
  function renderMain() {
    const editorView = document.getElementById('editorView');
    const kanbanView = document.getElementById('kanbanView');

    if (state.activeView === 'kanban') {
      editorView.classList.add('hidden');
      kanbanView.classList.remove('hidden');
      renderKanban();
      return;
    }

    kanbanView.classList.add('hidden');
    editorView.classList.remove('hidden');

    const page = getActivePage();
    if (!page) {
      createPage('stages');
      return;
    }

    const status = page.status || 'draft';
    document.getElementById('pageStatusSelect').value = status;
    document.getElementById('pageStatusDot').className = `status-dot dot-${status}`;

    document.getElementById('pageTitleInput').value = page.title || '';

    const summaryEl = document.getElementById('pageSummaryInput');
    summaryEl.value = page.summary || '';
    autoResize(summaryEl);

    renderTags(page);
    renderBlocks(page);
  }

  function renderTags(page) {
    const list = document.getElementById('tagsList');
    list.innerHTML = '';
    (page.tags || []).forEach((tag, idx) => {
      const chip = document.createElement('span');
      chip.className = 'tag-chip';
      const label = document.createElement('span');
      label.textContent = tag;
      const rm = document.createElement('button');
      rm.innerHTML = ICONS.x;
      rm.title = 'Удалить тег';
      rm.addEventListener('click', () => {
        page.tags.splice(idx, 1);
        saveState();
        renderTags(page);
      });
      chip.append(label, rm);
      list.appendChild(chip);
    });
  }

  // --- Blocks ---
  function renderBlocks(page) {
    const container = document.getElementById('blocksList');
    container.innerHTML = '';

    (page.blocks || []).forEach((block, index) => {
      const wrap = document.createElement('section');
      wrap.className = `block block-${block.type}`;

      const head = document.createElement('div');
      head.className = 'block-head';

      const left = document.createElement('div');
      left.className = 'block-head-left';

      const iconSpan = document.createElement('span');
      iconSpan.className = 'block-icon';
      iconSpan.innerHTML = ICONS[block.type] || ICONS.text;
      const grip = document.createElement('span');
      grip.className = 'block-grip';
      grip.title = 'Перетащить: к краю блока — переместить, на таблицу — объединить заметку с ней';
      grip.textContent = '⋮⋮';
      grip.addEventListener('mousedown', () => { wrap.draggable = true; });
      grip.addEventListener('mouseup', () => { wrap.draggable = false; });
      wrap.addEventListener('dragstart', (e) => {
        if (e.target !== wrap) return;
        dragBlockId = block.id;
        e.dataTransfer.setData('text/plain', block.id);
        e.dataTransfer.effectAllowed = 'move';
      });
      wrap.addEventListener('dragend', () => { wrap.draggable = false; dragBlockId = null; clearDropMarks(); });
      wrap.addEventListener('dragover', (e) => {
        if (!dragBlockId || dragBlockId === block.id) return;
        e.preventDefault();
        clearDropMarks();
        const z = dropZone(e, wrap, block, page);
        wrap.classList.add(z === 'merge' ? 'merge-target' : `drop-${z}`);
      });
      wrap.addEventListener('dragleave', (e) => { if (!wrap.contains(e.relatedTarget)) clearDropMarks(); });
      wrap.addEventListener('drop', (e) => {
        if (!dragBlockId || dragBlockId === block.id) return;
        e.preventDefault();
        const z = dropZone(e, wrap, block, page);
        const id = dragBlockId;
        dragBlockId = null;
        clearDropMarks();
        moveByDrop(page, id, block, z);
      });
      left.append(grip, iconSpan);

      const titleIn = document.createElement('input');
      titleIn.type = 'text';
      titleIn.className = 'block-title';
      titleIn.value = block.title || '';
      titleIn.placeholder = 'Заголовок блока';
      titleIn.addEventListener('input', (e) => {
        block.title = e.target.value;
        saveState();
      });
      left.appendChild(titleIn);

      const controls = document.createElement('div');
      controls.className = 'block-controls';

      const upBtn = document.createElement('button');
      upBtn.className = 'mini-btn';
      upBtn.innerHTML = ICONS.up;
      upBtn.title = 'Выше';
      upBtn.disabled = index === 0;
      upBtn.addEventListener('click', () => moveBlock(page, index, -1));

      const downBtn = document.createElement('button');
      downBtn.className = 'mini-btn';
      downBtn.innerHTML = ICONS.down;
      downBtn.title = 'Ниже';
      downBtn.disabled = index === page.blocks.length - 1;
      downBtn.addEventListener('click', () => moveBlock(page, index, 1));

      const delBtn = document.createElement('button');
      delBtn.className = 'mini-btn danger';
      delBtn.innerHTML = ICONS.x;
      delBtn.title = 'Удалить блок';
      delBtn.addEventListener('click', () => {
        const [removed] = page.blocks.splice(index, 1);
        saveState();
        renderBlocks(page);
        showToast('Блок удалён', () => {
          page.blocks.splice(index, 0, removed);
          saveState();
          renderBlocks(page);
        });
      });

      controls.append(upBtn, downBtn, delBtn);
      head.append(left, controls);
      wrap.appendChild(head);

      if (block.type === 'text') {
        const ta = document.createElement('textarea');
        ta.className = 'text-area';
        ta.rows = 2;
        ta.value = block.content || '';
        ta.placeholder = 'Начни писать...';
        ta.addEventListener('input', (e) => {
          block.content = e.target.value;
          autoResize(ta);
          saveState();
        });
        wrap.appendChild(ta);
        requestAnimationFrame(() => autoResize(ta));
      } else if (block.type === 'callout') {
        const box = document.createElement('div');
        box.className = 'callout-box';
        const ta = document.createElement('textarea');
        ta.className = 'text-area';
        ta.rows = 1;
        ta.value = block.content || '';
        ta.placeholder = 'Ключевая мысль или ограничение...';
        ta.addEventListener('input', (e) => {
          block.content = e.target.value;
          autoResize(ta);
          saveState();
        });
        box.appendChild(ta);
        wrap.appendChild(box);
        requestAnimationFrame(() => autoResize(ta));
      } else if (block.type === 'code') {
        const ta = document.createElement('textarea');
        ta.className = 'code-area';
        ta.rows = 4;
        ta.spellcheck = false;
        ta.value = block.content || '';
        ta.placeholder = '-- Псевдокод или скрипт Luau';
        ta.addEventListener('input', (e) => {
          block.content = e.target.value;
          autoResize(ta);
          saveState();
        });
        ta.addEventListener('keydown', (e) => {
          if (e.key === 'Tab') {
            e.preventDefault();
            const s = ta.selectionStart;
            const end = ta.selectionEnd;
            ta.value = ta.value.slice(0, s) + '  ' + ta.value.slice(end);
            ta.selectionStart = ta.selectionEnd = s + 2;
            block.content = ta.value;
            saveState();
          }
        });
        wrap.appendChild(ta);
        requestAnimationFrame(() => autoResize(ta));
      } else if (block.type === 'checklist') {
        renderChecklist(wrap, block);
      } else if (block.type === 'logic') {
        renderLogic(wrap, block);
      } else if (block.type === 'table') {
        renderTable(wrap, block);
      }

      container.appendChild(wrap);
    });
  }

  function renderChecklist(wrap, block) {
    if (!Array.isArray(block.items)) block.items = [];
    const total = block.items.length;
    const done = block.items.filter(i => i.done).length;
    const pct = total ? Math.round((done / total) * 100) : 0;

    const meta = document.createElement('div');
    meta.className = 'check-meta';
    meta.innerHTML = `
      <span>${done} из ${total}</span>
      <div class="progress-bar"><div class="progress-val" style="width:${pct}%"></div></div>
      <span>${pct}%</span>
    `;
    wrap.appendChild(meta);

    const list = document.createElement('div');
    list.className = 'check-list';

    block.items.forEach((item, idx) => {
      const row = document.createElement('div');
      row.className = `check-item ${item.done ? 'done' : ''}`;

      const box = document.createElement('button');
      box.type = 'button';
      box.className = 'check-box';
      box.innerHTML = ICONS.check;
      box.setAttribute('aria-pressed', String(!!item.done));
      box.addEventListener('click', () => {
        item.done = !item.done;
        saveState();
        refreshBody(wrap, renderChecklist, block);
      });

      const input = document.createElement('input');
      input.type = 'text';
      input.className = 'check-input';
      input.value = item.text || '';
      input.placeholder = 'Пункт плана... (Enter — новый)';
      input.dataset.chkId = item.id;
      input.addEventListener('input', (e) => {
        item.text = e.target.value;
        saveState();
      });
      input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault();
          const newItem = { id: uid('c'), text: '', done: false };
          block.items.splice(idx + 1, 0, newItem);
          saveState();
          refreshBody(wrap, renderChecklist, block);
          document.querySelector(`[data-chk-id="${newItem.id}"]`)?.focus();
        } else if (e.key === 'Backspace' && !item.text && block.items.length > 1) {
          e.preventDefault();
          const prevId = block.items[idx - 1]?.id;
          block.items.splice(idx, 1);
          saveState();
          refreshBody(wrap, renderChecklist, block);
          if (prevId) document.querySelector(`[data-chk-id="${prevId}"]`)?.focus();
        }
      });

      const del = document.createElement('button');
      del.className = 'mini-btn danger check-del';
      del.innerHTML = ICONS.x;
      del.title = 'Удалить пункт';
      del.addEventListener('click', () => {
        block.items.splice(idx, 1);
        saveState();
        refreshBody(wrap, renderChecklist, block);
      });

      row.append(box, input, del);
      list.appendChild(row);
    });

    wrap.appendChild(list);

    const addBtn = document.createElement('button');
    addBtn.className = 'subtle-add';
    addBtn.innerHTML = `${ICONS.plus}<span>Добавить пункт</span>`;
    addBtn.addEventListener('click', () => {
      const newItem = { id: uid('c'), text: '', done: false };
      block.items.push(newItem);
      saveState();
      refreshBody(wrap, renderChecklist, block);
      document.querySelector(`[data-chk-id="${newItem.id}"]`)?.focus();
    });
    wrap.appendChild(addBtn);
  }

  function ensureGraphData(block) {
    if (!Array.isArray(block.nodes) || !Array.isArray(block.edges)) {
      const nodes = [];
      const edges = [];
      const legacyRows = Array.isArray(block.rows) ? block.rows : [];
      let num = 1;
      legacyRows.forEach((row, idx) => {
        const y = 30 + idx * 120;
        const n1 = {
          id: uid('n'),
          num: num++,
          x: 40,
          y,
          kind: 'condition',
          text: row.condition || 'Условие'
        };
        const n2 = {
          id: uid('n'),
          num: num++,
          x: 340,
          y,
          kind: 'action',
          text: row.result || 'Результат'
        };
        nodes.push(n1, n2);
        edges.push({ id: uid('e'), from: n1.id, to: n2.id, label: '' });
      });
      if (!nodes.length) {
        const n1 = { id: uid('n'), num: 1, x: 40, y: 40, kind: 'event', text: 'Событие или старт' };
        const n2 = { id: uid('n'), num: 2, x: 40, y: 170, kind: 'condition', text: 'Проверка условия?' };
        const n3 = { id: uid('n'), num: 3, x: 320, y: 170, kind: 'action', text: 'Результат действия' };
        nodes.push(n1, n2, n3);
        edges.push(
          { id: uid('e'), from: n1.id, to: n2.id, label: '' },
          { id: uid('e'), from: n2.id, to: n3.id, label: 'да' }
        );
      }
      block.nodes = nodes;
      block.edges = edges;
      delete block.rows;
    }
    if (!block.view) block.view = { x: 20, y: 20, scale: 1 };
    if (!block.nextNum) {
      block.nextNum = block.nodes.reduce((m, n) => Math.max(m, n.num || 0), 0) + 1;
    }
  }

  let graphClip = null; // буфер копирования нод (общий для всех схем)

  function renderLogic(wrap, block) {
    ensureGraphData(block);

    const sel = new Set();
    let selectedEdgeId = null;
    let isFullscreen = false;

    const shell = document.createElement('div');
    shell.className = 'graph-shell';

    // Toolbar
    const toolbar = document.createElement('div');
    toolbar.className = 'graph-toolbar';

    const leftTools = document.createElement('div');
    leftTools.className = 'graph-toolbar-group';

    const addNodeBtn = document.createElement('button');
    addNodeBtn.className = 'tool-btn';
    addNodeBtn.innerHTML = `${ICONS.plus}<span>Нода</span>`;
    addNodeBtn.title = 'Добавить новую ноду (или двойной клик по полю)';

    const pasteBtn = document.createElement('button');
    pasteBtn.className = 'tool-btn';
    pasteBtn.type = 'button';
    pasteBtn.textContent = 'Вставить схему';
    pasteBtn.addEventListener('click', () => openGraphImport(block));

    const hint = document.createElement('span');
    hint.className = 'graph-hint';
    hint.textContent = 'Точка снизу — связь · 2× клик по полю — нода · 2× клик по ноде — текст · Shift+рамка — выделить несколько';

    leftTools.append(addNodeBtn, pasteBtn, hint);

    const rightTools = document.createElement('div');
    rightTools.className = 'graph-toolbar-group';

    const zoomOutBtn = document.createElement('button');
    zoomOutBtn.className = 'mini-btn';
    zoomOutBtn.innerHTML = ICONS.minus;
    zoomOutBtn.title = 'Отдалить';

    const zoomResetBtn = document.createElement('button');
    zoomResetBtn.className = 'tool-btn';
    zoomResetBtn.textContent = `${Math.round((block.view.scale || 1) * 100)}%`;
    zoomResetBtn.title = 'Сбросить масштаб и позицию';

    const zoomInBtn = document.createElement('button');
    zoomInBtn.className = 'mini-btn';
    zoomInBtn.innerHTML = ICONS.plus;
    zoomInBtn.title = 'Приблизить';

    const fsBtn = document.createElement('button');
    fsBtn.className = 'tool-btn';
    fsBtn.innerHTML = `${ICONS.maximize}<span>На весь экран</span>`;

    rightTools.append(zoomOutBtn, zoomResetBtn, zoomInBtn, fsBtn);
    toolbar.append(leftTools, rightTools);
    shell.appendChild(toolbar);

    // Viewport & Stage
    const viewport = document.createElement('div');
    viewport.className = 'graph-viewport';

    const stage = document.createElement('div');
    stage.className = 'graph-stage';

    const svgNS = 'http://www.w3.org/2000/svg';
    const markerId = `arrow_${block.id}`;
    const markerSelId = `arrow_sel_${block.id}`;

    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('class', 'graph-svg');
    svg.innerHTML = `
      <defs>
        <marker id="${markerId}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
          <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#7b8aa3" />
        </marker>
        <marker id="${markerSelId}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
          <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#5e9cff" />
        </marker>
      </defs>
    `;

    const edgesGroup = document.createElementNS(svgNS, 'g');
    const previewPath = document.createElementNS(svgNS, 'path');
    previewPath.setAttribute('class', 'graph-edge-preview hidden');
    previewPath.setAttribute('marker-end', `url(#${markerSelId})`);
    svg.append(edgesGroup, previewPath);

    const labelsLayer = document.createElement('div');
    const nodesLayer = document.createElement('div');

    stage.append(svg, labelsLayer, nodesLayer);
    viewport.appendChild(stage);

    // Floating Selection Bar
    const selBar = document.createElement('div');
    selBar.className = 'graph-selection-bar hidden';
    viewport.appendChild(selBar);

    shell.appendChild(viewport);
    wrap.appendChild(shell);

    viewport.tabIndex = 0;
    shell.addEventListener('keydown', (e) => {
      if (/^(INPUT|TEXTAREA)$/.test(e.target.tagName)) {
        if (e.key === 'Escape' && e.target.closest('.graph-node')) { e.target.blur(); viewport.focus(); }
        return;
      }
      if (e.key === 'Escape') {
        if (isFullscreen) setFullscreen(false); else clearSelection();
        return;
      }
      if (!canEdit) return;
      if (e.key === 'Delete' || e.key === 'Backspace') {
        if (selectedEdgeId) {
          block.edges = block.edges.filter(ed => ed.id !== selectedEdgeId);
          selectedEdgeId = null;
        } else if (sel.size) {
          deleteSelected();
        } else return;
        e.preventDefault();
        saveState();
        renderGraph();
      } else if (e.key === 'Enter' && sel.size === 1) {
        e.preventDefault();
        startEdit([...sel][0]);
      } else if ((e.ctrlKey || e.metaKey) && e.code === 'KeyA') {
        e.preventDefault();
        setSel(block.nodes.map(n => n.id));
      } else if ((e.ctrlKey || e.metaKey) && e.code === 'KeyC') {
        if (copySelected()) { e.preventDefault(); showToast(`Скопировано нод: ${graphClip.nodes.length}`); }
      } else if ((e.ctrlKey || e.metaKey) && e.code === 'KeyV') {
        if (graphClip) { e.preventDefault(); pasteClip(); }
      } else if ((e.ctrlKey || e.metaKey) && e.code === 'KeyD') {
        e.preventDefault();
        if (copySelected()) pasteClip();
      } else {
        const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
        if (!d || !sel.size) return;
        e.preventDefault();
        const step = e.shiftKey ? 40 : 10;
        block.nodes.forEach(n => {
          if (!sel.has(n.id)) return;
          n.x += d[0] * step;
          n.y += d[1] * step;
          const nEl = nodeEls.get(n.id);
          nEl.style.left = `${n.x}px`;
          nEl.style.top = `${n.y}px`;
        });
        renderEdges();
        saveState();
      }
    });

    const nodeEls = new Map();

    function applyTransform() {
      const { x, y, scale } = block.view;
      stage.style.transform = `translate(${x}px, ${y}px) scale(${scale})`;
      viewport.style.backgroundPosition = `${x}px ${y}px`;
      zoomResetBtn.textContent = `${Math.round(scale * 100)}%`;
    }

    function clientToStage(clientX, clientY) {
      const rect = viewport.getBoundingClientRect();
      return {
        x: (clientX - rect.left - block.view.x) / block.view.scale,
        y: (clientY - rect.top - block.view.y) / block.view.scale
      };
    }

    function getNodeRect(node) {
      const el = nodeEls.get(node.id);
      const w = el ? el.offsetWidth : 190;
      const h = el ? el.offsetHeight : 54;
      return { x: node.x, y: node.y, w, h, cx: node.x + w / 2, cy: node.y + h / 2 };
    }

    function computeCurve(fromNode, toNode, shift = 0) {
      const a = getNodeRect(fromNode);
      const b = getNodeRect(toNode);
      const dx = b.cx - a.cx;
      const dy = b.cy - a.cy;
      const GAP = 4;
      let p1, p2, n1, n2;
      if (Math.abs(dy) >= Math.abs(dx) * 0.6) {
        const down = dy >= 0;
        p1 = { x: a.cx + shift, y: down ? a.y + a.h + GAP : a.y - GAP };
        n1 = { x: 0, y: down ? 1 : -1 };
        p2 = { x: b.cx + shift, y: down ? b.y - GAP : b.y + b.h + GAP };
        n2 = { x: 0, y: down ? -1 : 1 };
      } else {
        const right = dx >= 0;
        p1 = { x: right ? a.x + a.w + GAP : a.x - GAP, y: a.cy + shift };
        n1 = { x: right ? 1 : -1, y: 0 };
        p2 = { x: right ? b.x - GAP : b.x + b.w + GAP, y: b.cy + shift };
        n2 = { x: right ? -1 : 1, y: 0 };
      }
      const k = Math.min(140, Math.max(36, Math.hypot(p2.x - p1.x, p2.y - p1.y) * 0.4));
      const c1 = { x: p1.x + n1.x * k, y: p1.y + n1.y * k };
      const c2 = { x: p2.x + n2.x * k, y: p2.y + n2.y * k };
      const d = `M ${p1.x} ${p1.y} C ${c1.x} ${c1.y}, ${c2.x} ${c2.y}, ${p2.x} ${p2.y}`;
      const mx = 0.125 * p1.x + 0.375 * c1.x + 0.375 * c2.x + 0.125 * p2.x;
      const my = 0.125 * p1.y + 0.375 * c1.y + 0.375 * c2.y + 0.125 * p2.y;
      return { d, mx, my };
    }

    function renderEdges() {
      edgesGroup.innerHTML = '';
      labelsLayer.innerHTML = '';

      block.edges.forEach(edge => {
        const fromNode = block.nodes.find(n => n.id === edge.from);
        const toNode = block.nodes.find(n => n.id === edge.to);
        if (!fromNode || !toNode) return;

        const hasReverse = block.edges.some(e2 => e2.from === edge.to && e2.to === edge.from);
        const { d, mx, my } = computeCurve(fromNode, toNode, hasReverse ? (edge.from < edge.to ? 10 : -10) : 0);
        const isSel = selectedEdgeId === edge.id;

        const g = document.createElementNS(svgNS, 'g');
        g.setAttribute('class', `graph-edge-group ${isSel ? 'selected' : ''}`);

        const hit = document.createElementNS(svgNS, 'path');
        hit.setAttribute('class', 'graph-edge-hit');
        hit.setAttribute('d', d);

        const path = document.createElementNS(svgNS, 'path');
        path.setAttribute('class', 'graph-edge-path');
        path.setAttribute('d', d);
        path.setAttribute('marker-end', `url(#${isSel ? markerSelId : markerId})`);

        hit.addEventListener('click', (e) => {
          e.stopPropagation();
          selectEdge(edge.id, true);
        });

        const halo = document.createElementNS(svgNS, 'path');
        halo.setAttribute('class', 'graph-edge-halo');
        halo.setAttribute('d', d);
        g.append(halo, hit, path);
        edgesGroup.appendChild(g);

        // Edge label pill
        const labelEl = document.createElement('div');
        labelEl.className = `graph-edge-label ${isSel ? 'selected' : ''} ${!edge.label ? 'empty' : ''}`;
        labelEl.style.left = `${mx}px`;
        labelEl.style.top = `${my}px`;

        if (isSel) {
          const inp = document.createElement('input');
          inp.type = 'text';
          inp.value = edge.label || '';
          inp.placeholder = 'подпись...';
          inp.dataset.edgeInput = edge.id;
          inp.addEventListener('click', (e) => e.stopPropagation());
          inp.addEventListener('pointerdown', (e) => e.stopPropagation());
          inp.addEventListener('input', (e) => {
            edge.label = e.target.value;
            labelEl.classList.toggle('empty', !edge.label);
            saveState();
          });
          inp.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === 'Escape') {
              e.preventDefault();
              clearSelection();
            }
          });
          labelEl.appendChild(inp);
        } else {
          labelEl.textContent = edge.label || '+ подпись';
          labelEl.addEventListener('click', (e) => {
            e.stopPropagation();
            selectEdge(edge.id, true);
          });
        }

        labelsLayer.appendChild(labelEl);
      });
    }

    function copySelected() {
      const nodes = block.nodes.filter(n => sel.has(n.id));
      if (!nodes.length) return false;
      const ids = new Set(nodes.map(n => n.id));
      graphClip = {
        nodes: JSON.parse(JSON.stringify(nodes)),
        edges: JSON.parse(JSON.stringify(block.edges.filter(ed => ids.has(ed.from) && ids.has(ed.to)))),
        pastes: 0
      };
      return true;
    }

    function pasteClip() {
      if (!graphClip) return;
      graphClip.pastes++;
      const off = 30 * graphClip.pastes;
      const map = new Map();
      sel.clear();
      graphClip.nodes.forEach(n => {
        const copy = { ...n, id: uid('n'), num: block.nextNum++, x: n.x + off, y: n.y + off };
        map.set(n.id, copy.id);
        block.nodes.push(copy);
        sel.add(copy.id);
      });
      graphClip.edges.forEach(ed => {
        block.edges.push({ id: uid('e'), from: map.get(ed.from), to: map.get(ed.to), label: ed.label || '' });
      });
      selectedEdgeId = null;
      saveState();
      renderGraph();
      showToast(`Вставлено нод: ${graphClip.nodes.length}`);
    }

    function deleteSelected() {
      block.nodes = block.nodes.filter(n => !sel.has(n.id));
      block.edges = block.edges.filter(ed => !sel.has(ed.from) && !sel.has(ed.to));
      sel.clear();
    }

    function startEdit(id) {
      const el = nodeEls.get(id);
      if (!el) return;
      el.classList.add('editing');
      const ta = el.querySelector('textarea');
      ta.focus();
      ta.setSelectionRange(ta.value.length, ta.value.length);
    }

    function setSel(ids) {
      sel.clear();
      ids.forEach(i => sel.add(i));
      selectedEdgeId = null;
      nodeEls.forEach((el, nid) => el.classList.toggle('selected', sel.has(nid)));
      renderEdges();
      renderSelectionBar();
    }

    function renderSelectionBar() {
      selBar.innerHTML = '';
      if (sel.size) {
        const nodes = block.nodes.filter(n => sel.has(n.id));
        if (!nodes.length) { selBar.classList.add('hidden'); return; }
        selBar.classList.remove('hidden');
        if (nodes.length > 1) {
          const c = document.createElement('span');
          c.className = 'graph-hint';
          c.textContent = `Выбрано: ${nodes.length}`;
          selBar.appendChild(c);
        }
        [
          { id: 'event', label: 'Событие' },
          { id: 'condition', label: 'Условие' },
          { id: 'action', label: 'Действие' },
          { id: 'note', label: 'Пояснение' }
        ].forEach(k => {
          const btn = document.createElement('button');
          btn.className = `kind-chip ${nodes.every(n => n.kind === k.id) ? 'active' : ''}`;
          btn.innerHTML = `<span class="kind-dot ${k.id}"></span><span>${k.label}</span>`;
          btn.addEventListener('click', (e) => {
            e.stopPropagation();
            nodes.forEach(n => { n.kind = k.id; });
            saveState();
            renderGraph();
          });
          selBar.appendChild(btn);
        });
        const sep0 = document.createElement('div');
        sep0.className = 'graph-bar-sep';
        selBar.appendChild(sep0);
        const dupBtn = document.createElement('button');
        dupBtn.className = 'kind-chip';
        dupBtn.textContent = 'Дублировать';
        dupBtn.title = 'Копия выбранных нод со связями между ними (Ctrl+D)';
        dupBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          if (copySelected()) pasteClip();
        });
        selBar.appendChild(dupBtn);
        const sep = document.createElement('div');
        sep.className = 'graph-bar-sep';
        selBar.appendChild(sep);
        const delBtn = document.createElement('button');
        delBtn.className = 'mini-btn danger';
        delBtn.innerHTML = ICONS.trash;
        delBtn.title = nodes.length > 1 ? 'Удалить выбранные ноды' : 'Удалить ноду';
        delBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          deleteSelected();
          saveState();
          renderGraph();
        });
        selBar.appendChild(delBtn);
      } else if (selectedEdgeId) {
        const edge = block.edges.find(ed => ed.id === selectedEdgeId);
        if (!edge) { selBar.classList.add('hidden'); return; }
        selBar.classList.remove('hidden');
        const lbl = document.createElement('span');
        lbl.className = 'graph-hint';
        lbl.textContent = 'Связь выбрана — впиши подпись на стрелке';
        const sep = document.createElement('div');
        sep.className = 'graph-bar-sep';
        const delBtn = document.createElement('button');
        delBtn.className = 'mini-btn danger';
        delBtn.innerHTML = ICONS.trash;
        delBtn.title = 'Удалить связь';
        delBtn.addEventListener('click', (e) => {
          e.stopPropagation();
          block.edges = block.edges.filter(ed => ed.id !== edge.id);
          selectedEdgeId = null;
          saveState();
          renderGraph();
        });
        selBar.append(lbl, sep, delBtn);
      } else {
        selBar.classList.add('hidden');
      }
    }

    function selectEdge(id, focusInput = false) {
      sel.clear();
      selectedEdgeId = id;
      nodeEls.forEach(el => el.classList.remove('selected'));
      renderEdges();
      renderSelectionBar();
      if (focusInput) {
        const inp = labelsLayer.querySelector(`[data-edge-input="${id}"]`);
        inp?.focus();
        inp?.select();
      }
    }

    function clearSelection() {
      sel.clear();
      selectedEdgeId = null;
      nodeEls.forEach(el => el.classList.remove('selected'));
      renderEdges();
      renderSelectionBar();
    }

    function createNodeAt(x, y, kind = 'event', text = '') {
      const node = {
        id: uid('n'),
        num: block.nextNum++,
        x: Math.round(x),
        y: Math.round(y),
        kind,
        text
      };
      block.nodes.push(node);
      return node;
    }

    function renderNodes() {
      nodesLayer.innerHTML = '';
      nodeEls.clear();

      block.nodes.forEach(node => {
        const el = document.createElement('div');
        el.className = `graph-node kind-${node.kind || 'note'} ${sel.has(node.id) ? 'selected' : ''}`;
        el.style.left = `${node.x}px`;
        el.style.top = `${node.y}px`;
        el.dataset.nodeId = node.id;

        const ta = document.createElement('textarea');
        ta.className = 'graph-node-text';
        ta.rows = 1;
        ta.value = node.text || '';
        ta.placeholder = 'Текст ноды...';
        ta.addEventListener('blur', () => el.classList.remove('editing'));
        ta.addEventListener('input', (e) => {
          node.text = e.target.value;
          autoResize(ta);
          renderEdges();
          saveState();
        });

        const numEl = document.createElement('span');
        numEl.className = 'graph-node-num';
        numEl.textContent = node.num || '';

        const handle = document.createElement('div');
        handle.className = 'graph-handle';
        handle.title = 'Потяни, чтобы связать с другой нодой или создать новую';

        // Перетаскивание (всех выделенных нод)
        el.addEventListener('dblclick', (e) => { e.stopPropagation(); if (canEdit) startEdit(node.id); });
        el.addEventListener('pointerdown', (e) => {
          if (e.target === handle || e.button !== 0) return;
          e.stopPropagation();
          if (!canEdit) return;
          if (el.classList.contains('editing') && e.target === ta) return;
          if (e.shiftKey || e.ctrlKey || e.metaKey) {
            const ids = new Set(sel);
            if (ids.has(node.id)) ids.delete(node.id); else ids.add(node.id);
            setSel([...ids]);
            return;
          }
          if (!sel.has(node.id)) setSel([node.id]);
          const startX = e.clientX;
          const startY = e.clientY;
          const group = block.nodes.filter(n => sel.has(n.id)).map(n => ({ n, x: n.x, y: n.y, el: nodeEls.get(n.id) }));
          let moved = false;

          const onMove = (ev) => {
            const dx = (ev.clientX - startX) / block.view.scale;
            const dy = (ev.clientY - startY) / block.view.scale;
            if (!moved && Math.abs(dx) < 3 && Math.abs(dy) < 3) return;
            moved = true;
            group.forEach(g => {
              g.n.x = Math.round(g.x + dx);
              g.n.y = Math.round(g.y + dy);
              g.el.style.left = `${g.n.x}px`;
              g.el.style.top = `${g.n.y}px`;
            });
            renderEdges();
          };

          const onUp = () => {
            window.removeEventListener('pointermove', onMove);
            window.removeEventListener('pointerup', onUp);
            if (moved) saveState();
            else if (sel.size > 1) setSel([node.id]);
          };

          window.addEventListener('pointermove', onMove);
          window.addEventListener('pointerup', onUp);
        });

        // Edge creation drag from handle
        handle.addEventListener('pointerdown', (e) => {
          e.stopPropagation();
          e.preventDefault();
          const a = getNodeRect(node);
          const sx = a.cx;
          const sy = a.y + a.h + 4;
          let hoverNodeId = null;

          previewPath.classList.remove('hidden');

          const onMove = (ev) => {
            const pt = clientToStage(ev.clientX, ev.clientY);
            const bend = Math.max(40, Math.abs(pt.y - sy) * 0.4);
            previewPath.setAttribute('d', `M ${sx} ${sy} C ${sx} ${sy + bend}, ${pt.x} ${pt.y - bend}, ${pt.x} ${pt.y}`);

            // Detect drop target node
            let found = null;
            nodeEls.forEach((nEl, nid) => {
              if (nid === node.id) return;
              const r = nEl.getBoundingClientRect();
              const isOver = ev.clientX >= r.left && ev.clientX <= r.right && ev.clientY >= r.top && ev.clientY <= r.bottom;
              nEl.classList.toggle('drop-target', isOver);
              if (isOver) found = nid;
            });
            hoverNodeId = found;
          };

          const onUp = (ev) => {
            window.removeEventListener('pointermove', onMove);
            window.removeEventListener('pointerup', onUp);
            previewPath.classList.add('hidden');
            nodeEls.forEach(nEl => nEl.classList.remove('drop-target'));

            if (hoverNodeId) {
              const exists = block.edges.some(ed => ed.from === node.id && ed.to === hoverNodeId);
              if (!exists) {
                const newEdge = { id: uid('e'), from: node.id, to: hoverNodeId, label: '' };
                block.edges.push(newEdge);
                saveState();
                selectEdge(newEdge.id, true);
              }
            } else {
              const pt = clientToStage(ev.clientX, ev.clientY);
              const dist = Math.hypot(pt.x - sx, pt.y - sy);
              if (dist > 35) {
                const nextKind = node.kind === 'condition' ? 'action' : node.kind === 'event' ? 'condition' : 'action';
                const newNode = createNodeAt(pt.x - 95, pt.y - 10, nextKind, '');
                const newEdge = { id: uid('e'), from: node.id, to: newNode.id, label: '' };
                block.edges.push(newEdge);
                sel.clear(); sel.add(newNode.id); selectedEdgeId = null;
                saveState();
                renderGraph();
                startEdit(newNode.id);
              }
            }
          };

          window.addEventListener('pointermove', onMove);
          window.addEventListener('pointerup', onUp);
        });

        el.append(ta, numEl, handle);
        nodesLayer.appendChild(el);
        nodeEls.set(node.id, el);
        requestAnimationFrame(() => autoResize(ta));
      });
    }

    function renderGraph() {
      applyTransform();
      renderNodes();
      requestAnimationFrame(() => {
        renderEdges();
        renderSelectionBar();
      });
    }

    function startMarquee(e) {
      const box = document.createElement('div');
      box.className = 'graph-marquee';
      viewport.appendChild(box);
      const vr = viewport.getBoundingClientRect();
      const x0 = e.clientX;
      const y0 = e.clientY;
      const onMove = (ev) => {
        const l = Math.min(x0, ev.clientX);
        const t = Math.min(y0, ev.clientY);
        const w = Math.abs(ev.clientX - x0);
        const h = Math.abs(ev.clientY - y0);
        box.style.cssText = `left:${l - vr.left}px;top:${t - vr.top}px;width:${w}px;height:${h}px`;
        const ids = [];
        nodeEls.forEach((nEl, id) => {
          const r = nEl.getBoundingClientRect();
          if (r.right > l && r.left < l + w && r.bottom > t && r.top < t + h) ids.push(id);
        });
        setSel(ids);
      };
      const onUp = () => {
        box.remove();
        window.removeEventListener('pointermove', onMove);
        window.removeEventListener('pointerup', onUp);
      };
      window.addEventListener('pointermove', onMove);
      window.addEventListener('pointerup', onUp);
    }

    // Pan viewport
    viewport.addEventListener('pointerdown', (e) => {
      if (e.target !== viewport && e.target !== stage && e.target !== svg) return;
      if (e.shiftKey) { clearSelection(); startMarquee(e); return; }
      clearSelection();
      viewport.classList.add('panning');
      const startX = e.clientX;
      const startY = e.clientY;
      const origX = block.view.x;
      const origY = block.view.y;

      const onMove = (ev) => {
        block.view.x = Math.round(origX + (ev.clientX - startX));
        block.view.y = Math.round(origY + (ev.clientY - startY));
        applyTransform();
      };

      const onUp = () => {
        viewport.classList.remove('panning');
        window.removeEventListener('pointermove', onMove);
        window.removeEventListener('pointerup', onUp);
        saveState();
      };

      window.addEventListener('pointermove', onMove);
      window.addEventListener('pointerup', onUp);
    });

    // Double-click empty canvas -> add node
    viewport.addEventListener('dblclick', (e) => {
      if (!canEdit) return;
      if (e.target !== viewport && e.target !== stage && e.target !== svg) return;
      const pt = clientToStage(e.clientX, e.clientY);
      const newNode = createNodeAt(pt.x - 95, pt.y - 24, 'event', '');
      sel.clear(); sel.add(newNode.id); selectedEdgeId = null;
      saveState();
      renderGraph();
      startEdit(newNode.id);
    });

    // Wheel zoom when Ctrl is pressed or in fullscreen
    viewport.addEventListener('wheel', (e) => {
      if (!e.ctrlKey && !isFullscreen) return;
      e.preventDefault();
      const delta = e.deltaY < 0 ? 0.1 : -0.1;
      block.view.scale = Math.min(1.8, Math.max(0.45, +(block.view.scale + delta).toFixed(2)));
      applyTransform();
      saveState();
    }, { passive: false });

    // Toolbar actions
    addNodeBtn.addEventListener('click', () => {
      const rect = viewport.getBoundingClientRect();
      const pt = clientToStage(rect.left + rect.width / 2, rect.top + rect.height / 2);
      const jitter = (block.nodes.length % 5) * 18;
      const newNode = createNodeAt(pt.x - 95 + jitter, pt.y - 24 + jitter, 'event', '');
      sel.clear(); sel.add(newNode.id); selectedEdgeId = null;
      saveState();
      renderGraph();
      startEdit(newNode.id);
    });

    zoomInBtn.addEventListener('click', () => {
      block.view.scale = Math.min(1.8, +(block.view.scale + 0.15).toFixed(2));
      applyTransform();
      saveState();
    });

    zoomOutBtn.addEventListener('click', () => {
      block.view.scale = Math.max(0.45, +(block.view.scale - 0.15).toFixed(2));
      applyTransform();
      saveState();
    });

    zoomResetBtn.addEventListener('click', () => {
      block.view = { x: 20, y: 20, scale: 1 };
      applyTransform();
      saveState();
    });

    function setFullscreen(val) {
      isFullscreen = val;
      shell.classList.toggle('fullscreen', isFullscreen);
      fsBtn.innerHTML = isFullscreen
        ? `${ICONS.minimize}<span>Свернуть</span>`
        : `${ICONS.maximize}<span>На весь экран</span>`;
      requestAnimationFrame(() => renderEdges());
    }

    fsBtn.addEventListener('click', () => setFullscreen(!isFullscreen));

    renderGraph();
  }

  function renderTable(wrap, block) {
    if (!Array.isArray(block.headers)) block.headers = ['Название', 'Детали', 'Цена'];
    if (!Array.isArray(block.rows)) block.rows = [];

    const tableWrap = document.createElement('div');
    tableWrap.className = 'table-wrap';

    const table = document.createElement('table');
    table.className = 'clean-table';
    table.style.minWidth = `${block.headers.length * 90 + 32}px`;

    const thead = document.createElement('thead');
    const htr = document.createElement('tr');
    block.headers.forEach((h, cIdx) => {
      const th = document.createElement('th');
      const inp = document.createElement('textarea');
      inp.rows = 1;
      inp.className = 'cell-input';
      requestAnimationFrame(() => autoResize(inp));
      inp.value = h;
      inp.addEventListener('input', (e) => {
        block.headers[cIdx] = e.target.value;
        autoResize(inp);
        saveState();
      });
      const box = document.createElement('div');
      box.className = 'th-box';
      const colDel = document.createElement('button');
      colDel.className = 'mini-btn danger col-del';
      colDel.innerHTML = ICONS.x;
      colDel.title = 'Удалить столбец';
      colDel.addEventListener('click', () => {
        if (block.headers.length <= 1) { showToast('Нельзя удалить последний столбец'); return; }
        const [h0] = block.headers.splice(cIdx, 1);
        const cells = block.rows.map(r => r.splice(cIdx, 1)[0]);
        saveState();
        refreshBody(wrap, renderTable, block);
        showToast('Столбец удалён', () => {
          block.headers.splice(cIdx, 0, h0);
          block.rows.forEach((r, i) => r.splice(cIdx, 0, cells[i] || ''));
          saveState();
          refreshBody(wrap, renderTable, block);
        });
      });
      box.append(inp, colDel);
      th.appendChild(box);
      htr.appendChild(th);
    });
    const actTh = document.createElement('th');
    actTh.className = 'table-del-col';
    htr.appendChild(actTh);
    thead.appendChild(htr);
    table.appendChild(thead);

    const tbody = document.createElement('tbody');
    block.rows.forEach((row, rIdx) => {
      const tr = document.createElement('tr');
      block.headers.forEach((_, cIdx) => {
        const td = document.createElement('td');
        const inp = document.createElement('textarea');
        inp.rows = 1;
        inp.className = 'cell-input';
        requestAnimationFrame(() => autoResize(inp));
        inp.value = row[cIdx] || '';
        inp.addEventListener('input', (e) => {
          row[cIdx] = e.target.value;
          autoResize(inp);
          saveState();
        });
        td.appendChild(inp);
        tr.appendChild(td);
      });

      const delTd = document.createElement('td');
      delTd.className = 'table-del-col';
      const delBtn = document.createElement('button');
      delBtn.className = 'mini-btn danger';
      delBtn.innerHTML = ICONS.x;
      delBtn.title = 'Удалить строку';
      delBtn.addEventListener('click', () => {
        block.rows.splice(rIdx, 1);
        saveState();
        refreshBody(wrap, renderTable, block);
      });
      delTd.appendChild(delBtn);
      tr.appendChild(delTd);
      tbody.appendChild(tr);
    });

    table.appendChild(tbody);
    tableWrap.appendChild(table);
    (block.notes || []).forEach((note, nIdx) => {
      const box = document.createElement('div');
      box.className = `merged-note${note.kind === 'callout' ? ' callout' : ''}`;
      const top = document.createElement('div');
      top.className = 'merged-note-head';
      const t = document.createElement('input');
      t.type = 'text';
      t.className = 'merged-note-title';
      t.value = note.title || '';
      t.placeholder = 'Заголовок заметки';
      t.addEventListener('input', (e) => { note.title = e.target.value; saveState(); });
      const det = document.createElement('button');
      det.className = 'mini-btn';
      det.innerHTML = ICONS.maximize;
      det.title = 'Вынести заметку из таблицы';
      det.addEventListener('click', () => {
        const page = getActivePage();
        block.notes.splice(nIdx, 1);
        page.blocks.splice(page.blocks.indexOf(block) + 1, 0, { id: uid('b'), type: note.kind || 'text', title: note.title, content: note.content });
        saveState();
        renderBlocks(page);
      });
      const ta = document.createElement('textarea');
      ta.className = 'text-area';
      ta.rows = 1;
      ta.value = note.content || '';
      ta.placeholder = 'Текст заметки...';
      ta.addEventListener('input', (e) => { note.content = e.target.value; autoResize(ta); saveState(); });
      top.append(t, det);
      box.append(top, ta);
      wrap.appendChild(box);
      requestAnimationFrame(() => autoResize(ta));
    });

    wrap.appendChild(tableWrap);

    const foot = document.createElement('div');
    foot.className = 'table-foot';

    const addRow = document.createElement('button');
    addRow.className = 'subtle-add';
    addRow.innerHTML = `${ICONS.plus}<span>Строка</span>`;
    addRow.addEventListener('click', () => {
      block.rows.push(block.headers.map(() => ''));
      saveState();
      refreshBody(wrap, renderTable, block);
    });

    const addCol = document.createElement('button');
    addCol.className = 'subtle-add';
    addCol.innerHTML = `${ICONS.plus}<span>Столбец</span>`;
    addCol.addEventListener('click', () => {
      block.headers.push(`Колонка ${block.headers.length + 1}`);
      block.rows.forEach(r => r.push(''));
      saveState();
      refreshBody(wrap, renderTable, block);
    });

    foot.append(addRow, addCol);
    wrap.appendChild(foot);
  }

  function moveBlock(page, index, delta) {
    const target = index + delta;
    if (target < 0 || target >= page.blocks.length) return;
    const [moved] = page.blocks.splice(index, 1);
    page.blocks.splice(target, 0, moved);
    saveState();
    renderBlocks(page);
  }

  function openGraphImport(afterBlock) {
    const page = getActivePage();
    if (!canEdit || !page) return;

    const dialog = document.getElementById('graphImportDialog');
    const form = document.getElementById('graphImportForm');
    const source = document.getElementById('graphImportSource');
    const error = document.getElementById('graphImportError');
    source.value = '';
    source.removeAttribute('aria-invalid');
    error.textContent = '';

    form.onsubmit = event => {
      event.preventDefault();
      if (!canEdit || getActivePage() !== page) return;

      let graph;
      try {
        graph = parseMermaidFlowchart(source.value);
      } catch (problem) {
        if (!(problem instanceof SyntaxError)) throw problem;
        error.textContent = problem.message;
        source.setAttribute('aria-invalid', 'true');
        source.focus();
        return;
      }

      const ids = new Map(graph.nodes.map(node => [node.id, uid('n')]));
      const container = document.getElementById('blocksList');
      const width = Math.max(...graph.nodes.map(node => node.x + 170));
      const scale = Math.max(0.45, Math.min(1, (container.clientWidth - 32) / width));
      const previousIndex = page.blocks.indexOf(afterBlock);
      const index = previousIndex === -1 ? page.blocks.length : previousIndex + 1;
      page.blocks.splice(index, 0, {
        id: uid('b'),
        type: 'logic',
        title: 'Вставленная схема',
        view: { x: Math.max(16, Math.round((container.clientWidth - width * scale) / 2)), y: 16, scale },
        nextNum: graph.nodes.length + 1,
        nodes: graph.nodes.map((node, i) => ({ ...node, id: ids.get(node.id), num: i + 1 })),
        edges: graph.edges.map(edge => ({
          id: uid('e'),
          from: ids.get(edge.from),
          to: ids.get(edge.to),
          label: edge.label
        }))
      });
      dialog.close();
      saveState(true);
      renderBlocks(page);
      const inserted = container.children[index];
      inserted?.scrollIntoView({ block: 'nearest' });
      inserted?.querySelector('.graph-viewport')?.focus({ preventScroll: true });
      showToast('Схема вставлена');
    };
    dialog.showModal();
    source.focus();
  }

  function addBlock(type) {
    const page = getActivePage();
    if (!page) return;

    if (type === 'logic') {
      const n1 = uid('n');
      const n2 = uid('n');
      const n3 = uid('n');
      page.blocks.push({
        id: uid('b'),
        type: 'logic',
        title: 'Схема логики',
        view: { x: 24, y: 20, scale: 1 },
        nextNum: 4,
        nodes: [
          { id: n1, num: 1, x: 40, y: 30, kind: 'event', text: 'Событие или старт' },
          { id: n2, num: 2, x: 40, y: 155, kind: 'condition', text: 'Проверка условия?' },
          { id: n3, num: 3, x: 320, y: 155, kind: 'action', text: 'Действие / результат' }
        ],
        edges: [
          { id: uid('e'), from: n1, to: n2, label: '' },
          { id: uid('e'), from: n2, to: n3, label: 'да' }
        ]
      });
      saveState();
      renderBlocks(page);
      document.getElementById('blocksList').lastElementChild?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }

    const defaults = {
      text: { id: uid('b'), type: 'text', title: 'Заметка', content: '' },
      checklist: { id: uid('b'), type: 'checklist', title: 'Чеклист', items: [{ id: uid('c'), text: '', done: false }] },
      table: { id: uid('b'), type: 'table', title: 'Таблица', headers: ['Название', 'Детали', 'Цена', 'Заметка'], rows: [['', '', '', '']] },
      code: { id: uid('b'), type: 'code', title: 'Код (Luau)', content: '' },
      callout: { id: uid('b'), type: 'callout', title: 'Важная заметка', content: '' }
    };

    if (!defaults[type]) return;
    page.blocks.push(defaults[type]);
    saveState();
    renderBlocks(page);
    document.getElementById('blocksList').lastElementChild?.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }

  function createPage(sectionId) {
    const page = {
      id: uid('p'),
      sectionId,
      title: 'Новая страница',
      summary: '',
      status: 'draft',
      tags: [],
      blocks: [{ id: uid('b'), type: 'text', title: 'Описание', content: '' }]
    };
    state.pages.push(page);
    state.activeView = 'page';
    state.activePageId = page.id;
    saveState(true);
    renderAll();
    const titleIn = document.getElementById('pageTitleInput');
    titleIn.focus();
    titleIn.select();
  }

  function deleteActivePage() {
    const page = getActivePage();
    if (!page) return;
    if (state.pages.length <= 1) {
      showToast('Нельзя удалить последнюю страницу');
      return;
    }
    const idx = state.pages.indexOf(page);
    locallyDeletedIds.add(page.id);
    state.pages.splice(idx, 1);
    state.activePageId = state.pages[Math.max(0, idx - 1)].id;
    saveState(true);
    renderAll();
    showToast('Страница удалена', () => {
      locallyDeletedIds.delete(page.id);
      state.pages.splice(idx, 0, page);
      state.activeView = 'page';
      state.activePageId = page.id;
      saveState(true);
      renderAll();
    });
  }

  // --- Kanban ---
  function addKanbanTask(column = 'todo') {
    const task = { id: uid('t'), column, title: '', note: '' };
    state.kanban.unshift(task);
    saveState(true);
    renderSidebar();
    renderKanban();
    document.querySelector(`[data-task-id="${task.id}"]`)?.focus();
  }

  function renderKanban() {
    const grid = document.getElementById('kanbanColumns');
    grid.innerHTML = '';

    KANBAN_COLS.forEach(col => {
      const tasks = state.kanban.filter(t => t.column === col.id);

      const colEl = document.createElement('div');
      colEl.className = 'kanban-col';
      colEl.addEventListener('dragover', (e) => { e.preventDefault(); colEl.classList.add('drop'); });
      colEl.addEventListener('dragleave', (e) => { if (!colEl.contains(e.relatedTarget)) colEl.classList.remove('drop'); });
      colEl.addEventListener('drop', (e) => {
        e.preventDefault();
        const t = state.kanban.find(x => x.id === e.dataTransfer.getData('text/plain'));
        if (t && t.column !== col.id) { t.column = col.id; saveState(true); }
        renderKanban();
      });

      const head = document.createElement('div');
      head.className = 'kanban-col-head';
      head.innerHTML = `
        <div class="kanban-col-title">
          <span class="nav-dot ${col.dot}"></span>
          <span>${col.title}</span>
          <span class="nav-count">${tasks.length}</span>
        </div>
      `;

      const quickAdd = document.createElement('button');
      quickAdd.className = 'mini-btn';
      quickAdd.innerHTML = ICONS.plus;
      quickAdd.title = `Добавить в «${col.title}»`;
      quickAdd.addEventListener('click', () => addKanbanTask(col.id));
      head.appendChild(quickAdd);
      colEl.appendChild(head);

      const cards = document.createElement('div');
      cards.className = 'kanban-cards';

      tasks.forEach(task => {
        const card = document.createElement('div');
        card.className = 'k-card';
        const grip = document.createElement('span');
        grip.className = 'k-grip';
        grip.title = 'Перетащить в другую колонку';
        grip.textContent = '⋮⋮';
        grip.addEventListener('mousedown', () => { card.draggable = true; });
        card.addEventListener('dragstart', (e) => {
          e.dataTransfer.setData('text/plain', task.id);
          e.dataTransfer.effectAllowed = 'move';
          card.classList.add('dragging');
        });
        card.addEventListener('dragend', () => { card.draggable = false; card.classList.remove('dragging'); });

        const titleIn = document.createElement('input');
        titleIn.type = 'text';
        titleIn.className = 'k-title';
        titleIn.dataset.taskId = task.id;
        titleIn.value = task.title || '';
        titleIn.placeholder = 'Название задачи';
        titleIn.addEventListener('input', (e) => {
          task.title = e.target.value;
          saveState();
        });

        const noteIn = document.createElement('textarea');
        noteIn.className = 'k-note';
        noteIn.rows = 1;
        noteIn.value = task.note || '';
        noteIn.placeholder = 'Короткое описание...';
        noteIn.addEventListener('input', (e) => {
          task.note = e.target.value;
          autoResize(noteIn);
          saveState();
        });
        requestAnimationFrame(() => autoResize(noteIn));

        const foot = document.createElement('div');
        foot.className = 'k-foot';

        const sel = document.createElement('select');
        sel.className = 'k-select';
        KANBAN_COLS.forEach(c => {
          const opt = document.createElement('option');
          opt.value = c.id;
          opt.textContent = c.title;
          if (c.id === task.column) opt.selected = true;
          sel.appendChild(opt);
        });
        sel.addEventListener('change', () => {
          task.column = sel.value;
          saveState(true);
          renderKanban();
        });

        const delBtn = document.createElement('button');
        delBtn.className = 'mini-btn danger';
        delBtn.innerHTML = ICONS.x;
        delBtn.title = 'Удалить';
        delBtn.addEventListener('click', () => {
          const pos = state.kanban.indexOf(task);
          state.kanban.splice(pos, 1);
          saveState(true);
          renderSidebar();
          renderKanban();
          showToast('Задача удалена', () => {
            state.kanban.splice(pos, 0, task);
            saveState(true);
            renderSidebar();
            renderKanban();
          });
        });

        foot.append(grip, sel, delBtn);
        card.append(titleIn, noteIn, foot);
        cards.appendChild(card);
      });

      colEl.appendChild(cards);
      grid.appendChild(colEl);
    });
  }

  // --- Export / Import ---
  function exportJson() {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    const safe = (state.projectTitle || 'gamedoc').replace(/[^\wа-яА-Я0-9-]+/g, '_');
    a.href = url;
    a.download = `${safe}_backup.json`;
    a.click();
    URL.revokeObjectURL(url);
    showToast('Резервная копия сохранена');
  }

  function importJson(file) {
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(reader.result);
        if (!parsed || !Array.isArray(parsed.pages)) throw new Error();
        state = normalizeState(parsed);
        saveState(true);
        renderAll();
        showToast('Проект загружен');
      } catch (_) {
        showToast('Неверный формат JSON-файла');
      }
    };
    reader.readAsText(file);
  }

  function copyMarkdown() {
    const page = getActivePage();
    if (!page) return;
    const out = [`# ${page.title || 'Без названия'}`];
    if (page.summary) out.push(`\n> ${page.summary}`);
    (page.blocks || []).forEach(b => {
      out.push(`\n## ${b.title || b.type}`);
      if (b.type === 'text') out.push(b.content || '');
      else if (b.type === 'callout') out.push((b.content || '').split('\n').map(l => `> ${l}`).join('\n'));
      else if (b.type === 'code') out.push('```lua\n' + (b.content || '') + '\n```');
      else if (b.type === 'checklist') (b.items || []).forEach(i => out.push(`- [${i.done ? 'x' : ' '}] ${i.text}`));
      else if (b.type === 'logic') {
        const nodeMap = new Map((b.nodes || []).map(n => [n.id, n]));
        (b.edges || []).forEach(e => {
          const from = nodeMap.get(e.from);
          const to = nodeMap.get(e.to);
          if (from && to) {
            const lbl = e.label ? ` —(${e.label})→ ` : ' → ';
            out.push(`- [${from.num || ''}] ${from.text}${lbl}[${to.num || ''}] ${to.text}`);
          }
        });
      }
      else if (b.type === 'table') {
        (b.notes || []).forEach(n => out.push(n.content || ''));
        const h = b.headers || [];
        out.push(`| ${h.join(' | ')} |`);
        out.push(`| ${h.map(() => '---').join(' | ')} |`);
        (b.rows || []).forEach(r => out.push(`| ${h.map((_, i) => r[i] || '').join(' | ')} |`));
      }
    });
    navigator.clipboard.writeText(out.join('\n')).then(
      () => showToast('Markdown скопирован'),
      () => showToast('Не удалось скопировать')
    );
  }

  // --- Theme ---
  function applyTheme(theme) {
    document.documentElement.setAttribute('data-theme', theme);
    document.getElementById('themeToggleBtn').innerHTML = theme === 'dark' ? ICONS.sun : ICONS.moon;
  }

  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY) || 'dark';
    applyTheme(saved);
  }

  function toggleTheme() {
    const next = (document.documentElement.getAttribute('data-theme') || 'dark') === 'dark' ? 'light' : 'dark';
    localStorage.setItem(THEME_KEY, next);
    applyTheme(next);
  }

  function closeMobileSidebar() {
    document.getElementById('sidebar').classList.remove('open');
  }

  // --- Events ---
  function bindEvents() {
    window.addEventListener('resize', () => document.querySelectorAll('.cell-input').forEach(autoResize));
    const flush = () => {
      if (!hasUnsaved) return;
      try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (_) {}
      if (serverOn && canEdit) {
        navigator.sendBeacon('/api/project', new Blob([JSON.stringify(state)], { type: 'application/json' }));
        hasUnsaved = false;
      }
    };
    window.addEventListener('pagehide', flush);
    document.addEventListener('visibilitychange', () => { if (document.hidden) flush(); });
    document.getElementById('backdrop').addEventListener('click', closeMobileSidebar);
    document.addEventListener('keydown', (e) => {
      if (!canEdit && ['Enter', 'Backspace', 'Delete', 'Tab'].includes(e.key) &&
          /^(INPUT|TEXTAREA)$/.test(e.target.tagName) &&
          !['searchInput', 'editPassword'].includes(e.target.id)) e.stopImmediatePropagation();
    }, true);
    new MutationObserver(applyReadonly).observe(document.body, { childList: true, subtree: true });
    document.getElementById('searchInput').addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { e.target.value = ''; searchQuery = ''; renderSidebar(); e.target.blur(); }
    });

    document.getElementById('projectTitleInput').addEventListener('input', (e) => {
      state.projectTitle = e.target.value;
      renderBreadcrumbs();
      saveState();
    });

    const searchIn = document.getElementById('searchInput');
    searchIn.addEventListener('input', (e) => {
      searchQuery = e.target.value;
      renderSidebar();
    });

    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        searchIn.focus();
        searchIn.select();
      }
    });

    document.getElementById('kanbanNavBtn').addEventListener('click', () => {
      state.activeView = 'kanban';
      saveState(true);
      renderAll();
      closeMobileSidebar();
    });

    document.getElementById('addKanbanTaskBtn').addEventListener('click', () => addKanbanTask('todo'));

    document.getElementById('pageTitleInput').addEventListener('input', (e) => {
      const page = getActivePage();
      if (!page) return;
      page.title = e.target.value;
      renderSidebar();
      renderBreadcrumbs();
      saveState();
    });

    const summaryEl = document.getElementById('pageSummaryInput');
    summaryEl.addEventListener('input', (e) => {
      const page = getActivePage();
      if (!page) return;
      page.summary = e.target.value;
      autoResize(summaryEl);
      saveState();
    });

    document.getElementById('pageStatusSelect').addEventListener('change', (e) => {
      const page = getActivePage();
      if (!page) return;
      page.status = e.target.value;
      document.getElementById('pageStatusDot').className = `status-dot dot-${page.status}`;
      renderSidebar();
      saveState(true);
    });

    document.getElementById('deletePageBtn').addEventListener('click', deleteActivePage);

    document.getElementById('newTagInput').addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        e.preventDefault();
        const val = e.target.value.trim();
        const page = getActivePage();
        if (val && page) {
          if (!Array.isArray(page.tags)) page.tags = [];
          if (!page.tags.includes(val)) {
            page.tags.push(val);
            saveState(true);
            renderTags(page);
          }
          e.target.value = '';
        }
      }
    });

    document.querySelectorAll('[data-add-block]').forEach(btn => {
      btn.addEventListener('click', () => addBlock(btn.dataset.addBlock));
    });
    document.getElementById('pasteGraphBtn').addEventListener('click', () => openGraphImport());
    document.getElementById('graphImportCancel').addEventListener('click', () => {
      document.getElementById('graphImportDialog').close();
    });
    document.getElementById('graphImportSource').addEventListener('input', event => {
      event.target.removeAttribute('aria-invalid');
      document.getElementById('graphImportError').textContent = '';
    });

    document.getElementById('exportJsonBtn').addEventListener('click', exportJson);
    document.getElementById('importJsonBtn').addEventListener('click', () => {
      document.getElementById('importFileInput').click();
    });
    document.getElementById('importFileInput').addEventListener('change', (e) => {
      if (e.target.files?.[0]) {
        importJson(e.target.files[0]);
        e.target.value = '';
      }
    });

    document.getElementById('exportMdBtn').addEventListener('click', copyMarkdown);
    document.getElementById('themeToggleBtn').addEventListener('click', toggleTheme);

    document.getElementById('openSidebarBtn').addEventListener('click', () => {
      document.getElementById('sidebar').classList.add('open');
    });
    document.getElementById('closeSidebarBtn').addEventListener('click', closeMobileSidebar);
  }

  function renderAll() {
    renderSidebar();
    renderBreadcrumbs();
    renderMain();
  }

  initTheme();
  bindEvents();
  renderAll();
  initServer();
})();
