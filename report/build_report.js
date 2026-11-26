const fs = require("fs");
const D = require("docx");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType,
  HeadingLevel, WidthType, ShadingType, BorderStyle, LevelFormat, PageBreak, Footer, PageNumber } = D;
const data = JSON.parse(fs.readFileSync("data.json", "utf8"));
const FONT = "Times New Roman";
const W = 9026; // A4 content width in DXA (1 inch margins)
const ROOT = "..";

const t = (text, o = {}) => new TextRun({ text, font: FONT, size: 24, ...o });
const p = (text, o = {}) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 120, line: 300 },
  children: Array.isArray(text) ? text : [t(text)], ...o });
const h1 = (x) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: x, font: FONT, bold: true, size: 28 })] });
const h2 = (x) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: x, font: FONT, bold: true, size: 24 })] });
const bullets = (arr) => arr.map(x => new Paragraph({ numbering: { reference: "b", level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 60 }, children: [t(x)] }));
const numbered = (arr) => arr.map(x => new Paragraph({ numbering: { reference: "n", level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 60 }, children: [t(x)] }));
const center = (text, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [t(text, o)] });
const pb = () => new Paragraph({ children: [new PageBreak()] });
const caption = (x) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [t(x, { italics: true, size: 22 })] });
const note = (x) => new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { before: 60, after: 160 },
  shading: { type: ShadingType.CLEAR, fill: "FFF7E0" }, border: { left: { style: BorderStyle.SINGLE, size: 12, color: "E0A800", space: 6 } },
  children: [t(x, { size: 22 })] });
const code = (txt) => txt.split("\n").map(line => new Paragraph({ spacing: { after: 0 },
  shading: { type: ShadingType.CLEAR, fill: "F2F2F2" },
  children: [new TextRun({ text: line || " ", font: "Consolas", size: 17 })] }));

function img(path, wInch, hInch) {
  const buf = fs.readFileSync(`${ROOT}/${path}`);
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 },
    children: [new ImageRun({ type: "png", data: buf, transformation: { width: wInch * 96, height: hInch * 96 },
      altText: { title: path, description: path, name: path } })] });
}
const border = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const borders = { top: border, bottom: border, left: border, right: border };
function table(cols, rows, widths, fs_ = 19) {
  const total = widths.reduce((a, b) => a + b, 0);
  const cell = (txt, w, head) => new TableCell({ borders, width: { size: w, type: WidthType.DXA },
    shading: head ? { type: ShadingType.CLEAR, fill: "D9E2F3" } : undefined,
    margins: { top: 50, bottom: 50, left: 80, right: 80 },
    children: [new Paragraph({ alignment: AlignmentType.LEFT, children: [new TextRun({ text: String(txt), font: FONT, size: fs_, bold: head })] })] });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: cols.map((c, i) => cell(c, widths[i], true)) }),
      ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false)) }))] });
}
const sp = () => new Paragraph({ spacing: { after: 120 }, children: [] });
const placeholderShot = (label) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 200 },
  border: { top: border, bottom: border, left: border, right: border },
  children: [t(`[ Insert screenshot: ${label} ]`, { italics: true, color: "777777" })] });

const cleanR = data.clean, perf = data.perf.rows;
const get = (n, s, col) => perf.find(r => r[0] === String(n) && r[1] === s)[data.perf.cols.indexOf(col)];
const tot = Object.fromEntries(data.totals.rows.map(r => [r[0], r]));
const c = [];

// ---------------- 1 cover
c.push(center("M.Sc. IT (Artificial Intelligence) – Semester 1", { bold: true, size: 28 }), sp(),
  center("DATA ENGINEERING – TINY PROJECT REPORT", { bold: true, size: 32 }), sp(),
  center("Open-Source vs Proprietary Data Engineering Stack", { bold: true, size: 36 }),
  center("Case Study: College Student Academic Data Management System", { italics: true }), sp());
c.push(table(["Field", "Details"], [
  ["Course", "Data Engineering"], ["Semester", "1st"], ["Programme", "M.Sc. IT – Artificial Intelligence"],
  ["Group Name / No.", "Damn-duo / Group 12"], ["Project Title", "Open-Source vs Proprietary Data Engineering Stack"],
  ["Faculty Name", "[Faculty Name]"], ["Academic Year", "[Academic Year]"], ["Submission Date", "[Submission Date]"]], [2800, 6226], 22));
c.push(sp(), p([t("Group Members", { bold: true })]));
c.push(table(["Sr No", "Enrollment No", "Student Name", "Programme", "GitHub Profile", "Role"], [
  ["1", "26PG100127", "[Student Name 1]", "M.Sc. IT (AI)", "[GitHub profile link]", "[Role]"],
  ["2", "26PG100097", "[Student Name 2]", "M.Sc. IT (AI)", "[GitHub profile link]", "[Role]"]], [700, 1500, 1800, 1500, 1926, 1600], 20));
c.push(pb());

// ---------------- 2 exec summary
const exec = `This project studies a College Student Academic Data Management System, where a college must process, clean, store and analyse thousands of student records. The data-engineering problem is to choose between an open-source stack (Python, Pandas, SQLite/PostgreSQL, Apache Airflow, Metabase) and a proprietary stack (Azure Data Factory, Azure SQL Database, Power BI). Because no paid Azure subscription was available, the proprietary stack was simulated locally in Python; no Azure service was deployed or tested. A Python prototype generates 1,000 synthetic student records with deliberate errors, cleans them to ${cleanR.rows_after} valid records, stores them in SQLite and answers analytical SQL queries. A cost model with editable assumptions and a performance test on 1,000 to 50,000 records compare the two stacks. Under our assumptions, the open-source stack costs about $${Number(tot["Open-Source"][2]).toLocaleString()} per year against $${Number(tot["Proprietary"][2]).toLocaleString()} for the proprietary stack, and it was faster in the local prototype (${get(50000, "Open-Source", "Total_Time_s")} s versus ${get(50000, "Proprietary", "Total_Time_s")} s for 50,000 records). These are estimates and simulation timings, not vendor results. The best choice depends on institution size, staff skills and support needs.`;
console.log("Executive summary words:", exec.split(/\s+/).length);
c.push(h1("2. Executive Summary"), p(exec));

// ---------------- 3 case study
c.push(h1("3. Case Study / Problem Statement"),
  p([t("Domain: ", { bold: true }), t("Education (college academic administration).")]),
  p([t("Real-world scenario: ", { bold: true }), t("A college maintains thousands of student records containing Student ID, Student Name, Department, Semester, Subject, Marks, Attendance and Academic Year. Staff need to clean this data, store it safely and analyse results such as department performance and low attendance.")]),
  p([t("Problem definition: ", { bold: true }), t("Which technology stack – open-source or proprietary – is more suitable for building the data pipeline, when compared on licensing, infrastructure, technical support, interoperability, scalability, cost and performance?")]),
  p([t("Why data engineering is needed: ", { bold: true }), t("Raw student data contains missing values, duplicates, invalid numbers and inconsistent department names. A planned architecture (ingestion, cleaning, storage, analytics, reporting) is required so that results are reliable, repeatable and able to grow with the number of students.")]),
  p([t("Expected outcome: ", { bold: true }), t("A working Python prototype, a cost model, performance results, a dashboard and a justified recommendation that explains the trade-offs.")]));

// ---------------- 4 objectives
c.push(h1("4. Objectives"), ...numbered([
  "To select an open-source and a proprietary technology stack for the student-data problem.",
  "To design and draw the architecture of both stacks and a side-by-side comparison.",
  "To implement a Python prototype for data generation, cleaning, processing, storage and querying.",
  "To compare the stacks on licensing, infrastructure, support, interoperability, scalability, cost and performance.",
  "To validate the work with executable test cases and document the trade-offs and a recommendation."]));

// ---------------- 5 syllabus mapping
c.push(h1("5. Syllabus Mapping and Justification"),
  p("The table maps project activities to Data Engineering topics. The exact unit numbers must be filled from the official syllabus."),
  table(["Project activity", "Data Engineering topic", "Unit"], [
    ["Architecture diagrams, data flow", "Data architecture and pipeline design", "[Unit No.]"],
    ["Technology stack selection", "Technology selection: open-source vs proprietary", "[Unit No.]"],
    ["Data generation and cleaning", "Data ingestion, quality and transformation", "[Unit No.]"],
    ["SQLite tables and SQL queries", "Structured storage and querying", "[Unit No.]"],
    ["Cost model", "Cost estimation and total cost of ownership", "[Unit No.]"],
    ["Performance test", "Scalability and processing time", "[Unit No.]"],
    ["Dashboard", "Analytics and reporting layer", "[Unit No.]"]], [3300, 4226, 1500]),
  sp(), p("Justification: the project is not only a programming exercise. It states the problem, data source, architecture, technology choice, implementation, testing, results and conclusion, as required by the course guidelines."));

// ---------------- 6 design
c.push(h1("6. System Design and Architecture"),
  p("Data flow for both stacks: source (CSV) → ingestion → cleaning/processing → storage → analytics → reporting."),
  h2("6.1 Open-Source Architecture"), img("diagrams/open_source_architecture.png", 6.2, 1.75), caption("Figure 1: Open-source architecture (Stack A)"),
  table(["Component", "Simple explanation"], [
    ["Student CSV dataset", "The file holding raw student records."],
    ["Python ingestion", "Python code reads the CSV file into memory."],
    ["Pandas cleaning", "Pandas fixes missing values, duplicates, invalid values and spelling differences."],
    ["PostgreSQL / SQLite", "A database stores clean data in tables. SQLite is used here because it needs no installation; PostgreSQL is the production choice."],
    ["SQL analytics", "SQL queries calculate averages, rankings and attendance lists."],
    ["Dashboard (Metabase / Streamlit)", "Charts and tables for staff. Metabase is a reporting option; Streamlit is used in this prototype."],
    ["Apache Airflow", "A scheduler that would run the pipeline daily (architecture level only, not executed)."]], [2800, 6226]),
  h2("6.2 Proprietary Architecture (simulated)"), img("diagrams/proprietary_architecture.png", 6.2, 1.5), caption("Figure 2: Proprietary architecture (Stack B) – simulated"),
  table(["Component", "Simple explanation"], [
    ["Azure Data Factory", "A cloud service that moves data between systems on a schedule. Simulated by batch reading and staging files."],
    ["Azure data transformation", "Cloud processing of the data. Simulated by cleaning the staged batches."],
    ["Azure SQL Database", "A managed cloud database. Simulated by a separate local SQLite database loaded in batches."],
    ["Power BI", "Microsoft's reporting tool. Described at architecture level only; not used."]], [2800, 6226]),
  note("Simulation notice: no Azure service was deployed, used or tested. All Stack B results in this report come from a local Python simulation."),
  h2("6.3 Comparison Architecture"), img("diagrams/comparison_architecture.png", 6.2, 2.7), caption("Figure 3: Side-by-side architecture comparison"),
  h2("6.4 Justification and Considerations"), ...bullets([
    "Scalability: the open-source stack scales by adding or upgrading servers; the managed stack scales through the provider's tiers.",
    "Fault tolerance: managed services include built-in backup options; the open-source stack needs backups configured by staff.",
    "Cost: licence fees are zero for open-source tools, but staff time is a cost; managed services add subscription charges.",
    "Speed: measured only in the local prototype (Section 9).",
    "Interoperability: open formats (CSV, SQL, Python) work with many tools; the proprietary stack integrates tightly with other Microsoft tools."]));

// ---------------- 7 dataset
c.push(h1("7. Dataset and Data Generation"),
  p("The dataset is synthetic (generated with Python and NumPy using a fixed random seed of 42, so results are reproducible). It has 1,000 raw records, 8 columns and realistic Indian names. Marks are generated between 0 and 100 and attendance between 40 and 100. To demonstrate cleaning, the generator injects missing values, 30 exact duplicate rows, department-name variants (for example “Comp Sci”, “A.I.”) and a few invalid values (marks 105, attendance 110). The raw file is saved as data/raw/student_data.csv and the cleaned file as data/processed/cleaned_student_data.csv."),
  table(["Column", "Data type", "Purpose"], data.cols.rows, [1800, 1700, 5526]),
  sp(), p([t("Sample raw rows:", { bold: true })]),
  table(data.raw_head.cols, data.raw_head.rows, [1250, 1400, 1250, 850, 1650, 700, 950, 976], 16),
  h2("Data cleaning results (actual)"),
  table(["Cleaning step", "Count"], [
    ["Raw rows", cleanR.rows_before], ["Department spellings standardised", cleanR.department_values_standardized],
    ["Invalid marks (outside 0–100) removed", cleanR.invalid_marks], ["Invalid attendance (outside 0–100) removed", cleanR.invalid_attendance],
    ["Duplicate rows removed", cleanR.duplicates_removed], ["Rows dropped (essential value missing)", cleanR.rows_dropped_missing_essential],
    ["Attendance values filled with department median", cleanR.attendance_filled_with_median],
    ["Final cleaned rows", cleanR.rows_after], ["Missing values after cleaning", cleanR.missing_after]], [6000, 3026]));

// ---------------- 8 implementation
c.push(h1("8. Implementation and Python Code"),
  p("Tools: Python 3, Pandas, NumPy, Matplotlib, Plotly, SQLite (sqlite3 module) and Streamlit. The project has these main modules:"),
  table(["Module (file)", "Purpose"], [
    ["data_generator.py", "Generate synthetic records and inject errors"],
    ["data_cleaning.py", "Detect missing values; fix invalid values; remove duplicates; standardise names; set data types"],
    ["data_processing.py", "Averages, top students, attendance below 75%, department and semester results"],
    ["database_manager.py", "Create SQLite tables, insert data, run SQL queries"],
    ["cost_comparison.py", "Cost model with editable assumptions; qualitative comparison"],
    ["performance_testing.py", "Time both pipelines for 1,000 to 50,000 records"],
    ["charts.py, report_graphs.py, diagram_generator.py", "Plotly charts, Matplotlib graphs, architecture diagrams"],
    ["main.py, app.py", "Run the full pipeline; Streamlit dashboard"]], [3300, 5726]),
  h2("Key code snippets"),
  p("Standardising department names (data_cleaning.py):"), ...code(data.snip.clean), sp(),
  p("Finding students with attendance below 75% (data_processing.py):"), ...code(data.snip.proc), sp(),
  p("Cost estimation function (cost_comparison.py):"), ...code(data.snip.cost), sp(),
  p("Open-source pipeline timed with Python’s time module (performance_testing.py):"), ...code(data.snip.perf), sp(),
  h2("SQL storage and queries"),
  p("Two tables are created: students (student_id, student_name, department) and academic_records (record_id, student_id, semester, subject, marks, attendance, academic_year) with a foreign key and CHECK constraints. Five SQL queries are demonstrated: department-wise average marks, semester-wise average marks, top 10 students, students with attendance below 75%, and subject-wise pass percentage."),
  h2("How the proprietary stack is simulated"),
  p("The simulation copies the design of an Azure pipeline: (1) a copy activity reads the CSV in batches of 5,000 rows; (2) each batch is written to a staging file; (3) the batches are combined and cleaned; (4) data is loaded in batches into a separate database; and (5) the same SQL queries run as the reporting layer. A small assumed delay of 0.02 seconds per batch represents network latency. This delay is an assumption, not a measured Azure value."),
  placeholderShot("terminal output of python main.py"));

// ---------------- 9 results
const dept = data.dept;
c.push(h1("9. Results and Discussion"), h2("9.1 Student analytics (actual output)"),
  table(["Department", "Students", "Avg Marks", "Avg Attendance", "Highest", "Lowest"], dept.rows, [2000, 1100, 1300, 1700, 1300, 1626]),
  sp(), table(["Semester", "Students", "Avg Marks", "Avg Attendance"], data.sem.rows, [1800, 2000, 2500, 2726]),
  sp(), p("Commerce had the highest average marks in this synthetic dataset and Management the lowest, but the differences are small and come from random generation, so no real-world conclusion should be drawn about departments. The cleaned data has 81 students with average attendance below 75% (the file results/low_attendance_students.csv lists them)."),
  img("results/graphs/graph4_department_marks.png", 5.0, 3.0), caption("Figure 4: Department-wise average marks"),
  img("results/graphs/graph5_semester_performance.png", 5.0, 3.0), caption("Figure 5: Semester-wise student performance"),
  img("results/graphs/graph6_attendance_distribution.png", 5.0, 3.0), caption("Figure 6: Attendance distribution"),
  h2("9.2 Cost comparison (estimates)"),
  note("All cost values are illustrative planning assumptions chosen by the team, not official vendor prices or real expenses. Common workload for both stacks: 5,000 students, 250,000 records per year, 20 GB storage, 30 pipeline runs per month, 25 dashboard users, 3-year horizon, 85 INR per USD (editable)."),
  table(["Stack", "Category", "Monthly (USD)", "Yearly (USD)"], data.cost.rows, [2000, 3226, 1900, 1900]),
  sp(), table(["Stack", "Monthly USD", "Yearly USD", "3-year USD", "Yearly INR", "USD per student per year"], data.totals.rows, [1600, 1300, 1300, 1400, 1400, 2026]),
  sp(), p(`Under these assumptions the open-source stack is cheaper by about $${(tot["Proprietary"][2] - tot["Open-Source"][2]).toFixed(2)} per year. Its main cost is staff maintenance time ($2,400 per year), while the proprietary stack’s main cost is per-user licensing ($3,018 per year). If the number of users, hourly staff rate or price assumptions change, the result can change; the dashboard lets users edit every assumption and recalculate.`),
  img("results/graphs/graph1_total_cost.png", 4.6, 2.95), caption("Figure 7: Estimated total yearly cost"),
  img("results/graphs/graph3_cost_breakdown.png", 5.4, 3.05), caption("Figure 8: Estimated monthly cost breakdown by category"),
  h2("9.3 Performance comparison (local prototype)"),
  note("These are timings of local Python code measured on the student’s computer (average of 3 runs per size). They are prototype benchmarks and NOT a benchmark of deployed Azure services. Rows loaded are lower than the number generated because duplicates and invalid rows are removed during cleaning."),
  table(["Records", "Stack", "Ingest (s)", "Clean (s)", "Store (s)", "SQL (s)", "Assumed latency (s)", "Total (s)"],
    perf.map(r => [r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]]), [900, 1400, 950, 950, 950, 900, 1500, 1476], 18),
  sp(), p(`In the prototype the open-source pipeline finished faster for every size (for example ${get(50000, "Open-Source", "Total_Time_s")} s versus ${get(50000, "Proprietary", "Total_Time_s")} s at 50,000 records). This is mainly a result of how the simulation is built: the proprietary simulation adds batch staging files and an assumed per-batch delay, so it does extra work that the simple local pipeline does not do. The result therefore does not show that Azure is slower; real cloud performance depends on service tier, region, network and parallelism, and could not be measured here. Both pipelines grew roughly in proportion to data size.`),
  img("results/graphs/graph2_processing_time.png", 5.2, 3.1), caption("Figure 9: Processing time vs dataset size (local prototype)"),
  h2("9.4 Comparison on the seven criteria"),
  table(["Criteria", "Open-Source Stack", "Proprietary Stack (simulated)", "Basis"], data.cmp.rows, [1900, 2500, 2700, 1926], 18),
  p("The 1–5 scores are the team’s judgement for discussion, not measured values."),
  h2("9.5 Dashboard"), p("The Streamlit dashboard has nine sections with sidebar navigation, metric cards, filters, interactive Plotly charts and a cleaned-CSV download button."),
  placeholderShot("Dashboard – Project Overview"), placeholderShot("Dashboard – Cost Analysis with editable assumptions"), placeholderShot("Dashboard – Performance Analysis"),
  h2("9.6 Final recommendation"),
  table(["Institution", "Suggested direction", "Reason"], [
    ["Small college", "Open-source", "Low budget and small data; one server can be managed by existing staff."],
    ["Medium institution", "Open-source core, or hybrid", "Cost stays low; managed services can be added where staff time is limited."],
    ["Large university", "Proprietary / managed cloud, or hybrid", "Large data, many users, need for SLA support and high availability."]], [2000, 2700, 4326]),
  sp(), table(["", "Advantages", "Disadvantages"], [
    ["Open-source", "No licence fee; no vendor lock-in; high interoperability; full control", "Staff must manage servers, patches and backups; community support; scaling needs planning"],
    ["Proprietary", "Managed infrastructure; easier scaling; vendor support; integrated tools", "Recurring cost; vendor lock-in risk; less control; cost may rise with usage"]], [1600, 3713, 3713]),
  sp(), p("Neither stack is declared better in every case. The recommendation is based on a simulation and assumption-based costs, so a real institution should test a pilot and check official vendor prices before deciding."));

// ---------------- 10 testing
c.push(h1("10. Testing and Validation"), p("Twelve test cases were written in tests/test_project.py. The “Actual Output” column was generated by running the project code (python tests/test_project.py)."),
  table(["Test Case", "Input", "Expected Output", "Actual Output", "Status"], data.tests.rows, [1250, 1850, 2000, 2926, 1000], 16),
  sp(), p(`Result: ${data.tests.rows.filter(r => r[4] === "Pass").length} of ${data.tests.rows.length} test cases passed. During development, one test (TC04) first failed because the test expected the wrong number of rows; the cleaning code was correct, so the test expectation was corrected.`));

// ---------------- 11 github
c.push(h1("11. GitHub and Reproducibility"),
  p([t("GitHub repository link: ", { bold: true }), t("[Paste repository URL here]")]), p("How to run (Windows PowerShell):"),
  ...numbered(["Clone the repository: git clone <repository-url>", "Create and activate a virtual environment: python -m venv .venv ; .\\.venv\\Scripts\\Activate.ps1",
    "Install requirements: pip install -r requirements.txt", "Run the pipeline: python main.py", "Run tests: python -m pytest tests -v", "Start the dashboard: streamlit run app.py"]),
  p("Requirements file: requirements.txt (pandas, numpy, matplotlib, plotly, streamlit, pytest). A fixed random seed makes the dataset reproducible; timings will differ slightly on other computers."));

// ---------------- 12 contribution
c.push(h1("12. Individual Contribution"), p("To be completed by the group. The percentages must add up to 100%."),
  table(["Student Name", "Contribution (design / coding / documentation / presentation)", "Percentage"], [
    ["[Student Name 1] (26PG100127)", "[Describe contribution]", "[__ %]"], ["[Student Name 2] (26PG100097)", "[Describe contribution]", "[__ %]"]], [2800, 4626, 1600]));

// ---------------- 13 limitations
c.push(h1("13. Limitations and Future Scope"), h2("Limitations"), ...bullets([
  "Stack B is a local simulation; Azure Data Factory, Azure SQL Database and Power BI were not deployed or tested.",
  "SQLite is used instead of PostgreSQL; Apache Airflow and Metabase are described but not executed.",
  "The dataset is synthetic, so analytical findings are not real student results.",
  "Costs are assumptions; timings depend on the local computer and include an assumed latency.",
  "Qualitative scores (scalability, interoperability, maintenance) are team judgement."]),
  h2("Future scope"), ...bullets([
    "Deploy the pipeline on PostgreSQL with Airflow and Metabase, and on a trial Azure account, then compare real results.",
    "Replace assumed prices with current official prices (recording source and date).",
    "Test larger datasets, parallel processing and failure/recovery behaviour.",
    "Add data-quality monitoring and access control for student privacy."]));

// ---------------- 14 references
c.push(h1("14. References"), ...numbered([
  "Reis, J., & Housley, M. (2022). Fundamentals of Data Engineering. O’Reilly Media.",
  "Kleppmann, M. (2017). Designing Data-Intensive Applications. O’Reilly Media.",
  "pandas development team. pandas documentation. https://pandas.pydata.org/docs/ [Accessed: date to be filled].",
  "SQLite Consortium. SQLite documentation. https://www.sqlite.org/docs.html [Accessed: date to be filled].",
  "Apache Software Foundation. Apache Airflow documentation. https://airflow.apache.org/docs/ [Accessed: date to be filled].",
  "Metabase. Metabase documentation. https://www.metabase.com/docs/ [Accessed: date to be filled].",
  "Microsoft. Azure Data Factory, Azure SQL Database and Power BI documentation. https://learn.microsoft.com [Accessed: date to be filled].",
  "Streamlit Inc. Streamlit documentation. https://docs.streamlit.io [Accessed: date to be filled]."]));

// ---------------- 15 declaration
c.push(h1("15. Declaration"), p("We declare that this Tiny Project is our original work and has not been copied. All sources and GitHub links are properly mentioned. The proprietary stack was simulated locally and no Azure service was deployed or tested."),
  sp(), p("Signatures of Group Members:"), sp(), p("1. [Student Name 1] ____________________"), sp(), p("2. [Student Name 2] ____________________"));

const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 1 } }] },
  numbering: { config: [
    { reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: "n", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Open-Source vs Proprietary Data Engineering Stack – Group 12 – Page ", font: FONT, size: 18 }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 18 })] })] }) },
    children: c }] });
Packer.toBuffer(doc).then(b => { fs.writeFileSync("Project_Report.docx", b); console.log("written"); });
