# -*- coding: utf-8 -*-
"""Создаёт docs/Проектная документация.docx по образцу файла из AyuGram Desktop."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = r'D:\need\projects\UTILS\Continuum\docs\Проектная документация.docx'
DIAG = r'D:\need\projects\UTILS\Continuum\docs\diagrams'
IMG_W = Cm(16.4)

doc = Document()

# ---- страница и поля как в эталоне ----
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(1.0)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)

# ---- базовый шрифт ----
normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(14)
rpr = normal.element.get_or_add_rPr()
rfonts = rpr.find(qn('w:rFonts'))
if rfonts is None:
    rfonts = OxmlElement('w:rFonts'); rpr.append(rfonts)
for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
    rfonts.set(qn(a), 'Times New Roman')
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)


def _set_run(run):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    rp = run._element.get_or_add_rPr()
    rf = rp.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rp.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:eastAsia', 'w:cs'):
        rf.set(qn(a), 'Times New Roman')


def add_para(text='', align=None, first_indent=None, bold=False, before=None, after=None, page_before=False, ls=1.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    if align is not None:
        p.alignment = align
    if first_indent is not None:
        pf.first_line_indent = first_indent
    if before is not None:
        pf.space_before = before
    if after is not None:
        pf.space_after = after
    if page_before:
        pf.page_break_before = True
    pf.line_spacing = ls
    if text:
        r = p.add_run(text)
        _set_run(r)
        r.bold = bold
    return p


def h1(text):
    return add_para(text, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, before=Pt(0), after=Pt(0), page_before=True)


def h2(text):
    return add_para(text, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, before=Pt(6), after=Pt(3))


def body(text):
    return add_para(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=Cm(1.25))


def picture(filename, caption, width=IMG_W):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run()
    r.add_picture(f'{DIAG}\\{filename}', width=width)
    cap = add_para(caption, align=WD_ALIGN_PARAGRAPH.CENTER, after=Pt(12), ls=1.0, before=Pt(6))
    return p, cap


# ---- КОЛОНТИТУЛ: номер страницы (кроме титульного листа) ----
sec.different_first_page_header_footer = True
footer = sec.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = fp.add_run()
fld1 = OxmlElement('w:fldChar'); fld1.set(qn('w:fldCharType'), 'begin')
instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve'); instr.text = ' PAGE '
fld2 = OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'), 'separate')
t = OxmlElement('w:t'); t.text = '2'
fld3 = OxmlElement('w:fldChar'); fld3.set(qn('w:fldCharType'), 'end')
run._r.append(fld1); run._r.append(instr); run._r.append(fld2); run._r.append(t); run._r.append(fld3)
run.font.name = 'Times New Roman'; run.font.size = Pt(12)

# =====================================================================
# ТИТУЛЬНЫЙ ЛИСТ
# =====================================================================
centre = WD_ALIGN_PARAGRAPH.CENTER
add_para('Федеральное государственное автономное образовательное учреждение высшего образования', align=centre)
add_para('«Новосибирский национальный исследовательский государственный университет»', align=centre)
add_para('Высший колледж информатики НГУ', align=centre)
add_para('', align=centre)
add_para('ПРОЕКТНАЯ ДОКУМЕНТАЦИЯ', align=centre)
add_para('', align=centre)
add_para('на программу «Continuum» - локальная система сохранения, анализа и восстановления рабочего контекста (WPF, C#, SQLite, Entity Framework Core)', align=centre)
add_para('', align=centre)
add_para('на курсовую работу по дисциплине «Разработка программных модулей»', align=centre)
for _ in range(5):
    add_para('', align=centre)
add_para('Разработчик: студент группы 2407г1 Ситниченко Максим Александрович', align=centre)
add_para('Руководитель: Банников Владислав Сергеевич', align=centre)
for _ in range(4):
    add_para('', align=centre)
add_para('г. Новосибирск', align=centre)
add_para('2026 г.', align=centre)

# =====================================================================
# 1. ВВЕДЕНИЕ
# =====================================================================
h1('1. Введение')
body('Тема разработки - «Разработка локальной системы сохранения, анализа и восстановления рабочего контекста пользователя», наименование программы - «Continuum». Разработка ведётся на основании технического задания, утверждённого 7 ноября 2026 г. Настоящая проектная документация определяет архитектуру приложения, состав классов, схему базы данных и схему навигации экранов.')

# =====================================================================
# 2. НАЗНАЧЕНИЕ И ОБЛАСТЬ ПРИМЕНЕНИЯ
# =====================================================================
h1('2. Назначение и область применения')
body('Приложение предназначено для автоматической фиксации рабочего контекста пользователя: активных окон и процессов, файловой активности по проектам, состояния git-репозиториев, открытых файлов и позиций в редакторе VS Code, терминалов (оболочка и текущий рабочий каталог) и вкладок браузера. На основе собранных фактов система ведёт хронологию сессии, снимает снапшоты, детерминированно отвечает на вопрос «где я остановился?» и строит план восстановления рабочего окружения (приложения, файлы, вкладки) с режимом dry-run. Область применения - персональный компьютер под управлением Windows 10 или Windows 11 (x64); работа полностью автономная, без подключения к сети; число пользователей - один.')

# =====================================================================
# 3. ТЕХНИЧЕСКИЕ ХАРАКТЕРИСТИКИ
# =====================================================================
h1('3. Технические характеристики')

h2('3.1 Архитектура приложения')
body('Приложение построено по архитектуре MVVM с выделенным слоем доступа к данным и разделено на две сборки. Continuum.Core (net8.0) содержит доменные модели: Session (сессия), Event (событие хронологии), FileActivity (активность файла), Project, ApplicationInfo, Snapshot с дочерними наборами GitState, TerminalState, OpenFile и BrowserTab, RestorePlan с шагами RestoreStep, AppSettings, StoppedVerdict, а также перечисления и интерфейсы (IRepository, IObservationSource, IGitClient, IPrivacyFilter, ISanitizer, IOpenFilesProvider, ITerminalsProvider, IBrowserTabsProvider и другие). Ядро не зависит от WinAPI, WPF и Entity Framework Core - это проверяется архитектурным тестом.')
body('Слой ViewModel (Continuum.Presentation) включает MainViewModel (сводка последней сессии, вердикт, кнопки), TimelineViewModel (хронология), RestorePlanViewModel (шаги плана и команды построения, dry-run и выполнения), SettingsViewModel (настройки), общие ViewModelBase и RelayCommand. Слой View состоит из главного окна MainWindow, окна настроек SettingsWindow и значка в области уведомлений TrayIcon. Слой сервисов объединяет ObservationPipeline (конвейер наблюдений: фильтр, санитизация, запись), Snapshotter (снапшоты по таймеру и на границах сессии), StoppedEngine (вердикт), RestorePlanComposer (сбор хостов и адресов), RestoreService (выполнение плана), SettingsService, RetentionService и DataWipeService. Коллекторы и адаптеры WindowMonitor, FileActivityWatcher, RecentFilesMonitor, ProjectGitMonitor, VSCodeAdapter, TerminalCollector и ChromeTabCollector реализуют интерфейсы IObservationSource, IOpenFilesProvider, ITerminalsProvider и IBrowserTabsProvider. Слой данных (Continuum.Infrastructure.Database) включает контекст ContinuumDbContext (Entity Framework Core 8), репозиторий SqliteRepository и миграции EF Core; база данных - SQLite.')
body('View не обращается к сервисам и контексту базы данных напрямую: взаимодействие выполняется через команды и привязки данных вью-моделей. Композиция зависимостей сосредоточена в CompositionRoot (Microsoft.Extensions.DependencyInjection). Каждое наблюдение до записи проходит privacy-конвейер: фильтр по исключениям, санитизация секретов, запись. Исключения из настроек применяются без перезапуска: ExclusionSet.Apply пересобирает неизменяемый снимок состояния, а порог простоя берётся из настроек через IIdleThresholdProvider. При отсутствии git, редактора или браузера система деградирует честно: источник помечается недоступным (available = 0, url_available = 0).')

h2('3.2 Диаграмма классов')
body('Состав классов приложения и связи между ними приведены на рисунке 1.')
picture('risunok-1-klassy.png', 'Рисунок 1 - Диаграмма классов')
body('MainViewModel получает вердикт от StoppedEngine (он читает IRepository и состояние репозитория через IGitClient), хранит TimelineViewModel и RestorePlanViewModel и предоставляет команды RefreshCommand и OpenSettingsCommand. RestorePlanViewModel через RestorePlanComposer собирает хосты и адреса из фактов сессии и через RestoreService строит и выполняет план (IRepository, IApplicationResolver, IProcessLauncher, IRunningProcessCheck). SettingsViewModel работает с SettingsService и координатором обслуживания данных IDataWipeCoordinator. Наблюдения от коллекторов через интерфейс IObservationSource попадают в ObservationPipeline, который применяет IPrivacyFilter и ISanitizer и пишет в IRepository; Snapshotter опрашивает провайдеры IOpenFilesProvider, ITerminalsProvider, IBrowserTabsProvider и IGitClient. SqliteRepository реализует IRepository поверх ContinuumDbContext (EF Core). ExclusionSet, PrivacyFilter и SecretSanitizer обеспечивают приватность. Коллекторы и адаптеры показаны в нижней части схемы.')

h2('3.3 ER-диаграмма базы данных')
body('База данных SQLite содержит тринадцать таблиц, а также служебную таблицу журнала миграций __EFMigrationsHistory. sessions - рабочие сессии (идентификатор, начало, конец, статус, причина завершения, порог простоя). events - хронология: ссылка на сессию, время, вид события, приложение, проект, заголовок, путь, URL, метаданные. file_activity - активность файлов: сессия, время, проект, путь, вид изменения, источник (git, watcher, recent, vs_code_history). projects - проекты (корень git уникален). applications - справочник приложений (уникальна пара имя и путь). snapshots - точки состояния (сессия, время, причина, версия схемы summary_json). Таблицы git_state, terminals, open_files и browser_tabs - дочерние наборы снапшота. restore_plans и restore_steps - планы восстановления и их шаги. settings - настройки «ключ - значение». Один ко многим: сессия содержит события, активность и снапшоты; снапшот содержит наборы git_state, terminals, open_files, browser_tabs, планы восстановления; план содержит шаги; проекты и приложения связаны с событиями и наборами снапшота по внешним ключам. ER-диаграмма приведена на рисунке 2.')
picture('risunok-2-er.png', 'Рисунок 2 - ER-диаграмма базы данных')
body('Схема базы данных создаётся миграциями Entity Framework Core (миграция 20261115123052_InitialCreate; журнал применённых миграций хранится в __EFMigrationsHistory). Соединение с SQLite настраивается фабрикой SqliteConnectionFactory: журнальный режим WAL, включённые внешние ключи, synchronous = NORMAL. Снапшот и план со всеми дочерними наборами записываются одной транзакцией.')

h2('3.4 Схема навигации экранов')
body('Приложение содержит два окна: главное окно MainWindow и окно настроек SettingsWindow, а также значок в области уведомлений TrayIcon. Главное окно - единственная точка входа: в нём расположены сводка последней сессии, вердикт «где я остановился?», хронология, план восстановления и кнопки действий (Обновить, Построить план, Dry-run, Восстановить, Настройки). Окно настроек открывается кнопкой «Настройки» или пунктом «Настройки...» меню трея; оно немодальное, с владельцем MainWindow, и его закрытие не завершает программу. Кнопка «Удалить все данные» открывает диалог подтверждения; после «Да» база стирается и создаётся заново, а главное окно обновляется (событие DataWiped). Кнопка закрытия главного окна (крестик) скрывает окно в область уведомлений; полное завершение приложения - только пункт «Выход» меню трея. Схема навигации приведена на рисунке 3.')
picture('risunok-3-navigatsiya.png', 'Рисунок 3 - Схема навигации экранов')

h2('3.5 Структура проекта')
body('Проект организован по папкам. src/Continuum.Core - Abstractions (интерфейсы и типы наблюдений), Domain (доменные модели и перечисления), Interfaces (IRepository), Time (IClock); пространство имён Continuum.Core.*. src/Continuum.App - Collectors (WindowMonitor, FileActivityWatcher, RecentFilesMonitor, ProjectGitMonitor, TerminalCollector, ChromeTabCollector), Adapters/VSCode (VSCodeAdapter), Infrastructure/Database (ContinuumDbContext, SqliteRepository, миграции EF Core), Infrastructure/Privacy (ExclusionSet, PrivacyFilter, SecretSanitizer), Restore (RestorePlanComposer, RestoreService), Snapshots (Snapshotter), Runtime (SessionRuntime, SessionSupervisor), Presentation (MainViewModel, TimelineViewModel, RestorePlanViewModel, SettingsViewModel), Settings (SettingsService), Maintenance (RetentionService, DataWipeService, MaintenanceCoordinator), Tray (TrayIcon), Demo (DemoSeeder), Composition (CompositionRoot). tests/Continuum.Tests - автотесты xunit (331 тест). docs - спецификации, журнал разработки, техническое задание, пояснительная записка.')

# =====================================================================
# 4. РЕЗУЛЬТАТЫ ПРОВЕРКИ
# =====================================================================
h1('4. Результаты проверки')
body('Проверке подлежат контрольные сценарии, определённые разделом 8 технического задания:')
scenarios = [
    '1) первый запуск на чистом профиле - применяются миграции EF Core, создаётся база continuum.db, открывается сессия; повторный запуск закрывает висячие сессии временем последнего события (crash-recovery) - выполнено;',
    '2) работа в наблюдаемом проекте: создание и изменение файлов, коммит, переключение ветки - события хронологии и строки file_activity записываются, вердикт меняется с «возможно, не завершена» на «завершена» - выполнено;',
    '3) простой больше порога (15 минут по умолчанию) - сессия закрывается с причиной idle, возврат ввода открывает новую; сон и пробуждение фиксируются событиями без разрыва сессии - выполнено;',
    '4) снапшот по таймеру (5 минут) и при выходе: git_state, open_files, terminals, browser_tabs, summary_json; в проекте без git - available = 0 без исключений - выполнено;',
    '5) демонстрационный режим --demo на чистом профиле: отдельная база continuum.demo.db, 45 событий, 20 строк активности, снапшот с двумя open_files; план из трёх шагов, dry-run ничего не запускает, восстановление открывает файлы; повторный запуск идемпотентен - выполнено;',
    '6) приватность: исключение приложения, каталога и правило «не записывать никогда» действуют сразу без перезапуска; вкладка с запрещённым хостом не пишется, URL санитизируется; «Удалить все данные» стирает базу вместе с -wal и -shm и создаёт её заново - выполнено;',
    '7) срок хранения: сессия старше заданного срока удаляется вместе с дочерними данными, свежая остаётся; 0 - бессрочное хранение - выполнено;',
    '8) адаптер VS Code: на синтетическом корне - событие сохранения и open_files с номером строки 42, кириллица в URI; на машине без редактора включается без изменений кода - выполнено тестами и живым прогоном через фейковый корень;',
    '9) терминалы и браузер: реальная сессия Windows Terminal даёт строки с точным рабочим каталогом (source = peb); реальное окно Chrome с локальной HTTP-страницей даёт URL (source = uia, url_available = 1); без разрешения UIA остаётся только заголовок - выполнено (живой прогон);',
    '10) переносимость и ресурсы: самодостаточная публикация (265 файлов) запускается без установленного .NET; замеры - 0,70 процента одного ядра (пик 1,56 процента), приватная память 100 МБ - выполнено.',
]
for s in scenarios:
    body(s)

body('Все контрольные сценарии пройдены. Сборка решения: 0 ошибок и 0 предупреждений; автоматических тестов - 331, все зелёные. Известные ограничения: URL вкладки браузера - best-effort (при недоступности UIA в строке остаётся только заголовок, url_available = 0); Brave не входит в список поддерживаемых браузеров (Chrome, Edge, Firefox); позиции окон пиксель-в-пиксель не восстанавливаются; справочник приложений без коалесценции при разных путях к исполняемому файлу; события активности терминала (terminal_activity) не формируются; VS Code на машине разработки не установлен - адаптер проверен автотестами на синтетическом корне и живым прогоном через фейковый корневой каталог.')

# =====================================================================
# 5. ИСТОЧНИКИ
# =====================================================================
h1('5. Источники, использованные при разработке')
body('Документация Microsoft Learn по WPF, .NET 8, Entity Framework Core и SQLite; пакеты Microsoft.EntityFrameworkCore.Sqlite 8.0.34, Microsoft.EntityFrameworkCore.Design 8.0.34, Microsoft.Data.Sqlite 8.0.34, Microsoft.Extensions.DependencyInjection 8.0.1, Microsoft.Extensions.Logging.Debug 8.0.1; библиотека тестирования xunit 2.9.3; WinAPI (Toolhelp32, GetLastInputInfo, GetForegroundWindow, NtQueryInformationProcess); System.Windows.Automation (UI Automation); IShellLink; спецификации проекта docs/specs (privacy-pipeline.md, data-sources.md), readme.md и журнал разработки docs/ai-log/.')

doc.save(OUT)
print('saved', OUT)
print('paragraphs:', len(doc.paragraphs), 'tables:', len(doc.tables), 'images:', len(doc.inline_shapes))
