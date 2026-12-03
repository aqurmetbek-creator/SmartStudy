# SmartStudy → Power BI: есеп (report) жасау нұсқаулығы

Мақсат: SmartStudy қосымшасындағы тапсырмалар деректерін Power BI Desktop-қа жүктеп, диаграммалары бар **есеп (report)** жасау.

```
SmartStudy (Flask + SQLite)  →  tasks.csv  →  Power BI Desktop  →  SmartStudy_Report.pbix  →  PDF / скриншот
```

> **Маңызды:** Power BI Desktop — тек **Windows** бағдарламасы. Mac-та болсаңыз, университет аккаунтымен app.powerbi.com сайтын (Power BI Service) қолданыңыз немесе Windows компьютерде орындаңыз.

---

## 1-қадам. Power BI Desktop орнату

Microsoft Store-дан "Power BI Desktop" деп іздеп тегін орнатыңыз (немесе powerbi.microsoft.com сайтынан).

## 2-қадам. Деректерді дайындау (CSV алу)

Базада бастапқыда тапсырма аз, сондықтан алдымен демо-деректер қосыңыз. Жоба папкасында терминал ашыңыз:

```bash
# 1) Қосымшаны бір рет іске қосып, тіркеліп қойыңыз (python app.py), содан кейін:
python powerbi/seed_demo_data.py        # 30 демо-тапсырма қосады
python powerbi/export_for_powerbi.py    # powerbi/data/tasks.csv жасайды
```

Демо-деректерді кейін өшіру: `python powerbi/seed_demo_data.py --remove`

**Балама жол:** қосымшада "Аналитика" бетін ашып, **"Power BI үшін CSV жүктеу"** батырмасын басыңыз (тек өз тапсырмаларыңыз жүктеледі).

> Папкада дайын `powerbi/data/tasks.csv` бар (2 нақты + 30 демо тапсырма), сондықтан Power BI-ды бірден бастай аласыз.

## 3-қадам. Деректерді Power BI-ға жүктеу

1. Power BI Desktop → **Home → Get data → Text/CSV**.
2. `powerbi/data/tasks.csv` файлын таңдаңыз.
3. Ашылған терезеде **File Origin = 65001: Unicode (UTF-8)** болуы керек. Әйтпесе қазақ әріптері "???" болып көрінеді.
4. **Transform Data** басыңыз (Power Query ашылады).
5. Бағандар түрін тексеріңіз (баған атауының сол жағындағы белгіні басып өзгертесіз):

| Баған | Түрі |
|---|---|
| task_id, priority_order | Whole Number |
| deadline, created_at | Date/Time |
| deadline_date, created_date | Date |
| қалғандары | Text |

6. **Close & Apply**. Оң жақта `tasks` кестесі пайда болады.

## 4-қадам. Маңыздылықты дұрыс ретке қою

Әліпби бойынша High → Low → Medium болып кетпеуі үшін:

1. Оң жақ **Data** панелінде `tasks[priority]` бағанын таңдаңыз.
2. Жоғарыдағы **Column tools → Sort by column → priority_order**.

Енді диаграммада реті Low → Medium → High болады.

## 5-қадам. DAX: есептелетін баған және көрсеткіштер (measures)

**Home → New column** (бір рет):

```DAX
Days Left = DATEDIFF(TODAY(), tasks[deadline_date], DAY)
```

**Home → New measure** (әрқайсысын бөлек жасаңыз):

```DAX
Total Tasks = COUNTROWS(tasks)
```
```DAX
Completed Tasks = CALCULATE([Total Tasks], tasks[status] = "Completed")
```
```DAX
Pending Tasks = CALCULATE([Total Tasks], tasks[status] = "Pending")
```
```DAX
Completion Rate = DIVIDE([Completed Tasks], [Total Tasks], 0)
```
```DAX
Overdue Tasks =
CALCULATE(
    [Total Tasks],
    FILTER(tasks, tasks[status] = "Pending" && tasks[deadline] < NOW())
)
```

`Completion Rate` measure-ін таңдап, **Measure tools → Format → Percentage** қойыңыз.

## 6-қадам. Диаграммалар (есеп беті)

Report view (сол жақтағы бірінші белгі) → оң жақ **Visualizations** панелінен визуал таңдап, **Data** панелінен өрістерді сүйреп апарыңыз.

| № | Визуал | Өрістер | Не көрсетеді |
|---|---|---|---|
| 1 | **Card** ×5 | `Total Tasks`, `Completed Tasks`, `Pending Tasks`, `Overdue Tasks`, `Completion Rate` | Негізгі көрсеткіштер (KPI) |
| 2 | **Donut chart** | Legend: `status` · Values: `Total Tasks` | Орындалған/орындалмаған үлесі |
| 3 | **Stacked bar chart** | Y-axis: `subject` · X-axis: `Total Tasks` · Legend: `status` | Пәндер бойынша жүктеме |
| 4 | **Clustered column chart** | X-axis: `priority` · Y-axis: `Total Tasks` | Маңыздылық бойынша бөлініс |
| 5 | **Line chart** | X-axis: `deadline_date` · Y-axis: `Total Tasks` | Мерзімдер динамикасы |
| 6 | **Table** | `subject`, `title`, `priority`, `deadline`, `status`, `Days Left` | Тапсырмалар тізімі |
| 7 | **Slicer** ×3 | `status`, `subject`, `priority` | Сүзгілер |
| 8 | **Slicer** (Between) | `deadline_date` | Мерзім аралығы |

Кеңестер:
- Line chart-та X осіне `deadline_date` қойғанда **Date Hierarchy** орнына өрістің өзін таңдаңыз (өріс атының жанындағы көрсеткіні басып, "deadline_date" таңдаңыз).
- Ағымдағы көрсеткішті қосымша көрсеткіңіз келсе: **Gauge** визуалы, Value = `Completion Rate`.
- Slicer-де бір мәнді басып көріңіз: барлық диаграммалар бірден сүзіледі, бұл Power BI-дың негізгі артықшылығы.

## 7-қадам. Безендіру

1. **Insert → Text box**: "SmartStudy — Тапсырмалар аналитикасы" тақырыбын қосыңыз.
2. **View → Themes**: көлеңкелі тақырып (мысалы, Dark) қосымшаның стиліне жақын.
3. Әр визуалдың **Format → Title** бөлімінде қазақша атау беріңіз (мысалы, "Пәндер бойынша").
4. Қосымша бет қосу: төменгі "+" → "Деректер кестесі" беті (тек Table + Slicer).

## 8-қадам. Сақтау және экспорт

- **File → Save as** → `SmartStudy_Report.pbix` (мұғалімге осы файлды беріңіз).
- **File → Export → Export to PDF** → есепке қосуға арналған PDF.
- Есепке (отчетқа) скриншот қосу үшін: бүкіл бет, әр диаграмма, DAX формулалары, Power Query терезесі.

## 9-қадам. Деректі жаңарту

Қосымшада жаңа тапсырмалар қосқаннан кейін:

```bash
python powerbi/export_for_powerbi.py
```

Содан кейін Power BI-да **Home → Refresh** басыңыз. Диаграммалар жаңарады.

---

## Жиі кездесетін қателер

| Қате | Шешімі |
|---|---|
| Қазақ әріптері "???" болып көрінеді | Text/CSV терезесінде **File Origin = 65001: UTF-8** таңдаңыз |
| `deadline_date` күн емес, мәтін болып қалды | Power Query-де бағанның түрін **Date** етіп өзгертіңіз (Using Locale → English (United States)) |
| `Overdue Tasks` = 0 | Демо-деректерді қайта жасаңыз (`--remove`, содан кейін seed), себебі мерзімдер бүгінгі күнге қатысты есептеледі |
| Файл табылмады (Refresh кезінде) | Power Query → Data source settings → файлдың жаңа жолын көрсетіңіз |

## Қосымша: тікелей SQLite базасына қосылу (міндетті емес)

SQLite ODBC драйверін орнатып (Ch. Werner SQLite ODBC Driver), Power BI-да **Get data → ODBC** арқылы `instance/smartstudy.db` файлына қосылуға болады. Бірақ бұл жағдайда `users` кестесіндегі құпия сөз хештері де көрінеді, сондықтан CSV жолы қауіпсіз әрі қарапайым.
