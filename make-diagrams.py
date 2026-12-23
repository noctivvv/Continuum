# -*- coding: utf-8 -*-
"""Диаграммы для проектной документации Continuum (PIL)."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r'D:\need\projects\UTILS\Continuum\docs\diagrams'
os.makedirs(OUT, exist_ok=True)

FONT_REG = r'C:\Windows\Fonts\segoeui.ttf'
FONT_BOLD = r'C:\Windows\Fonts\segoeuib.ttf'
FONT_MONO = r'C:\Windows\Fonts\consola.ttf'

BORDER = (55, 55, 55)
HEADER_FILL = (221, 230, 244)
BODY_FILL = (255, 255, 255)
TEXT = (20, 20, 20)
MUTED = (90, 90, 90)
LINE = (90, 90, 90)


def f(path, size):
    return ImageFont.truetype(path, size)


class Canvas:
    def __init__(self, w, h, bg=(255, 255, 255)):
        self.w = w
        self.h = h
        self.img = Image.new('RGB', (w, h), bg)
        self.d = ImageDraw.Draw(self.img)

    def text_center(self, xy, text, font, fill=TEXT):
        x, y = xy
        box = self.d.textbbox((0, 0), text, font=font)
        tw = box[2] - box[0]
        self.d.text((x - tw // 2, y), text, font=font, fill=fill)

    def box(self, x, y, w, title, lines, header=34, line_h=20, fs=17, title_fs=20, fill=BODY_FILL, header_fill=HEADER_FILL, border=BORDER):
        f_title = f(FONT_BOLD, title_fs)
        f_body = f(FONT_MONO, fs)
        body_lines = list(lines)
        # авто-высота: header + n*line_h + поля
        h = header + len(body_lines) * line_h + 10
        self.d.rectangle([x, y, x + w, y + h], fill=fill, outline=border, width=2)
        self.d.rectangle([x, y, x + w, y + header], fill=header_fill, outline=border, width=2)
        self.text_center((x + w // 2, y + (header - title_fs) // 2 - 1), title, f_title)
        for i, ln in enumerate(body_lines):
            self.d.text((x + 10, y + header + 5 + i * line_h), ln, font=f_body, fill=TEXT)
        return (x, y, w, h)

    def label(self, xy, text, fs=15, fill=MUTED, anchor='la'):
        self.d.text(xy, text, font=f(FONT_REG, fs), fill=fill, anchor=anchor)

    def arrow(self, pts, label=None, label_xy=None, width=2, color=LINE, both=False):
        # ломаная; стрелка в конце
        for i in range(len(pts) - 1):
            self.d.line([pts[i], pts[i + 1]], fill=color, width=width)
        # наконечник в последней точке, направление от предпоследней
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        self._head(x1, y1, x2, y2, color)
        if both:
            self._head(x2, y2, x1, y1, color)
        if label and label_xy:
            self.label(label_xy, label, fs=15, fill=MUTED)

    def _head(self, x1, y1, x2, y2, color=LINE):
        import math
        ang = math.atan2(y2 - y1, x2 - x1)
        L = 11
        a = 0.42
        p1 = (x2 - L * math.cos(ang - a), y2 - L * math.sin(ang - a))
        p2 = (x2 - L * math.cos(ang + a), y2 - L * math.sin(ang + a))
        self.d.polygon([(x2, y2), p1, p2], fill=color)

    def save(self, name):
        p = os.path.join(OUT, name)
        self.img.save(p, dpi=(300, 300))
        print('saved', p, self.img.size)



# -*- coding: utf-8 -*-
# =====================================================================
# РИСУНОК 1. ДИАГРАММА КЛАССОВ (v2 - чище, с проверкой ширины текста)
# =====================================================================
_orig_box = Canvas.box

def _box_checked(self, x, y, w, title, lines, **kw):
    fs = kw.get('fs', 17)
    for ln in lines:
        tw = self.d.textlength(ln, font=f(FONT_MONO, fs))
        if tw > w - 16:
            print('OVERFLOW BOX:', title, '|', ln, '|', int(tw), '>', w - 16)
    return _orig_box(self, x, y, w, title, lines, **kw)

Canvas.box = _box_checked

W, H = 2600, 1500
c = Canvas(W, H)

c.label((20, 10), 'ВИД (WPF)', 22, (90, 90, 90))
c.label((540, 10), 'МОДЕЛИ ПРЕДСТАВЛЕНИЯ (MVVM)', 22, (90, 90, 90))
c.label((1280, 10), 'СЕРВИСЫ', 22, (90, 90, 90))
c.label((1980, 10), 'ДАННЫЕ, ПРИВАТНОСТЬ, ПРОЧЕЕ', 22, (90, 90, 90))

# --- колонка 1: вид ---
x1, w1 = 20, 400
mw = c.box(x1, 55, w1, 'MainWindow : Window', [
    '- viewModel : MainViewModel',
    '- settingsFactory : Func<SettingsWindow>',
    '+ ShowFromTray() : void',
    '+ OpenSettings() : void',
    '- OnClosing(e) : void',
], fs=16)
sw = c.box(x1, 55 + mw[3] + 42, w1, 'SettingsWindow : Window', [
    '- viewModel : SettingsViewModel',
    '+ DataWiped : event',
    '- OnClose() : void',
], fs=16)
tr = c.box(x1, 55 + mw[3] + 42 + sw[3] + 42, w1, 'TrayIcon', [
    '+ OpenRequested / SettingsRequested : event',
    '+ ExitRequested : event',
    '+ Dispose() : void',
], fs=15)
vm = c.box(x1, 55 + mw[3] + 42 + sw[3] + 42 + tr[3] + 42, w1, 'ViewModelBase / RelayCommand', [
    '+ PropertyChanged : event',
    '+ SetField(ref field, value) : bool',
    '+ Execute(object?) : void',
    '+ CanExecute(object?) : bool',
    '+ RaiseCanExecuteChanged() : void',
], fs=16)

# --- колонка 2: модели представления ---
x2, w2 = 540, 620
mv = c.box(x2, 55, w2, 'MainViewModel : ViewModelBase', [
    '- _repository : IRepository',
    '- _stopped : StoppedEngine',
    '+ Timeline : TimelineViewModel',
    '+ RestorePlan : RestorePlanViewModel',
    '+ SessionSummaryText / VerdictText : string',
    '+ ProjectText / GitText / LastFileText : string?',
    '+ RefreshCommand : RelayCommand',
    '+ OpenSettingsCommand : RelayCommand',
    '+ SettingsRequested : event',
    '+ RefreshAsync() : Task',
], fs=16)
tl = c.box(x2, 345, w2, 'TimelineViewModel : ViewModelBase', [
    '+ Events : ObservableCollection<string>',
    '+ SummaryText : string',
    '+ LoadAsync() : Task',
], fs=16)
rp = c.box(x2, 473, w2, 'RestorePlanViewModel : ViewModelBase', [
    '+ Steps : ObservableCollection<RestoreStepViewModel>',
    '+ PlanSummary : string',
    '+ BuildCommand / DryRunCommand / ExecuteCommand',
    '- _repository : IRepository',
    '- _restoreService : RestoreService',
    '- _composer : RestorePlanComposer',
    '+ ComposeAndBuildAsync() : Task<RestorePlan>',
    '+ RunPlanAsync(dryRun) : Task',
], fs=16)
sv = c.box(x2, 699, w2, 'SettingsViewModel : ViewModelBase', [
    '+ Applications / Directories : ObservableCollection<string>',
    '+ NeverRules : ObservableCollection<NeverRuleItem>',
    '+ RetentionDays / IdleThresholdMinutes : int',
    '+ SaveCommand / DeleteAllDataCommand : RelayCommand',
    '+ DataWiped : event',
    '- _settings : SettingsService',
    '- _maintenance : IDataWipeCoordinator',
    '+ LoadAsync() : Task',
    '+ SaveAsync() : Task',
    '+ DeleteAllDataAsync() : Task',
], fs=16)

# --- колонка 3: сервисы ---
x3, w3 = 1280, 620
se = c.box(x3, 55, w3, 'StoppedEngine', [
    '+ EvaluateAsync(sessionId?) : StoppedVerdict',
    '- _repository : IRepository',
    '- _git : IGitClient',
], fs=16)
op = c.box(x3, 185, w3, 'ObservationPipeline', [
    '+ Attach(source) : void',
    '+ DetachAll() : void',
    '- _privacy : IPrivacyFilter',
    '- _sanitizer : ISanitizer',
    '- _repository : IRepository',
    '- _registry : IProjectRegistry',
], fs=16)
sn = c.box(x3, 373, w3, 'Snapshotter : ISnapshotter', [
    '+ Start() / + Stop() : void',
    '+ SaveSnapshotAsync(reason) : Task<long>',
    '- _openFiles : IOpenFilesProvider',
    '- _terminals : ITerminalsProvider',
    '- _browserTabs : IBrowserTabsProvider',
    '- _git : IGitClient',
], fs=16)
rc = c.box(x3, 559, w3, 'RestorePlanComposer', [
    '+ ComposeAsync(sessionId) : ComposedPlanInputs',
    '- _repository : IRepository',
    '- _resolver : IApplicationResolver',
], fs=16)
rs = c.box(x3, 685, w3, 'RestoreService', [
    '+ BuildPlanAsync(sessionId?, hosts?, covered?, urls?)',
    '+ ExecutePlanAsync(plan, dryRun) : Task<RestorePlan>',
    '- _resolver : IApplicationResolver',
    '- _launcher : IProcessLauncher',
    '- _runningCheck : IRunningProcessCheck',
], fs=16)
ss = c.box(x3, 841, w3, 'SettingsService : IIdleThresholdProvider', [
    '+ LoadAsync() : Task<AppSettings>',
    '+ SaveAsync(settings) : Task',
    '+ Settings : AppSettings',
    '+ Changed : event',
    '+ Current : TimeSpan',
], fs=16)
rt = c.box(x3, 997, w3, 'RetentionService / DataWipeService', [
    '+ RunOnceAsync() : Task<int>',
    '+ WipeAsync() : Task<IReadOnlyList<string>>',
    '+ Start() / + Stop() : void',
    '- _repository : IRepository',
    '- _connections : SqliteConnectionFactory',
], fs=16)

# --- колонка 4: данные ---
x4, w4 = 1980, 600
ir = c.box(x4, 55, w4, 'IRepository : интерфейс', [
    '+ CreateSessionAsync / EndSessionAsync',
    '+ AppendEventAsync / GetSessionEventsAsync',
    '+ AppendFileActivityAsync / GetSessionFileActivityAsync',
    '+ UpsertProjectAsync / UpsertApplicationAsync',
    '+ GetApplicationAsync / GetProjectAsync',
    '+ SaveSnapshotAsync / GetLastSnapshotAsync',
    '+ GetSnapshotOpenFilesAsync / GetSnapshotBrowserTabsAsync',
    '+ CreateRestorePlanAsync / GetLastRestorePlanAsync',
    '+ SetRestorePlanStatusAsync / SetRestoreStepResultAsync',
    '+ DeleteSessionsOlderThanAsync',
    '+ GetSettingAsync / SetSettingAsync',
], fs=16)
sq = c.box(x4, 345, w4, 'SqliteRepository : IRepository', [
    '- _connections : SqliteConnectionFactory',
    '- _clock : IClock',
    '+ (реализация всех методов IRepository)',
], fs=16)
db = c.box(x4, 473, w4, 'ContinuumDbContext : DbContext', [
    '+ Sessions : DbSet<SessionRow>',
    '+ Events : DbSet<EventRow>',
    '+ FileActivity : DbSet<FileActivityRow>',
    '+ Snapshots / GitStates / Terminals / OpenFiles',
    '+ BrowserTabs / RestorePlans / RestoreSteps / Settings',
    '+ OnModelCreating(modelBuilder) : void',
], fs=16)
ex = c.box(x4, 659, w4, 'ExclusionSet : IExclusionSet', [
    '+ Apply(settings) : void',
    '+ IsApplicationExcluded(name, exePath) : bool',
    '+ IsDirectoryExcluded(path) : bool',
    '+ IsNeverRecorded(observable) : bool',
    '- _current : State (volatile)',
], fs=16)
pf = c.box(x4, 825, w4, 'PrivacyFilter / SecretSanitizer', [
    'PrivacyFilter.Allow(observable) : bool',
    'SecretSanitizer.Sanitize(value, kind) : string',
    'ISanitizer, IPrivacyFilter, IExclusionSet',
], fs=16)
cf = c.box(x4, 951, w4, 'SqliteConnectionFactory / DatabaseInitializer', [
    '+ OpenConnection() : SqliteConnection',
    '+ Initialize() : void (миграции EF Core)',
], fs=16)

# --- коллекторы/адаптеры (нижняя полоса) ---
cy = 1175
c.label((20, cy), 'КОЛЛЕКТОРЫ И АДАПТЕРЫ (реализуют интерфейсы Core)', 22, (90, 90, 90))
cw = 410
gapx = 20
yy = cy + 40
cols = ['WindowMonitor', 'FileActivityWatcher', 'RecentFilesMonitor', 'ProjectGitMonitor', 'VSCodeAdapter', 'TerminalCollector']
cols_lines = [
    ['IObservationSource', '+ Start() / Stop()'],
    ['IObservationSource', '+ Start() / Stop()'],
    ['IObservationSource', '+ Start() / Stop()'],
    ['IObservationSource', '+ Start() / Stop()'],
    ['IObservationSource', 'IOpenFilesProvider'],
    ['ITerminalsProvider', 'PEB: NtQueryInformationProcess'],
]
coll_boxes = []
for i in range(6):
    coll_boxes.append(c.box(20 + i * (cw + gapx), yy, cw, cols[i], cols_lines[i], fs=14, title_fs=18))
yy2 = yy + 92
cols2 = ['ChromeTabCollector', 'GitClient : IGitClient', 'SessionSupervisor / SessionRuntime', 'ProjectRegistry / ProjectResolver', 'DemoSeeder', 'MaintenanceCoordinator']
lines2 = [
    ['IBrowserTabsProvider', 'UIA: title, URL best-effort'],
    ['git.exe: только чтение', '+ GetStateAsync(root) : GitStateInfo'],
    ['IObservationSource', 'сессии, простой, sleep/wake'],
    ['IProjectRegistry', 'IProjectResolver'],
    ['--demo: 45 событий', 'demo_seeded = 1'],
    ['IDataWipeCoordinator', '+ WipeAllDataAsync() : Task'],
]
for i in range(6):
    coll_boxes.append(c.box(20 + i * (cw + gapx), yy2, cw, cols2[i], lines2[i], fs=14, title_fs=16))

# --- стрелки ---
c.arrow([(x1 + w1, mw[1] + 60), (x2, mw[1] + 60)])                 # MainWindow -> MainViewModel (DataContext)
c.arrow([(x1 + w1 // 2, tr[1]), (x1 + w1 // 2, mw[1] + mw[3] + 3)])  # TrayIcon -> MainWindow
c.arrow([(x1 + w1 // 2 + 60, mw[1] + mw[3]), (x1 + w1 // 2 + 60, sw[1])])  # MainWindow -> SettingsWindow
c.arrow([(x1 + w1, sw[1] + 40), (x2, sv[1] + 100)])               # SettingsWindow -> SettingsViewModel
c.arrow([(x2 + w2, mv[1] + 50), (x3, se[1] + 44)])                 # MainViewModel -> StoppedEngine
c.arrow([(x2 + w2, rp[1] + 40), (x3, rc[1] + 44)])                 # RestorePlanVM -> Composer
c.arrow([(x2 + w2, rp[1] + 120), (x3, rs[1] + 44)])                # RestorePlanVM -> RestoreService
c.arrow([(x2 + w2, sv[1] + 80), (x3, ss[1] + 44)])                 # SettingsVM -> SettingsService
c.arrow([(x3 + w3, se[1] + 40), (x4, ir[1] + 40)])                 # StoppedEngine -> IRepository
c.arrow([(x3 + w3, op[1] + 70), (x4, ir[1] + 150)])                # ObservationPipeline -> IRepository
c.arrow([(x3 + w3, sn[1] + 70), (x4, ir[1] + 200)])                # Snapshotter -> IRepository
c.arrow([(x3 + w3, ss[1] + 60), (x4, ex[1] + 60)])                 # SettingsService -> ExclusionSet
c.arrow([(x4 + w4 // 2 - 80, sq[1]), (x4 + w4 // 2 - 80, ir[1] + ir[3] + 3)])  # SqliteRepository -> IRepository
c.arrow([(x4 + w4 // 2 + 80, sq[1] + sq[3]), (x4 + w4 // 2 + 80, db[1])])    # SqliteRepository -> DbContext
c.arrow([(x3 + w3 // 2, rt[1]), (x3 + w3 // 2, ss[1] + ss[3] + 3)])            # RetentionService -> SettingsService
# события от коллекторов -> ObservationPipeline (в обход колонок по свободной полосе)
c.arrow([(1250, yy - 2), (1250, op[1] + 70), (x3, op[1] + 70)])

ly = 1450
c.label((20, ly), 'Стрелка - зависимость: класс использует другой класс или интерфейс (поле, параметр, вызов). « : Xxx » - реализует интерфейс. «-» - закрытые поля, «+» - открытые.', 16, (80, 80, 80))
c.label((20, ly + 22), 'Связи «содержит» в MainViewModel показаны полями Timeline и RestorePlan. Провайдеры данных снапшота - в полосе коллекторов.', 16, (80, 80, 80))

c.save('risunok-1-klassy.png')
print('class diagram W,H:', W, H, 'last bottom:', yy2 + 94)

# -*- coding: utf-8 -*-
# =====================================================================
# РИСУНОК 2. ER-ДИАГРАММА БАЗЫ ДАННЫХ
# =====================================================================
# использует Canvas из make-diagrams.py (тот же процесс)
W, H = 2600, 1355
e = Canvas(W, H)

# ---- колонка A: проекты, приложения, настройки ----
xa, wa = 20, 440
pa = e.box(xa, 55, wa, 'projects', [
    'id : INTEGER PK',
    'name : TEXT NOT NULL',
    'root_path : TEXT NOT NULL UNIQUE',
    'git_remote : TEXT',
    'first_seen, last_seen : INTEGER',
], fs=16)
aa = e.box(xa, pa[1] + pa[3] + 26, wa, 'applications', [
    'id : INTEGER PK',
    'name : TEXT NOT NULL',
    'exe_path : TEXT NOT NULL DEFAULT \'\'',
    'adapter_key : TEXT',
    'first_seen, last_seen : INTEGER',
    'UNIQUE (name, exe_path)',
], fs=16)
sa = e.box(xa, aa[1] + aa[3] + 26, wa, 'settings', [
    'key : TEXT PK',
    'value : TEXT NOT NULL',
    'updated_at : INTEGER NOT NULL',
], fs=16)

# ---- колонка B: сессии и хронология ----
xb, wb = 520, 520
ev = e.box(xb, 55, wb, 'events', [
    'id : INTEGER PK',
    'session_id : INTEGER FK -> sessions',
    'ts : INTEGER NOT NULL',
    'kind : TEXT NOT NULL',
    'application_id : INTEGER FK -> applications',
    'project_id : INTEGER FK -> projects',
    'title, path, url : TEXT',
    'meta_json : TEXT',
], fs=16)
fa = e.box(xb, ev[1] + ev[3] + 24, wb, 'file_activity', [
    'id : INTEGER PK',
    'session_id : INTEGER FK -> sessions',
    'ts : INTEGER NOT NULL',
    'project_id : INTEGER FK -> projects',
    'path : TEXT NOT NULL',
    'change_kind : TEXT (modified | added | deleted | ...)',
    'source : TEXT (git | watcher | recent | vs_code_history)',
], fs=16)
se = e.box(xb, fa[1] + fa[3] + 24, wb, 'sessions', [
    'id : INTEGER PK',
    'started_at : INTEGER NOT NULL',
    'ended_at : INTEGER',
    'status : TEXT (running | ended)',
    'end_reason : TEXT (idle | user | shutdown | ...)',
    'idle_threshold_s : INTEGER NOT NULL',
], fs=16)
sn = e.box(xb, se[1] + se[3] + 24, wb, 'snapshots', [
    'id : INTEGER PK',
    'session_id : INTEGER FK -> sessions',
    'ts : INTEGER NOT NULL',
    'reason : TEXT (timer | user | shutdown | session_end)',
    'schema_version : INTEGER NOT NULL',
    'summary_json : TEXT NOT NULL',
], fs=16)
pl = e.box(xb, sn[1] + sn[3] + 24, wb, 'restore_plans', [
    'id : INTEGER PK',
    'snapshot_id : INTEGER FK -> snapshots',
    'created_at : INTEGER NOT NULL',
    'dry_run : INTEGER NOT NULL (0 | 1)',
    'status : TEXT (pending | success | partial | failed)',
    'started_at, finished_at : INTEGER',
], fs=16)
st = e.box(xb, pl[1] + pl[3] + 24, wb, 'restore_steps', [
    'id : INTEGER PK',
    'plan_id : INTEGER FK -> restore_plans',
    'seq : INTEGER NOT NULL',
    'strategy : TEXT NOT NULL',
    'target : TEXT',
    'args_json : TEXT',
    'result : TEXT (success | partial | failed | skipped)',
    'error : TEXT',
    'duration_ms : INTEGER',
], fs=16)

# ---- колонка C: дочерние таблицы снапшота ----
xc, wc = 1080, 560
gs = e.box(xc, 55, wc, 'git_state', [
    'id : INTEGER PK',
    'snapshot_id : INTEGER FK -> snapshots',
    'project_id : INTEGER FK -> projects',
    'available : INTEGER NOT NULL (0 | 1)',
    'branch, head_commit, head_subject : TEXT',
    'head_ts : INTEGER',
    'dirty_count, untracked_count : INTEGER',
    'dirty_files_json : TEXT',
], fs=16)
te = e.box(xc, gs[1] + gs[3] + 24, wc, 'terminals', [
    'id : INTEGER PK',
    'snapshot_id : INTEGER FK -> snapshots',
    'available : INTEGER NOT NULL',
    'host : TEXT NOT NULL',
    'shell : TEXT',
    'cwd : TEXT',
    'source : TEXT (peb | cmdline | unknown)',
], fs=16)
of = e.box(xc, te[1] + te[3] + 24, wc, 'open_files', [
    'id : INTEGER PK',
    'snapshot_id : INTEGER FK -> snapshots',
    'path : TEXT NOT NULL',
    'project_id : INTEGER FK -> projects',
    'application_id : INTEGER FK -> applications',
    'line : INTEGER',
    'last_modified : INTEGER',
    'source : TEXT',
], fs=16)
bt = e.box(xc, of[1] + of[3] + 24, wc, 'browser_tabs', [
    'id : INTEGER PK',
    'snapshot_id : INTEGER FK -> snapshots',
    'application_id : INTEGER FK -> applications',
    'url : TEXT',
    'title : TEXT',
    'url_available : INTEGER NOT NULL',
    'is_active : INTEGER NOT NULL',
    'source : TEXT (window_title | uia | unavailable)',
], fs=16)

# ---- колонка D: служебное + заметки ----
xd, wd = 1700, 860
e.box(xd, 55, wd, 'Служебные объекты и индексы', [
    '__EFMigrationsHistory: MigrationId TEXT PK, ProductVersion TEXT',
    '',
    'Уникальные: projects.root_path; applications(name, exe_path)',
    'ix_events_session_ts (session_id, ts)',
    'ix_events_ts (ts)',
    'ix_fileact_session_ts (session_id, ts)',
    'ix_fileact_path (path)',
    'ix_snapshots_session (session_id, ts)',
    'ix_restore_steps_plan (plan_id, seq)',
], fs=15, title_fs=20)

# ---- связи ----
# sessions -> events (через левое поле колонки B)
e.arrow([(xb, se[1] + 30), (xb - 40, se[1] + 30), (xb - 40, ev[1] + 40), (xb, ev[1] + 40)])
# sessions -> file_activity (через левое поле)
e.arrow([(xb, se[1] + 20), (xb - 22, se[1] + 20), (xb - 22, fa[1] + 40), (xb, fa[1] + 40)])
# sessions -> snapshots (в зазоре)
e.arrow([(xb + wb // 2, se[1] + se[3]), (xb + wb // 2, sn[1])])
# snapshots -> restore_plans
e.arrow([(xb + wb // 2, sn[1] + sn[3]), (xb + wb // 2, pl[1])])
# restore_plans -> restore_steps
e.arrow([(xb + wb // 2, pl[1] + pl[3]), (xb + wb // 2, st[1])])
# snapshots -> git_state / terminals / open_files / browser_tabs (правый зазор)
e.arrow([(xb + wb, sn[1] + 30), (xc, gs[1] + 60)])
e.arrow([(xb + wb, sn[1] + 70), (xc, te[1] + 50)])
e.arrow([(xb + wb, sn[1] + 105), (xc, of[1] + 50)])
e.arrow([(xb + wb, sn[1] + 140), (xc, bt[1] + 50)])
# projects -> events / file_activity (левый зазор)
e.arrow([(xa + wa, pa[1] + 30), (xb, ev[1] + 60)])
e.arrow([(xa + wa, pa[1] + 70), (xb, fa[1] + 40)])
# applications -> events (левый зазор)
e.arrow([(xa + wa, aa[1] + 40), (xb, ev[1] + 130)])

# ---- легенда ----
e.label((20, H - 55), 'Стрелка от родительской таблицы к дочерней - связь «один ко многим» (1 : N). В строках полей указаны PK (первичный ключ) и FK (внешний ключ, таблица-цель).', 16, (60, 60, 60))
e.label((20, H - 33), 'Схема создаётся миграцией EF Core 20261115123052_InitialCreate; журнал применённых миграций хранится в __EFMigrationsHistory. Основные внешние ключи - на sessions, snapshots, projects и applications.', 16, (60, 60, 60))

e.save('risunok-2-er.png')
print('ER: H', H, 'max bottom:', st[1] + st[3], 'bt bottom:', bt[1] + bt[3])

# -*- coding: utf-8 -*-
# =====================================================================
# РИСУНОК 3. СХЕМА НАВИГАЦИИ ЭКРАНОВ
# =====================================================================
W, H = 2300, 980
n = Canvas(W, H)

# --- Трей ---
tray = n.box(1580, 130, 660, 'Значок в области уведомлений (TrayIcon)', [
    'Меню:  «Открыть»  ·  «Настройки...»  ·  «Выход»',
    'Двойной клик по значку = «Открыть»',
    'События: OpenRequested, SettingsRequested, ExitRequested',
], fs=15)

# --- Главное окно ---
main = n.box(30, 130, 600, 'Главное окно (MainWindow) - точка входа', [
    'ПОСЛЕДНЯЯ СЕССИЯ - сводка (длительность, приложения, файлы)',
    'ГДЕ Я ОСТАНОВИЛСЯ? - вердикт, факты, проект, git, файл',
    'ХРОНОЛОГИЯ - события последней сессии',
    'ПЛАН ВОССТАНОВЛЕНИЯ - шаги и их результаты',
    'Кнопки: Обновить · Построить план · Dry-run · Восстановить',
    '        · Настройки',
    'Крестик (X) - скрыть окно в трей (не выход)',
    'Кнопки плана работают внутри окна - навигация не меняется',
], fs=15, title_fs=19)

# --- Окно настроек ---
sett = n.box(860, 130, 600, 'Окно настроек (SettingsWindow)', [
    'Исключения приложений (список)',
    'Исключения каталогов (список)',
    'Правила «не записывать никогда» (3 вида)',
    'Срок хранения, дней (0 - бессрочно)',
    'Порог простоя сессии, минут (1-240)',
    'Кнопки: Сохранить · Удалить все данные · Закрыть',
    'Дочернее окно (Owner = MainWindow)',
    'Закрытие окна не завершает программу',
], fs=15, title_fs=19)

# --- Диалог подтверждения ---
dlg = n.box(860, 560, 600, 'Диалог подтверждения (MessageBox)', [
    '«Удалить все данные?» - кнопки Да / Нет',
    'Да  -> база стёрта, схема создана заново,',
    '       MainWindow.RefreshAsync() (событие DataWiped)',
    'Нет -> отмена; ничего не изменено',
], fs=15, title_fs=19)

# --- Завершение работы ---
exitb = n.box(1580, 560, 660, 'Завершение приложения', [
    'TrayIcon.ExitRequested -> MainWindow.AllowClose()',
    '-> Shutdown(); OnExit: Snapshotter.SaveSnapshotAsync(SessionEnd)',
    '-> сессия закрывается (SessionEndReason.User)',
], fs=15, title_fs=19)

# --- стрелки ---
# TrayIcon -> MainWindow: «Открыть» (сверху над окнами)
n.arrow([(1880, 130), (1880, 66), (330, 66), (330, 130)])
n.label((1100, 42), '«Открыть» / двойной клик -> ShowFromTray()', 16, (70, 70, 70), 'mm')

# TrayIcon -> SettingsWindow: «Настройки...»
n.arrow([(1580, 210), (1460, 210)])
n.label((1520, 184), '«Настройки...»', 15, (70, 70, 70), 'mm')

# MainWindow -> SettingsWindow: кнопка «Настройки»
n.arrow([(630, 300), (860, 300)])
n.label((745, 274), 'кнопка «Настройки»', 15, (70, 70, 70), 'mm')

# MainWindow <- SettingsWindow: кнопка «Закрыть» (обратная стрелка ниже)
n.arrow([(860, 340), (630, 340)])
n.label((745, 360), '«Закрыть» (окно закрывается)', 15, (70, 70, 70), 'mm')

# SettingsWindow -> Диалог подтверждения: кнопка «Удалить все данные»
n.arrow([(1160, sett[1] + sett[3]), (1160, 560)])
n.label((1172, 465), 'кнопка «Удалить все данные»', 15, (70, 70, 70), 'la')

# Диалог -> MainWindow: Да (данные стёрты, главное окно обновляется)
n.arrow([(860, 640), (330, main[1] + main[3] + 4)])
_da_font = f(FONT_REG, 15)
_da_text = 'Да: данные стёрты, MainWindow обновляется'
_da_bb = n.d.textbbox((430, 475), _da_text, font=_da_font, anchor='la')
n.d.rectangle((_da_bb[0]-3, _da_bb[1]-2, _da_bb[2]+3, _da_bb[3]+2), fill=(255,255,255))
n.label((430, 475), _da_text, 15, (70, 70, 70), 'la')

# TrayIcon -> Завершение
n.arrow([(1910, tray[1] + tray[3]), (1910, 560)])
n.label((1922, 415), '«Выход»', 15, (70, 70, 70), 'la')

# --- подпись ---
n.label((30, H - 96), 'Стрелка - действие пользователя, подпись - кнопка или пункт меню. Окно настроек немодальное: открывается с Owner = MainWindow, главное окно остаётся доступным.', 16, (70, 70, 70))
n.label((30, H - 70), 'Обычный режим: приложение работает в трее (значок в области уведомлений); окно открывается по «Открыть» или двойному клику. Демо-режим (--demo) показывает те же экраны.', 16, (70, 70, 70))
n.label((30, H - 44), 'Закрытие главного окна (крестик) скрывает его в трей; полное завершение - только пунктом «Выход» меню трея.', 16, (70, 70, 70))

n.save('risunok-3-navigatsiya.png')
print('nav diagram saved, sizes:', main[3], sett[3], tray[3], dlg[3], exitb[3], 'max y', exitb[1] + exitb[3])
