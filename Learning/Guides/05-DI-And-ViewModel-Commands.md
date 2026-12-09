# 🧩 שלב 5: רישום ב-DI Container, יצירת פקודות (`ICommand`) ב-ViewModels ויישום דפדוף (Pagination)

## המטרה והזרימה

- **מה המשתמש מקבל:** אפליקציית MAUI חיה ואינטראקטיבית שבה כל 4 הלשוניות (`מורים`, `קורסים`, `תלמידים`, `דוחות`) מציגות נתונים חיים מ-SQLite, מאפשרות הוספה/מחיקה עם `CanExecute` אוטומטי ותומכות בדפדוף מלא (`◀ קודם` / `הבא ▶`).
- **הזרימה צעד אחר צעד:**
  1. רישום `IDatabaseService` מול `DatabaseService` כ-`Singleton` בתוך `MauiProgram.cs` (לצד `RegisterViewModels()` ו-`RegisterViews()`).
  2. לימוד 6 הצעדים לבניית פקודת `ICommand` ב-Vanilla C# MVVM (`CanExecute`, `ChangeCanExecute`, הגנת `IsLoading`).
  3. הטמעת הדוגמה המלאה של `TeachersViewModel.cs` ומנגנון הדפדוף (`Pagination`) של `StudentsViewModel.cs`.
  4. השלמת הפקודות בשאר ה-ViewModels (`StudentsViewModel`, `CoursesViewModel`, `ReportsViewModel`) והפעלת האפליקציה.
- **מה בונים בקוד:** מעדכנים את `PlayWithSQLITE/MauiProgram.cs` ואת 4 מחלקות ה-ViewModels ב-`PlayWithSQLITE/ViewModels/`.

---

> [!NOTE]
> **שימו לב להפרדת שכבות נקייה:**  
> אף ViewModel אינו קורא ל-`InitDBAsync()`! אתחול החיבור ויצירת הטבלאות מתבצעים אוטומטית בתוך `DatabaseService` (`private InitDBAsync()`). ה-ViewModel רק קורא למתודות העסקיות של `IDatabaseService` (`GetTeachersAsync`, `SaveStudentAsync` וכו').

---

## חלק 1: רישום השירות ב-DI Container (`MauiProgram.cs`)

### למה **אסור** לכתוב `new DatabaseService()` בתוך כל ViewModel?
1. פתיחת מספר מופעים נפרדים של `DatabaseService` עלולה ליצור נעילות קובץ (`Database is locked`) ובזבוז זיכרון.
2. ה-ViewModel צריך להיות תלוי רק בחוזה **`IDatabaseService`** (הזרקת תלויות דרך הבנאי — `Constructor Injection`).

### בחירת מחזור חיים (`Service Lifetime`) ב-`builder.Services`:
| שיטת רישום | כמה מופעים נוצרים? | למי היא מתאימה ב-MAUI? |
| :--- | :--- | :--- |
| **`AddSingleton<TInterface, TImpl>()`** | **מופע אחד יחיד** לכל חיי האפליקציה. | ✅ **`IDatabaseService` ➡️ `DatabaseService`** — חיבור אסינכרוני מנוהל אחד משותף לכל המסכים! |
| **`AddTransient<T>()`** | **מופע חדש** בכל בקשה/ניווט. | ✅ **ViewModels ו-Pages** (`TeachersViewModel`, `TeachersPage` וכו'). |
| **`AddScoped<T>()`** | מופע אחד לכל היקף בקשה. | נפוץ בעיקר בשרתי Web, פחות ב-MAUI. |

### ✍️ משימה 5.0 — רישום שירות המסד ב-`PlayWithSQLITE/MauiProgram.cs`:
פתחו את `MauiProgram.cs` (שימו לב שהמסכים וה-ViewModels כבר מסודרים ורשומים בצורה נקייה בפעולות העזר `RegisterViews()` ו-`RegisterViewModels()`, והפונטים נשארים ב-`ConfigureFonts`!) והוסיפו במקום המסומן `TODO (Student - שלב 5)` את השורה המודגשת:

<pre class="code-diff" dir="ltr"><code>public static MauiApp CreateMauiApp()
{
    var builder = MauiApp.CreateBuilder();
    builder
        .UseMauiApp&lt;App&gt;()
        .ConfigureFonts(fonts =&gt;
        {
            // ... הושמט לצורך בהירות
        })
        .RegisterViewModels()
        .RegisterViews();

<mark>    builder.Services.AddSingleton&lt;IDatabaseService, DatabaseService&gt;();</mark>

    // ... הושמט לצורך בהירות
    return builder.Build();
}</code></pre>

**בדיקה עצמית:** הריצו את הפרויקט (Build & Run ב-Visual Studio או ב-Rider) — אם השורה חסרה, MAUI יזרוק שגיאה `Unable to resolve service for type 'IDatabaseService'`. לאחר ההוספה האפליקציה עולה חלק!

---

## חלק 2: איך בונים פקודה (`ICommand`) ב-ViewModel? (מהמשימה אל הקוד)

לפני שכותבים קוד של פקודה, תמיד מנסחים במילים פשוטות **מה הפקודה אמורה לבצע במסך**:
> **לדוגמה — פקודת הוספת מורה (`AddTeacherCommand`):**  
> *"כשהמשתמש לוחץ על כפתור 'הוסף מורה', המערכת תבדוק ששם מלא ואימייל הוקלדו, תיצור אובייקט `Teacher` חדש, תשמור אותו ב-SQLite דרך `_databaseService.SaveTeacherAsync(...)`, תאפס את שדות הקלט, ותרענן את רשימת המורים במסך."*

כדי לממש כל פקודה כזו ב-**Vanilla C# MVVM**, פועלים לפי **6 צעדים קבועים**:

1. **הגדרת המצביע/מאפיין מטיפוס `ICommand` (לפני האתחול!):**  
   ה-XAML נקשר למאפיין ציבורי בשם זהה (`Command="{Binding AddTeacherCommand}"`), ולכן חייבים להצהיר עליו קודם במחלקה:
   ```csharp
   public ICommand AddTeacherCommand { get; }
   ```
2. **אתחול הפקודה בבנאי (`Command` / `Command<T>`):**  
   בבנאי ה-ViewModel יוצרים מופע `new Command(...)` (ללא פרמטר) או `new Command<Teacher>(...)` (כשהכפתור בתוך רשימה מעביר `CommandParameter="{Binding .}"`):
   ```csharp
   AddTeacherCommand = new Command(async () => await AddTeacherAsync(), CanAddTeacher);
   ```
3. **הגדרת תנאי `CanExecute` ומיפוי מדויק היכן לקרוא ל-`ChangeCanExecute()`:**
   - **מהו תנאי `CanExecute`?** פונקציה בוליאנית (למשל `CanAddTeacher()`) שמחזירה `true` רק כשהכפתור מותר ללחיצה (בדוגמה שלנו: כאשר **גם** `NewFullName` **וגם** `NewEmail` אינם ריקים!).
   - **מתי התנאי משתנה?** בכל פעם שהמשתמש מקליד או מוחק תו ב-`NewFullName` **או** ב-`NewEmail`!
   - **מה עושה `ChangeCanExecute()` והיכן שמים אותו?** הכפתור ב-XAML אינו "מנחש" לבד שמשהו השתנה. קריאה ל-**`((Command)AddTeacherCommand).ChangeCanExecute();`** בתוך ה-Setter של **כל מאפיין שמופיע בתנאי** שולחת לכפתור אירוע `CanExecuteChanged` — והכפתור נדלק או נכבה אוטומטית (בלי צורך ב-`IsEnabled` ידני ב-XAML)!
4. **הגנת `IsLoading` עם `try / finally`:**  
   מונעת לחיצות כפולות ומפעילה את ה-`ActivityIndicator` בזמן העבודה מול המסד (`if (IsLoading) return;`).
5. **קריאה ל-`_databaseService` ועדכון `ObservableCollection<T>`:**  
   מנקים את האוסף (`Teachers.Clear()`) ומוסיפים בלולאת `foreach` את הפריטים החדשים (`Teachers.Add(...)`) כך שה-`CollectionView` מתרענן אוטומטית.
6. **ניקוי שדות קלט ורענון הרשימה:**  
   לאחר `Save` או `Delete`, מאפסים שדות קלט וקוראים מחדש ל-`await Load...Async()`.

---

## חלק 3: דוגמה מלאה מקצה לקצה — `TeachersViewModel.cs` (מסך המורים)

לפניכם המימוש השלם של **`TeachersViewModel.cs`** הכולל את כל 6 הצעדים (הצהרת `ICommand`, אתחול בבנאי, `CanExecute`, `ChangeCanExecute` ב-Setters, `Command<Teacher>` למחיקה, וטעינת קשר `1:N` עם `includeCourses: true`).

### שדות, תכונות ופעולות ב-`TeachersViewModel`

| רכיב (`Member`) | סוג (`Field / Property / Command / Method`) | תפקיד במחלקה |
| :--- | :--- | :--- |
| `_databaseService` | `Field` (`readonly IDatabaseService`) | תלות שירות המסד המוזרקת דרך הבנאי (DI). |
| `Teachers` | `Property` (`ObservableCollection<Teacher>`) | אוסף המורים המקושר ל-`CollectionView` במסך (מעדכן UI אוטומטית). |
| `NewFullName` / `NewEmail` / `NewDepartment` | `Properties` (`string`) | שדות קלט לטופס הוספת מורה; ה-Setters של `NewFullName` ו-`NewEmail` מפעילים `ChangeCanExecute()`. |
| `LoadTeachersCommand` / `AddTeacherCommand` / `DeleteTeacherCommand` | `Properties` (`ICommand`) | פקודות ה-MVVM המקושרות לכפתורים ולרענון ב-`TeachersPage.xaml`. |
| `CanAddTeacher()` | `private Method` (`bool`) | תנאי ה-`CanExecute` שמפעיל את כפתור ההוספה רק כששם מלא ואימייל מולאו. |
| `LoadTeachersAsync()` / `AddTeacherAsync()` / `DeleteTeacherAsync(Teacher?)` | `async Methods` | קריאות אסינכרוניות לשירות המסד עם הגנת `IsLoading` ורענון הרשימה. |

> 🟡 **מקרא צבעים בקוד:** **השורות המודגשות בצהוב** הן השורות שאתם מוסיפים ומשלימים בשלב 5 (לעומת השורות על רקע רגיל שכבר מוכנות עבורכם ב-`main`)!

<pre class="code-diff" dir="ltr"><code>public class TeachersViewModel : BaseViewModel
{
    private readonly IDatabaseService _databaseService;
    private string _newFullName = string.Empty;
    private string _newEmail = string.Empty;
    private string _newDepartment = "מדעי המחשב";

    public ObservableCollection&lt;Teacher&gt; Teachers { get; } = new();

    public string NewFullName
    {
        get =&gt; _newFullName;
        set
        {
            if (_newFullName == value) return;
            _newFullName = value;
            OnPropertyChanged();
<mark>            // NewFullName מופיע בתנאי CanAddTeacher -&gt; לכן חובה לקרוא כאן ל-ChangeCanExecute!</mark>
<mark>            ((Command)AddTeacherCommand).ChangeCanExecute();</mark>
        }
    }

    public string NewEmail
    {
        get =&gt; _newEmail;
        set
        {
            if (_newEmail == value) return;
            _newEmail = value;
            OnPropertyChanged();
<mark>            // NewEmail מופיע בתנאי CanAddTeacher -&gt; לכן חובה לקרוא כאן ל-ChangeCanExecute!</mark>
<mark>            ((Command)AddTeacherCommand).ChangeCanExecute();</mark>
        }
    }

<mark>    // 1. הצהרת מצביעי הפקודות מטיפוס ICommand (השמות זהים ל-Binding ב-TeachersPage.xaml!)</mark>
<mark>    public ICommand LoadTeachersCommand { get; }</mark>
<mark>    public ICommand AddTeacherCommand { get; }</mark>
<mark>    public ICommand DeleteTeacherCommand { get; }</mark>

    public TeachersViewModel(IDatabaseService databaseService)
    {
        _databaseService = databaseService;
        Title = "ניהול סגל מורים";

<mark>        // 2. אתחול הפקודות בבנאי</mark>
<mark>        LoadTeachersCommand = new Command(async () =&gt; await LoadTeachersAsync());</mark>
<mark>        AddTeacherCommand = new Command(async () =&gt; await AddTeacherAsync(), CanAddTeacher);</mark>
<mark>        DeleteTeacherCommand = new Command&lt;Teacher&gt;(async (teacher) =&gt; await DeleteTeacherAsync(teacher));</mark>
    }

    // 3. תנאי CanExecute: פעיל רק כשיש שם מלא וגם אימייל
    private bool CanAddTeacher() =&gt;
        !string.IsNullOrWhiteSpace(NewFullName) &amp;&amp; !string.IsNullOrWhiteSpace(NewEmail);

    // 4. טעינת המורים כולל הקורסים שלהם (קשר 1:N)
    public async Task LoadTeachersAsync()
    {
<mark>        if (IsLoading) return;</mark>
<mark>        try</mark>
<mark>        {</mark>
<mark>            IsLoading = true;</mark>
<mark>            var list = await _databaseService.GetTeachersAsync();</mark>
<mark>            Teachers.Clear();</mark>
<mark>            foreach (var item in list)</mark>
<mark>            {</mark>
<mark>                var fullTeacher = await _databaseService.GetTeacherByIdAsync(item.Id, includeCourses: true);</mark>
<mark>                Teachers.Add(fullTeacher ?? item);</mark>
<mark>            }</mark>
<mark>        }</mark>
<mark>        finally</mark>
<mark>        {</mark>
<mark>            IsLoading = false;</mark>
<mark>        }</mark>
    }

    private async Task AddTeacherAsync()
    {
<mark>        if (!CanAddTeacher()) return;</mark>
<mark>        var teacher = new Teacher</mark>
<mark>        {</mark>
<mark>            FullName = NewFullName.Trim(),</mark>
<mark>            Email = NewEmail.Trim(),</mark>
<mark>            Department = NewDepartment.Trim()</mark>
<mark>        };</mark>
<mark>        await _databaseService.SaveTeacherAsync(teacher);</mark>
<mark>        NewFullName = string.Empty;</mark>
<mark>        NewEmail = string.Empty;</mark>
<mark>        await LoadTeachersAsync();</mark>
    }

    private async Task DeleteTeacherAsync(Teacher? teacher)
    {
<mark>        if (teacher == null) return;</mark>
<mark>        await _databaseService.DeleteTeacherAsync(teacher);</mark>
<mark>        await LoadTeachersAsync();</mark>
    }
}</code></pre>

![צילום חי מ-Android Emulator (MAUI DevFlow) — מסך המורים TeachersPage](../Images/TeachersPage-live.png)

---

## חלק 4: מדריך יישומי שלב-אחר-שלב — איך מממשים דפדוף (`Pagination`) ב-`StudentsViewModel`?

התבוננו בצילום החי של מסך התלמידים (`StudentsPage`) למטה: שימו לב שבשורת הדפדוף כתוב **"עמוד 1 מתוך 2 (סה"כ 6 תלמידים)"**, הכפתור **`◀ קודם`** כבוי (אפור) כי אנחנו בעמוד הראשון, והכפתור **`הבא ▶`** דלוק (סגול) כי יש עמוד שני!

![צילום חי מ-Android Emulator (MAUI DevFlow) — מסך התלמידים ודפדוף StudentsPage](../Images/StudentsPage-live.png)

### כך מממשים דפדוף מלא ב-4 צעדים ברורים בתוך `StudentsViewModel.cs`:

### שדות, תכונות ופעולות ב-`StudentsViewModel` (מנגנון הדפדוף)

| רכיב (`Member`) | סוג (`Field / Property / Command`) | תפקיד במנגנון הדפדוף |
| :--- | :--- | :--- |
| `_pageSize` | `Field` (`const int = 5`) | מספר התלמידים המוצגים בכל עמוד בודד. |
| `CurrentPage` | `Property` (`int`) | מספר העמוד הנוכחי (מתחיל ב-`1`); ה-Setter מרענן `PageInfo` ופקודות הדפדוף. |
| `TotalStudents` | `Property` (`int`) | המספר הכולל של התלמידים במסד (מ-`GetStudentsCountAsync()`). |
| `TotalPages` | `Property` (`int`, מחושב) | `Math.Max(1, (int)Math.Ceiling((double)TotalStudents / _pageSize))`. |
| `PageInfo` | `Property` (`string`, מחושב) | מחרוזת הסטטוס המוצגת למשתמש (`"עמוד 1 מתוך 2 (סה\"כ 6 תלמידים)"`). |
| `NextPageCommand` / `PrevPageCommand` | `Properties` (`ICommand`) | פקודות הניווט בין עמודים עם תנאי `CanExecute` אוטומטיים. |

#### שלב א' — מיפוי תנאי ה-`CanExecute` והיכן לשים `ChangeCanExecute()`:
| פקודה | תנאי `CanExecute` | מתי התנאי משתנה? | באילו Setters חובה לקרוא ל-`ChangeCanExecute()`? |
| :--- | :--- | :--- | :--- |
| **`NextPageCommand`** | `() => CurrentPage < TotalPages` | כשהעמוד משתנה **או** כשמספר התלמידים הכולל משתנה (הוספה/מחיקה) | ב-Setter של **`CurrentPage`** וב-Setter של **`TotalStudents`**! |
| **`PrevPageCommand`** | `() => CurrentPage > 1` | כשהעמוד משתנה **או** כשהטבלה מתרוקנת | ב-Setter של **`CurrentPage`** וב-Setter של **`TotalStudents`**! |

#### שלב ב' — אתחול שתי הפקודות בבנאי:
```csharp
NextPageCommand = new Command(async () => await NextPageAsync(), () => CurrentPage < TotalPages);
PrevPageCommand = new Command(async () => await PrevPageAsync(), () => CurrentPage > 1);
```

#### שלב ג' — חישוב ה-`skip` ושליפת העמוד הנוכחי בתוך `LoadStudentsAsync()`:
1. שולפים תחילה את סך כל התלמידים: `TotalStudents = await _databaseService.GetStudentsCountAsync();` (ה-Setter יעדכן אוטומטית את `TotalPages`, את `PageInfo`, ואת מצב הכפתורים `NextPageCommand` / `PrevPageCommand`!).
2. מחשבים כמה רשומות לדלג (`skip`):
   - עמוד 1: `(1 - 1) * 5 = 0` ➡️ לוקח רשומות 1–5.
   - עמוד 2: `(2 - 1) * 5 = 5` ➡️ מדלג על 5 הראשונות ולוקח את השאר!
   ```csharp
   int skip = (CurrentPage - 1) * _pageSize;
   var list = await _databaseService.GetStudentsAsync(skip, _pageSize);
   ```
3. מנקים את `Students` וממלאים בלולאת `foreach`.

#### שלב ד' — מימוש `NextPageAsync()` ו-`PrevPageAsync()`:
```csharp
private async Task NextPageAsync()
{
    if (CurrentPage < TotalPages)
    {
        CurrentPage++;          // ה-Setter מעדכן PageInfo ומפעיל ChangeCanExecute!
        await LoadStudentsAsync();
    }
}

private async Task PrevPageAsync()
{
    if (CurrentPage > 1)
    {
        CurrentPage--;
        await LoadStudentsAsync();
    }
}
```

---

## חלק 5: ✍️ משימתכם המעשית בשלב 5 — השלמת 3 ה-ViewModels הנותרים

לאחר שהטמעתם את `TeachersViewModel` (חלק 3) ואת מנגנון הדפדוף ב-`StudentsViewModel` (חלק 4), **ממשו באופן דומה** את שאר הפקודות ב-3 ה-ViewModels:

### 1. `StudentsViewModel.cs` (השלמה)
- אתחלו בבנאי את `LoadStudentsCommand`, `AddStudentCommand` (עם `CanAddStudent` — בדקו באילו Setters כבר נקרא `ChangeCanExecute()`!), ו-`DeleteStudentCommand` (`Command<Student>`).
- ממשו את `AddStudentAsync()`, את `DeleteStudentAsync(Student? student)` (כולל איפוס `SelectedStudent` ו-`SelectedStudentTranscript` אם נמחק התלמיד הנבחר), ואת `LoadTranscriptForStudentAsync(int studentId)` הקוראת ל-`GetStudentTranscriptAsync` ול-`GetTotalCreditsForStudentAsync`.

### 2. `CoursesViewModel.cs` (מסך הקורסים)
- אתחלו את `LoadCoursesCommand`, `AddCourseCommand` (עם `CanAddCourse`: דורש גם `NewCourseTitle` וגם `SelectedTeacher != null`!), ו-`DeleteCourseCommand` (`Command<Course>`).
- ב-`LoadCoursesAsync()`: טענו תחילה את המורים (`GetTeachersAsync()`) לתוך `Teachers` (עבור ה-`Picker`), ואז את הקורסים עם קשרים (`GetCoursesAsync(includeRelations: true)`) לתוך `Courses`.
- ב-`AddCourseAsync()`: צרו `Course` חדש עם **`TeacherId = SelectedTeacher!.Id`**, שמרו ב-`SaveCourseAsync`, נקו שדות ורעננו.

![צילום חי מ-Android Emulator (MAUI DevFlow) — מסך הקורסים CoursesPage](../Images/CoursesPage-live.png)

### 3. `ReportsViewModel.cs` (מסך הדוחות)
- אתחלו את `LoadReportsCommand`, `SeedDataCommand`, `ClearDataCommand`.
- ב-`LoadReportsAsync()`: קראו ל-`GetCourseGradeSummariesAsync()` ול-`GetStudentDistributionByGradeLevelAsync()`, מלאו את `CourseSummaries` ואת `GradeDistributions`, ועדכנו את `StatusMessage`.
- **טיפ חשוב ב-`SeedDataAsync()`!** ודאו ש-`IsLoading = false;` מתבצע (בבלוק `finally`) **לפני** הקריאה ל-`await LoadReportsAsync();` — אחרת `LoadReportsAsync()` יראה ש-`IsLoading` עדיין `true` וייצא מיד בלי לרענן את המסך!

![צילום חי מ-Android Emulator (MAUI DevFlow) — מסך הדוחות ReportsPage](../Images/ReportsPage-live.png)

---

### ✅ בדיקה עצמית בסיום שלב 5:
1. בצעו **Build Solution** וודאו שאין שגיאות קומפילציה.
2. הפעילו את האפליקציה באמולטור Android (או Windows), היכנסו ללשונית **דוחות**, לחצו **צור נתוני הדגמה (Seed)** ובדקו שכל 4 הלשוניות מתמלאות בנתונים חיים!
3. הריצו את כל בדיקות היחידה ב-**Test Explorer** (Visual Studio) או ב-**Unit Tests** (Rider) וודאו שכולן עוברות בירוק.
4. להשוואה מול הפתרון המוכן: `git checkout step-05-di-and-viewmodels`.

## מקורות רשמיים
- .NET MAUI Dependency Injection: https://learn.microsoft.com/en-us/dotnet/maui/fundamentals/dependency-injection?view=net-maui-10.0
- .NET MAUI Data Binding & Commanding: https://learn.microsoft.com/en-us/dotnet/maui/fundamentals/data-binding/commanding?view=net-maui-10.0

עברו לשלב האחרון: [06-Testing-And-Verification.pdf](./06-Testing-And-Verification.pdf).
