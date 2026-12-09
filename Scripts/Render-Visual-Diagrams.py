#!/usr/bin/env python3
"""
Render-Visual-Diagrams.py
-------------------------
Generates high-DPI, print-safe, light-themed visual PNG diagrams for PlayWithSQLITE
matching the Database-ERD.png visual design language (zero raw Mermaid text):
  - Learning/Images/Architecture-UML.png
  - Learning/Images/Screen-Flow.png
  - Learning/Images/Architecture-Overview.png
"""

from pathlib import Path
from playwright.sync_api import sync_playwright

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Assistant:wght@400;600;700;800&family=Fira+Code:wght@500;600;700&display=swap');
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Assistant', 'Segoe UI', Tahoma, sans-serif;
  background: #ffffff;
  color: #0f172a;
  direction: rtl;
  padding: 24px;
}
.canvas {
  background: linear-gradient(180deg, #f8fafc 0%, #ffffff 100%);
  border: 2px solid #cbd5e1;
  border-radius: 18px;
  padding: 24px 26px 22px 26px;
}
.hdr {
  text-align: center;
  margin-bottom: 18px;
}
.hdr h1 {
  font-size: 26px;
  font-weight: 800;
  color: #0c4a6e;
  margin-bottom: 4px;
}
.hdr p {
  font-size: 14px;
  color: #475569;
  font-weight: 600;
}
.ltr {
  direction: ltr;
  unicode-bidi: isolate;
  display: inline-block;
}
.mono {
  font-family: 'Fira Code', Consolas, monospace;
  direction: ltr;
  unicode-bidi: isolate;
}
"""

UML_HTML = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<style>
{BASE_CSS}
.canvas {{ width: 1360px; }}
.lane {{
  border-radius: 14px;
  padding: 12px 14px 14px 14px;
  margin-bottom: 12px;
  border: 1.5px solid #cbd5e1;
  background: #ffffff;
}}
.lane-views   {{ border-color: #c7d2fe; background: #eef2ff; }}
.lane-vms     {{ border-color: #ddd6fe; background: #f5f3ff; }}
.lane-service {{ border-color: #99f6e4; background: #f0fdfa; }}
.lane-data    {{ border-color: #bae6fd; background: #f0f9ff; }}
.lane-title {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 14px;
  font-weight: 800;
}}
.lane-views   .lane-title {{ color: #3730a3; }}
.lane-vms     .lane-title {{ color: #6d28d9; }}
.lane-service .lane-title {{ color: #0f766e; }}
.lane-data    .lane-title {{ color: #0369a1; }}
.lane-sub {{ font-size: 12px; font-weight: 600; opacity: 0.85; }}

.grid-5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
.grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
.grid-data {{ display: grid; grid-template-columns: 4fr 3fr; gap: 12px; }}
.sub-grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }}
.sub-grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}

.cls {{
  background: #ffffff;
  border: 1.5px solid #94a3b8;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
  display: flex;
  flex-direction: column;
}}
.cls-hdr {{
  padding: 6px 9px;
  color: #ffffff;
  font-weight: 800;
  font-size: 13px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  direction: ltr;
}}
.cls-views   .cls-hdr {{ background: linear-gradient(135deg, #4338ca, #6366f1); }}
.cls-views   {{ border-color: #818cf8; }}
.cls-vms     .cls-hdr {{ background: linear-gradient(135deg, #6d28d9, #8b5cf6); }}
.cls-vms     {{ border-color: #a78bfa; }}
.cls-base    .cls-hdr {{ background: linear-gradient(135deg, #4c1d95, #6d28d9); }}
.cls-base    {{ border-color: #7c3aed; }}
.cls-iface   .cls-hdr {{ background: linear-gradient(135deg, #0f766e, #14b8a6); }}
.cls-iface   {{ border-color: #2dd4bf; }}
.cls-svc     .cls-hdr {{ background: linear-gradient(135deg, #115e59, #0d9488); }}
.cls-svc     {{ border-color: #14b8a6; }}
.cls-util    .cls-hdr {{ background: linear-gradient(135deg, #334155, #475569); }}
.cls-util    {{ border-color: #64748b; }}
.cls-model   .cls-hdr {{ background: linear-gradient(135deg, #1d4ed8, #2563eb); }}
.cls-model   {{ border-color: #60a5fa; }}
.cls-dto     .cls-hdr {{ background: linear-gradient(135deg, #b45309, #d97706); }}
.cls-dto     {{ border-color: #f59e0b; }}

.stereo {{
  font-size: 10px;
  font-weight: 700;
  background: rgba(255,255,255,0.22);
  padding: 1px 6px;
  border-radius: 999px;
}}
.cls-sec {{
  padding: 6px 8px;
  border-top: 1px solid #e2e8f0;
  font-family: 'Fira Code', Consolas, monospace;
  font-size: 10.6px;
  line-height: 1.48;
  direction: ltr;
  text-align: left;
  color: #1e293b;
}}
.cls-sec:first-of-type {{ border-top: none; }}
.cls-sec .muted {{ color: #64748b; font-family: 'Assistant', sans-serif; direction: rtl; text-align: right; font-size: 11px; }}
.cls-sec .tag {{ color: #0369a1; font-weight: 700; }}
.cls-sec .cmd {{ color: #6d28d9; font-weight: 700; }}
.cls-sec .mth {{ color: #0f766e; font-weight: 700; }}

.flow-strip {{
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 18px;
  margin: -4px 0 8px 0;
  font-size: 12px;
  font-weight: 700;
  color: #334155;
}}
.flow-pill {{
  background: #ffffff;
  border: 1.5px solid #cbd5e1;
  border-radius: 999px;
  padding: 3px 14px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  box-shadow: 0 1px 3px rgba(15,23,42,0.06);
}}
.legend {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-top: 6px;
  padding: 9px 14px;
  background: #f8fafc;
  border: 1.5px solid #cbd5e1;
  border-radius: 10px;
  font-size: 12px;
  color: #334155;
  font-weight: 600;
}}
.legend-items {{ display: flex; gap: 18px; align-items: center; }}
.sub-box {{
  background: rgba(255,255,255,0.65);
  border: 1px dashed #93c5fd;
  border-radius: 10px;
  padding: 8px;
}}
.sub-box.dto-box {{ border-color: #fcd34d; background: #fffbeb; }}
.sub-hdr {{
  font-size: 12px;
  font-weight: 800;
  color: #1e40af;
  margin-bottom: 6px;
}}
.dto-box .sub-hdr {{ color: #92400e; }}
</style>
</head>
<body>
<div class="canvas" id="root">
  <div class="hdr">
    <h1>תרשים מחלקות וארכיטקטורה (UML Class Diagram — PlayWithSQLITE)</h1>
    <p>חלוקה נקייה ל-4 שכבות Vanilla MVVM + SQLite + הזרקת תלויות (DI) — ללא מחלקות בדיקה</p>
  </div>

  <!-- LAYER 1: VIEWS -->
  <div class="lane lane-views">
    <div class="lane-title">
      <span>1. שכבת התצוגה (Views — XAML + Code-Behind)</span>
      <span class="lane-sub">כל עמוד יורש מ-ContentPage ומקבל את ה-ViewModel שלו דרך DI בבנאי (BindingContext)</span>
    </div>
    <div class="grid-5">
      <div class="cls cls-views">
        <div class="cls-hdr"><span>AppShell</span><span class="stereo">Shell</span></div>
        <div class="cls-sec">
          <div class="muted">TabBar ראשי עם 4 לשוניות ניווט בין כל מסכי האפליקציה</div>
        </div>
      </div>
      <div class="cls cls-views">
        <div class="cls-hdr"><span>TeachersPage</span><span class="stereo">View</span></div>
        <div class="cls-sec">
          - _vm: TeachersViewModel<br>
          + OnAppearing(): void
        </div>
      </div>
      <div class="cls cls-views">
        <div class="cls-hdr"><span>CoursesPage</span><span class="stereo">View</span></div>
        <div class="cls-sec">
          - _vm: CoursesViewModel<br>
          + OnAppearing(): void
        </div>
      </div>
      <div class="cls cls-views">
        <div class="cls-hdr"><span>StudentsPage</span><span class="stereo">View</span></div>
        <div class="cls-sec">
          - _vm: StudentsViewModel<br>
          + OnAppearing(): void
        </div>
      </div>
      <div class="cls cls-views">
        <div class="cls-hdr"><span>ReportsPage</span><span class="stereo">View</span></div>
        <div class="cls-sec">
          - _vm: ReportsViewModel<br>
          + OnAppearing(): void
        </div>
      </div>
    </div>
  </div>

  <div class="flow-strip">
    <span class="flow-pill">▼ <span class="ltr">Data Binding &amp; ICommand</span> (XAML ↔ ViewModels)</span>
    <span class="flow-pill">▼ <span class="ltr">Constructor Injection (DI)</span> — <span class="mono">RegisterViews()</span></span>
  </div>

  <!-- LAYER 2: VIEWMODELS -->
  <div class="lane lane-vms">
    <div class="lane-title">
      <span>2. שכבת הלוגיקה (ViewModels — Vanilla C# MVVM)</span>
      <span class="lane-sub">כל 4 ה-ViewModels יורשים מ-BaseViewModel ומזריקים רק את החוזה IDatabaseService</span>
    </div>
    <div class="grid-5">
      <div class="cls cls-base">
        <div class="cls-hdr"><span>BaseViewModel</span><span class="stereo">Base</span></div>
        <div class="cls-sec">
          <span class="tag">: INotifyPropertyChanged</span><br>
          + IsLoading: bool<br>
          + Title: string
        </div>
        <div class="cls-sec">
          # OnPropertyChanged(name)
        </div>
      </div>
      <div class="cls cls-vms">
        <div class="cls-hdr"><span>TeachersViewModel</span><span class="stereo">VM</span></div>
        <div class="cls-sec">
          + Teachers: ObservableCollection<br>
          + NewFullName / NewEmail<br>
          <span class="cmd">+ Load / Add / DeleteCommand</span>
        </div>
        <div class="cls-sec">
          <span class="mth">+ LoadTeachersAsync()</span><br>
          - CanAddTeacher(): bool
        </div>
      </div>
      <div class="cls cls-vms">
        <div class="cls-hdr"><span>CoursesViewModel</span><span class="stereo">VM</span></div>
        <div class="cls-sec">
          + Courses / Teachers: ObsColl<br>
          + SelectedTeacher: Teacher?<br>
          <span class="cmd">+ Load / Add / DeleteCommand</span>
        </div>
        <div class="cls-sec">
          <span class="mth">+ LoadCoursesAsync()</span><br>
          - CanAddCourse(): bool
        </div>
      </div>
      <div class="cls cls-vms">
        <div class="cls-hdr"><span>StudentsViewModel</span><span class="stereo">VM</span></div>
        <div class="cls-sec">
          + Students / Transcript<br>
          + CurrentPage / TotalPages<br>
          <span class="cmd">+ Next / PrevPageCommand</span>
        </div>
        <div class="cls-sec">
          <span class="mth">+ LoadStudentsAsync()</span><br>
          <span class="mth">- LoadTranscriptForStudent()</span>
        </div>
      </div>
      <div class="cls cls-vms">
        <div class="cls-hdr"><span>ReportsViewModel</span><span class="stereo">VM</span></div>
        <div class="cls-sec">
          + CourseSummaries: ObsColl<br>
          + GradeDistributions: ObsColl<br>
          <span class="cmd">+ Load / Seed / ClearCommand</span>
        </div>
        <div class="cls-sec">
          <span class="mth">+ LoadReportsAsync()</span><br>
          <span class="mth">- SeedDataAsync()</span>
        </div>
      </div>
    </div>
  </div>

  <div class="flow-strip">
    <span class="flow-pill">▼ <span class="ltr">DI Injection: IDatabaseService</span> (Singleton)</span>
    <span class="flow-pill">▼ <span class="ltr">Async Calls (await)</span> — לעולם ללא קריאה ישירה ל-InitDBAsync</span>
  </div>

  <!-- LAYER 3: SERVICES & DI -->
  <div class="lane lane-service">
    <div class="lane-title">
      <span>3. שכבת השירות, התצורה וההזרקה (Services, Constants &amp; DI Container)</span>
      <span class="lane-sub">אתחול פנימי אוטומטי (private InitDBAsync) + גישה אסינכרונית ל-SQLite</span>
    </div>
    <div class="grid-4">
      <div class="cls cls-iface">
        <div class="cls-hdr"><span>IDatabaseService</span><span class="stereo">«interface»</span></div>
        <div class="cls-sec">
          <span class="mth">+ ClearAllDataAsync / SeedSampleDataAsync</span><br>
          <span class="mth">+ Get/Save/Delete Teacher, Course, Student</span><br>
          <span class="mth">+ Enroll / UpdateGrade / RemoveEnrollment</span><br>
          <span class="mth">+ GetCourseGradeSummaries / Transcript</span><br>
          <span class="mth">+ GetDistribution / GetTotalCredits</span>
        </div>
      </div>
      <div class="cls cls-svc">
        <div class="cls-hdr"><span>DatabaseService</span><span class="stereo">Singleton</span></div>
        <div class="cls-sec">
          <span class="tag">: IDatabaseService</span><br>
          - _database: SQLiteAsyncConnection?<br>
          - _dbPath: readonly string
        </div>
        <div class="cls-sec">
          <span class="mth">- InitDBAsync(): Task</span><br>
          + DatabaseService() / (string dbPath)
        </div>
      </div>
      <div class="cls cls-util">
        <div class="cls-hdr"><span>Constants</span><span class="stereo">static</span></div>
        <div class="cls-sec">
          + DatabaseFilename = "SchoolLms.db3"<br>
          + Flags: SQLiteOpenFlags<br>
          &nbsp;&nbsp;(ReadWrite | Create | SharedCache)<br>
          + DatabasePath: string
        </div>
      </div>
      <div class="cls cls-util">
        <div class="cls-hdr"><span>MauiProgram</span><span class="stereo">DI Setup</span></div>
        <div class="cls-sec">
          + CreateMauiApp(): MauiApp<br>
          &nbsp;&nbsp;• ConfigureFonts(...)<br>
          &nbsp;&nbsp;• AddSingleton&lt;IDatabaseService, DatabaseService&gt;()<br>
          - RegisterViewModels(builder)<br>
          - RegisterViews(builder)
        </div>
      </div>
    </div>
  </div>

  <div class="flow-strip">
    <span class="flow-pill">▼ <span class="ltr">sqlite-net-pcl &amp; SQLiteNetExtensions.Async</span> (ORM + SQL QueryAsync / ExecuteScalarAsync)</span>
  </div>

  <!-- LAYER 4: MODELS & DTOs -->
  <div class="lane lane-data">
    <div class="lane-title">
      <span>4. שכבת המודלים והנתונים (SQLite Tables &amp; Query DTOs)</span>
      <span class="lane-sub">4 טבלאות SQLite מקושרות (<span class="ltr">1:N</span> ו-<span class="ltr">M:N</span>) + 3 מחלקות DTO לתוצאות שאילתות SQL מתקדמות</span>
    </div>
    <div class="grid-data">
      <div class="sub-box">
        <div class="sub-hdr">טבלאות SQLite (Models)</div>
        <div class="sub-grid-4">
          <div class="cls cls-model">
            <div class="cls-hdr"><span>Teacher</span><span class="stereo">1:N</span></div>
            <div class="cls-sec">
              + Id [PK, AutoInc]<br>
              + FullName / Email<br>
              + Department<br>
              + Courses [OneToMany]
            </div>
          </div>
          <div class="cls cls-model">
            <div class="cls-hdr"><span>Course</span><span class="stereo">N:1 · M:N</span></div>
            <div class="cls-sec">
              + Id [PK, AutoInc]<br>
              + Title / Credits<br>
              + TeacherId [FK]<br>
              + Teacher / Students
            </div>
          </div>
          <div class="cls cls-model">
            <div class="cls-hdr"><span>Student</span><span class="stereo">M:N</span></div>
            <div class="cls-sec">
              + Id [PK, AutoInc]<br>
              + FirstName / LastName<br>
              + Email [Unique]<br>
              + GradeLevel / Courses
            </div>
          </div>
          <div class="cls cls-model">
            <div class="cls-hdr"><span>Enrollment</span><span class="stereo">Junction</span></div>
            <div class="cls-sec">
              + Id [PK, AutoInc]<br>
              + StudentId [FK]<br>
              + CourseId [FK]<br>
              + Grade / IsPaid
            </div>
          </div>
        </div>
      </div>
      <div class="sub-box dto-box">
        <div class="sub-hdr">תוצאות שאילתות SQL (Models/DTOs)</div>
        <div class="sub-grid-3">
          <div class="cls cls-dto">
            <div class="cls-hdr"><span>CourseGradeSummary</span></div>
            <div class="cls-sec">
              + CourseId / Title<br>
              + TeacherName<br>
              + StudentCount<br>
              + Avg / Max / Min
            </div>
          </div>
          <div class="cls cls-dto">
            <div class="cls-hdr"><span>StudentTranscriptItem</span></div>
            <div class="cls-sec">
              + StudentId / Name<br>
              + CourseTitle<br>
              + Credits / Teacher<br>
              + Grade / IsPaid
            </div>
          </div>
          <div class="cls cls-dto">
            <div class="cls-hdr"><span>GradeLevelCount</span></div>
            <div class="cls-sec">
              + GradeLevel: int<br>
              + StudentCount: int
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="legend">
    <div class="legend-items">
      <span><strong>מקרא שכבות:</strong></span>
      <span style="color:#4338ca;">■ Views (XAML)</span>
      <span style="color:#6d28d9;">■ ViewModels (MVVM)</span>
      <span style="color:#0f766e;">■ Services &amp; DI</span>
      <span style="color:#1d4ed8;">■ SQLite Models</span>
      <span style="color:#b45309;">■ SQL DTOs</span>
    </div>
    <span>קשרים: <span class="ltr">4 ViewModels ──▷ BaseViewModel</span> · <span class="ltr">DatabaseService ╌╌▷ IDatabaseService</span> · <span class="ltr">Constants ──▶ DatabaseService</span></span>
  </div>
</div>
</body>
</html>
"""

SCREEN_FLOW_HTML = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<style>
{BASE_CSS}
.canvas {{ width: 1260px; }}
.shell-wrap {{
  display: flex;
  justify-content: center;
  margin-bottom: 10px;
}}
.shell-card {{
  background: linear-gradient(135deg, #0369a1, #0284c7);
  color: #ffffff;
  border-radius: 14px;
  padding: 14px 28px;
  text-align: center;
  box-shadow: 0 4px 12px rgba(2,132,199,0.22);
  min-width: 440px;
}}
.shell-card .t {{ font-size: 20px; font-weight: 800; }}
.shell-card .s {{ font-size: 13px; opacity: 0.92; margin-top: 2px; }}
.arrows-svg {{ width: 100%; height: 64px; display: block; }}
.tabs-grid {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}}
.tab-card {{
  background: #ffffff;
  border: 2px solid #cbd5e1;
  border-radius: 14px;
  overflow: hidden;
  box-shadow: 0 3px 10px rgba(15,23,42,0.06);
}}
.tab-hdr {{
  padding: 10px 12px;
  color: #ffffff;
  text-align: center;
}}
.tab-hdr .name {{ font-size: 17px; font-weight: 800; }}
.tab-hdr .cls-name {{ font-family: 'Fira Code', monospace; font-size: 12px; opacity: 0.92; direction: ltr; }}
.t1 {{ border-color: #60a5fa; }} .t1 .tab-hdr {{ background: linear-gradient(135deg, #1d4ed8, #2563eb); }}
.t2 {{ border-color: #2dd4bf; }} .t2 .tab-hdr {{ background: linear-gradient(135deg, #0f766e, #0d9488); }}
.t3 {{ border-color: #a78bfa; }} .t3 .tab-hdr {{ background: linear-gradient(135deg, #6d28d9, #7c3aed); }}
.t4 {{ border-color: #fbbf24; }} .t4 .tab-hdr {{ background: linear-gradient(135deg, #b45309, #d97706); }}
.tab-body {{
  padding: 12px;
  font-size: 13px;
  line-height: 1.55;
}}
.tab-vm {{
  background: #f1f5f9;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  padding: 4px 8px;
  font-family: 'Fira Code', monospace;
  font-size: 11.5px;
  color: #0369a1;
  text-align: center;
  margin-bottom: 8px;
  direction: ltr;
  font-weight: 700;
}}
.tab-body ul {{ padding-right: 16px; color: #334155; }}
.tab-body li {{ margin-bottom: 4px; }}
.shared-bar {{
  margin-top: 16px;
  background: #f0fdfa;
  border: 1.5px solid #5eead4;
  border-radius: 12px;
  padding: 11px 18px;
  text-align: center;
  font-size: 13.5px;
  font-weight: 700;
  color: #115e59;
}}
</style>
</head>
<body>
<div class="canvas" id="root">
  <div class="hdr">
    <h1>תרשים זרימת מסכים (Screen Flow Diagram — PlayWithSQLITE)</h1>
    <p>ניווט מבוסס <span class="mono">Shell TabBar</span> בין 4 מסכי המערכת, החיבור ל-ViewModels והשירות המשותף</p>
  </div>

  <div class="shell-wrap">
    <div class="shell-card">
      <div class="t"><span class="mono">AppShell</span> — נקודת פתיחה וניווט ראשי</div>
      <div class="s">תפריט לשוניות תחתון (<span class="mono">TabBar</span>) המאפשר מעבר מיידי בין 4 לשוניות</div>
    </div>
  </div>

  <svg class="arrows-svg" viewBox="0 0 1200 64" preserveAspectRatio="none">
    <line x1="600" y1="0" x2="600" y2="26" stroke="#0284c7" stroke-width="3"/>
    <line x1="145" y1="26" x2="1055" y2="26" stroke="#0284c7" stroke-width="3"/>
    <line x1="145" y1="26" x2="145" y2="56" stroke="#d97706" stroke-width="3"/>
    <polygon points="145,62 138,50 152,50" fill="#d97706"/>
    <line x1="448" y1="26" x2="448" y2="56" stroke="#7c3aed" stroke-width="3"/>
    <polygon points="448,62 441,50 455,50" fill="#7c3aed"/>
    <line x1="752" y1="26" x2="752" y2="56" stroke="#0d9488" stroke-width="3"/>
    <polygon points="752,62 745,50 759,50" fill="#0d9488"/>
    <line x1="1055" y1="26" x2="1055" y2="56" stroke="#2563eb" stroke-width="3"/>
    <polygon points="1055,62 1048,50 1062,50" fill="#2563eb"/>
  </svg>

  <div class="tabs-grid">
    <div class="tab-card t1">
      <div class="tab-hdr">
        <div class="name">לשונית 1: מורים</div>
        <div class="cls-name">TeachersPage</div>
      </div>
      <div class="tab-body">
        <div class="tab-vm">TeachersViewModel</div>
        <ul>
          <li>הוספה ומחיקת מורים (<span class="mono">CRUD</span>)</li>
          <li>תנאי <span class="mono">CanAddTeacher</span> אוטומטי</li>
          <li>טעינת קורסי המורה (<span class="ltr">1:N</span>)</li>
        </ul>
      </div>
    </div>
    <div class="tab-card t2">
      <div class="tab-hdr">
        <div class="name">לשונית 2: קורסים</div>
        <div class="cls-name">CoursesPage</div>
      </div>
      <div class="tab-body">
        <div class="tab-vm">CoursesViewModel</div>
        <ul>
          <li>בחירת מורה מלמד ב-<span class="mono">Picker</span></li>
          <li>הוספת קורס עם מפתח זר <span class="mono">TeacherId</span></li>
          <li>טעינת קשר <span class="ltr">N:1</span> (<span class="mono">TeacherName</span>)</li>
        </ul>
      </div>
    </div>
    <div class="tab-card t3">
      <div class="tab-hdr">
        <div class="name">לשונית 3: תלמידים</div>
        <div class="cls-name">StudentsPage</div>
      </div>
      <div class="tab-body">
        <div class="tab-vm">StudentsViewModel</div>
        <ul>
          <li>דפדוף עמודים (<span class="mono">Skip / Take</span>)</li>
          <li>בחירת תלמיד → גיליון ציונים (<span class="mono">JOIN</span>)</li>
          <li>חישוב סך נקודות זכות (<span class="mono">SUM</span>)</li>
        </ul>
      </div>
    </div>
    <div class="tab-card t4">
      <div class="tab-hdr">
        <div class="name">לשונית 4: דוחות ו-SQL</div>
        <div class="cls-name">ReportsPage</div>
      </div>
      <div class="tab-body">
        <div class="tab-vm">ReportsViewModel</div>
        <ul>
          <li>כפתורי <span class="mono">Seed</span> ו-<span class="mono">Clear</span> למסד</li>
          <li>סיכום קורסים (<span class="mono">LEFT JOIN + GROUP BY</span>)</li>
          <li>התפלגות תלמידים לפי שכבה (<span class="mono">COUNT</span>)</li>
        </ul>
      </div>
    </div>
  </div>

  <div class="shared-bar">
    כל 4 המסכים חולקים מופע יחיד (<span class="mono">Singleton</span>) של <span class="ltr"><span class="mono">IDatabaseService</span> (<span class="mono">DatabaseService</span>)</span> המוזרק דרך <span class="mono">MauiProgram</span> ומתחבר ל-<span class="mono">SchoolLms.db3</span>
  </div>
</div>
</body>
</html>
"""

OVERVIEW_HTML = f"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<style>
{BASE_CSS}
.canvas {{ width: 1260px; }}
.layout {{
  display: grid;
  grid-template-columns: 3.1fr 1.15fr;
  gap: 16px;
  align-items: stretch;
}}
.stack {{ display: flex; flex-direction: column; gap: 10px; }}
.layer {{
  border-radius: 12px;
  padding: 13px 16px;
  border: 2px solid #cbd5e1;
  background: #ffffff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
}}
.l1 {{ border-color: #818cf8; background: #eef2ff; }}
.l2 {{ border-color: #a78bfa; background: #f5f3ff; }}
.l3 {{ border-color: #2dd4bf; background: #f0fdfa; }}
.l4 {{ border-color: #60a5fa; background: #eff6ff; }}
.l-left {{ flex: 1; }}
.l-title {{ font-size: 16px; font-weight: 800; margin-bottom: 3px; }}
.l1 .l-title {{ color: #3730a3; }}
.l2 .l-title {{ color: #6d28d9; }}
.l3 .l-title {{ color: #0f766e; }}
.l4 .l-title {{ color: #1d4ed8; }}
.l-desc {{ font-size: 13px; color: #334155; font-weight: 600; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 6px; justify-content: flex-end; max-width: 440px; }}
.chip {{
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 7px;
  padding: 3px 9px;
  font-family: 'Fira Code', monospace;
  font-size: 11.5px;
  font-weight: 600;
  color: #0f172a;
  direction: ltr;
}}
.arrow-row {{
  text-align: center;
  font-size: 12px;
  font-weight: 800;
  color: #0369a1;
  margin: -4px 0;
}}
.side-col {{
  display: flex;
  flex-direction: column;
  gap: 12px;
}}
.side-card {{
  flex: 1;
  border-radius: 12px;
  padding: 14px;
  border: 2px solid #cbd5e1;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  justify-content: center;
}}
.side-di {{ border-color: #f59e0b; background: #fffbeb; }}
.side-test {{ border-color: #10b981; background: #ecfdf5; }}
.side-card h3 {{ font-size: 15px; font-weight: 800; margin-bottom: 6px; }}
.side-di h3 {{ color: #92400e; }}
.side-test h3 {{ color: #065f46; }}
.side-card ul {{ padding-right: 16px; font-size: 12.5px; color: #334155; line-height: 1.55; }}
</style>
</head>
<body>
<div class="canvas" id="root">
  <div class="hdr">
    <h1>מבט-על על הארכיטקטורה (Architecture Overview — PlayWithSQLITE)</h1>
    <p>הפרדת שכבות מלאה: <span class="ltr mono">Views ↔ ViewModels → IDatabaseService → SQLite</span> בתמיכת <span class="mono">DI</span> ובדיקות <span class="mono">xUnit v3</span></p>
  </div>

  <div class="layout">
    <div class="stack">
      <div class="layer l1">
        <div class="l-left">
          <div class="l-title">1. שכבת התצוגה (Views — XAML)</div>
          <div class="l-desc">ממשק משתמש בלבד ללא לוגיקה עסקית; קשור ל-Properties ול-ICommand</div>
        </div>
        <div class="chips">
          <span class="chip">AppShell</span>
          <span class="chip">TeachersPage</span>
          <span class="chip">CoursesPage</span>
          <span class="chip">StudentsPage</span>
          <span class="chip">ReportsPage</span>
        </div>
      </div>

      <div class="arrow-row">▲▼ Data Binding (INotifyPropertyChanged) &amp; ICommand (CanExecute) ▲▼</div>

      <div class="layer l2">
        <div class="l-left">
          <div class="l-title">2. שכבת הלוגיקה (ViewModels — Vanilla C# MVVM)</div>
          <div class="l-desc">ניהול מצב מסך, אימות קלט (CanExecute), דפדוף ואיסוף נתונים אסינכרוני</div>
        </div>
        <div class="chips">
          <span class="chip">BaseViewModel</span>
          <span class="chip">TeachersVM</span>
          <span class="chip">CoursesVM</span>
          <span class="chip">StudentsVM</span>
          <span class="chip">ReportsVM</span>
        </div>
      </div>

      <div class="arrow-row">▼ תלויים אך ורק בחוזה IDatabaseService (הזרקת תלויות בבנאי) ▼</div>

      <div class="layer l3">
        <div class="l-left">
          <div class="l-title">3. שכבת השירות (Services &amp; Constants)</div>
          <div class="l-desc">אתחול פנימי אוטומטי (private InitDBAsync), CRUD, קשרים ושאילתות SQL</div>
        </div>
        <div class="chips">
          <span class="chip">IDatabaseService</span>
          <span class="chip">DatabaseService</span>
          <span class="chip">Constants</span>
        </div>
      </div>

      <div class="arrow-row">▼ sqlite-net-pcl · SQLiteNetExtensions.Async · SQL QueryAsync / ExecuteScalarAsync ▼</div>

      <div class="layer l4">
        <div class="l-left">
          <div class="l-title">4. שכבת המסד והמודלים (SQLite Local Database)</div>
          <div class="l-desc">קובץ SchoolLms.db3 עם 4 טבלאות מקושרות (<span class="ltr">1:N</span> ו-<span class="ltr">M:N</span>) ו-3 מחלקות DTO</div>
        </div>
        <div class="chips">
          <span class="chip">Teachers</span>
          <span class="chip">Courses</span>
          <span class="chip">Students</span>
          <span class="chip">Enrollments</span>
          <span class="chip">DTOs (3)</span>
        </div>
      </div>
    </div>

    <div class="side-col">
      <div class="side-card side-di">
        <h3>DI Container (MauiProgram)</h3>
        <ul>
          <li><span class="mono">ConfigureFonts(...)</span></li>
          <li><span class="mono">AddSingleton&lt;IDatabaseService, DatabaseService&gt;()</span></li>
          <li><span class="mono">RegisterViewModels()</span> (Transient)</li>
          <li><span class="mono">RegisterViews()</span> (Transient)</li>
        </ul>
      </div>
      <div class="side-card side-test">
        <h3>בדיקות יחידה (xUnit v3)</h3>
        <ul>
          <li>פרויקט <span class="mono">PlayWithSQLITE.Tests</span></li>
          <li>בסיס נתונים זמני מבודד לכל בדיקה (<span class="mono">IAsyncLifetime</span>)</li>
          <li>בדיקות CRUD, קשרים, SQL, דפדוף ו-ViewModels (13 בדיקות)</li>
        </ul>
      </div>
    </div>
  </div>
</div>
</body>
</html>
"""


def main():
    images_dir = Path.cwd().resolve() / "Learning" / "Images"
    images_dir.mkdir(parents=True, exist_ok=True)

    targets = [
        ("Architecture-UML.png", UML_HTML, 1440, 1200),
        ("Screen-Flow.png", SCREEN_FLOW_HTML, 1340, 800),
        ("Architecture-Overview.png", OVERVIEW_HTML, 1340, 900),
    ]

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        for filename, html_content, vw, vh in targets:
            page = browser.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=2)
            page.set_content(html_content, wait_until="networkidle")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            out_path = images_dir / filename
            page.locator("#root").screenshot(path=str(out_path))
            print(f"Rendered: {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")
            page.close()
        browser.close()


if __name__ == "__main__":
    main()
