const fs = require("fs");
const pptxgen = require("pptxgenjs");
const data = JSON.parse(fs.readFileSync("data.json", "utf8"));
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "Open-Source vs Proprietary Data Engineering Stack";
pres.author = "Group 12 - Damn-duo";
const NAVY = "1F3C88", GREEN = "2E8B57", BLUE = "2F6FDE", INK = "1B2A41", GREY = "5B6B7F", BG = "F5F7FA", WARN = "FFF7E0";
const F = "Calibri";
const perf = data.perf.rows, pc = data.perf.cols;
const get = (n, s, col) => Number(perf.find(r => r[0] === String(n) && r[1] === s)[pc.indexOf(col)]);
const tot = Object.fromEntries(data.totals.rows.map(r => [r[0], r]));
const cl = data.clean;

function base(title, notes) {
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };
  s.addShape(pres.ShapeType.rect, { x: 0, y: 0, w: 10, h: 0.85, fill: { color: NAVY }, line: { color: NAVY } });
  s.addText(title, { x: 0.5, y: 0.1, w: 9, h: 0.65, fontFace: F, fontSize: 26, bold: true, color: "FFFFFF", isTextBox: true, margin: 0, valign: "middle" });
  s.addText("Group 12 – Damn-duo · Data Engineering · M.Sc. IT (AI) Sem 1", { x: 0.5, y: 5.3, w: 7, h: 0.25, fontFace: F, fontSize: 9, color: GREY, isTextBox: true, margin: 0 });
  s.addNotes(notes);
  return s;
}
const bul = (arr, size = 16) => arr.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < arr.length - 1, paraSpaceAfter: 6 } }));
const warn = (s, text, y = 4.8) => {
  s.addShape(pres.ShapeType.rect, { x: 0.5, y, w: 9, h: 0.42, fill: { color: WARN }, line: { color: "E0A800", width: 0.75 } });
  s.addText(text, { x: 0.6, y, w: 8.8, h: 0.42, fontFace: F, fontSize: 11, color: "5C4500", isTextBox: true, margin: 0, valign: "middle" });
};

// 1 title
let s = pres.addSlide(); s.background = { color: NAVY };
s.addText("Open-Source vs Proprietary\nData Engineering Stack", { x: 0.6, y: 1.0, w: 8.8, h: 1.6, fontFace: F, fontSize: 38, bold: true, color: "FFFFFF", isTextBox: true, margin: 0 });
s.addText("Case study: College Student Academic Data Management System", { x: 0.6, y: 2.7, w: 8.8, h: 0.5, fontFace: F, fontSize: 18, color: "CFE0FF", isTextBox: true, margin: 0 });
s.addText("Group 12 – Damn-duo · Enrolment: 26PG100127, 26PG100097\nM.Sc. IT (Artificial Intelligence) · Semester 1 · Data Engineering\nFaculty: [Faculty Name]    Students: [Student Name 1], [Student Name 2]",
  { x: 0.6, y: 3.7, w: 8.8, h: 1.2, fontFace: F, fontSize: 14, color: "FFFFFF", isTextBox: true, margin: 0 });
s.addNotes("Good morning. We are Group 12, Damn-duo. Our project compares an open-source and a proprietary data-engineering stack using a college student data case study. Everything we show is produced by the Python code in our GitHub repository.");

// 2 intro + problem
s = base("Introduction and Problem Statement", "A college keeps thousands of student records. These records have errors, so we need a pipeline to clean, store and analyse them. The question is which technology stack to use. We compare an open-source stack and a proprietary stack. Because we have no paid Azure account, the proprietary stack is simulated locally – we will say this clearly during the talk.");
s.addText(bul(["College holds thousands of student records: ID, name, department, semester, subject, marks, attendance, year",
  "Raw data has missing values, duplicates, invalid numbers and inconsistent names",
  "Need to process, clean, store and analyse it reliably",
  "Problem: which stack is better – open-source or proprietary?"]), { x: 0.5, y: 1.1, w: 9, h: 3.0, fontFace: F, fontSize: 18, color: INK, isTextBox: true, valign: "top", margin: 0 });
warn(s, "Proprietary stack is a LOCAL PYTHON SIMULATION – no Azure service was deployed or tested.");

// 3 objectives
s = base("Objectives", "Our main objective is to select two stacks and compare them on seven criteria. We built a Python comparison model and document the trade-offs, so the decision is not just opinion.");
s.addText(bul(["Select an open-source and a proprietary stack",
  "Compare: licensing, infrastructure, support, interoperability, scalability, cost, performance",
  "Build a Python prototype: generate → clean → process → store → query",
  "Estimate costs and measure processing time (1,000 to 50,000 records)",
  "Validate with tests and explain trade-offs"]), { x: 0.5, y: 1.1, w: 9, h: 3.4, fontFace: F, fontSize: 18, color: INK, isTextBox: true, valign: "top", margin: 0 });

// 4 stacks
s = base("Technology Stacks", "Stack A is open-source: Python, Pandas, SQLite for our prototype with PostgreSQL as the production choice, Airflow for scheduling and Metabase for reporting. Airflow and Metabase are architecture-level only. Stack B is Microsoft: Data Factory, Azure SQL and Power BI, all simulated.");
for (const [x, col, head, items] of [[0.5, GREEN, "Stack A – Open-Source", ["Python + Pandas", "PostgreSQL (SQLite in prototype)", "Apache Airflow (architecture only)", "Metabase (reporting option)", "Status: implemented locally"]],
  [5.2, BLUE, "Stack B – Proprietary", ["Azure Data Factory", "Azure SQL Database", "Microsoft Power BI", "Status: simulated locally", "NOT deployed on Azure"]]]) {
  s.addShape(pres.ShapeType.rect, { x, y: 1.15, w: 4.3, h: 3.6, fill: { color: BG }, line: { color: col, width: 2 } });
  s.addShape(pres.ShapeType.rect, { x, y: 1.15, w: 4.3, h: 0.55, fill: { color: col }, line: { color: col } });
  s.addText(head, { x: x + 0.15, y: 1.15, w: 4.0, h: 0.55, fontFace: F, fontSize: 18, bold: true, color: "FFFFFF", isTextBox: true, margin: 0, valign: "middle" });
  s.addText(bul(items), { x: x + 0.2, y: 1.85, w: 3.9, h: 2.8, fontFace: F, fontSize: 16, color: INK, isTextBox: true, valign: "top", margin: 0 });
}

// 5 architecture
s = base("Architecture Diagrams", "Top: the open-source flow – CSV, Python ingestion, Pandas cleaning, SQLite or PostgreSQL storage, SQL analytics and a dashboard. Bottom: the proprietary flow – Data Factory, transformation, Azure SQL, Power BI. The bottom one is simulated by local Python code that mimics batch copy, staging and batch loading.");
s.addImage({ path: "../diagrams/open_source_architecture.png", x: 1.2, y: 0.95, w: 7.6, h: 2.13 });
s.addImage({ path: "../diagrams/proprietary_architecture.png", x: 1.2, y: 3.15, w: 7.6, h: 1.92 });

// 6 dataset
s = base("Dataset and Data Cleaning", `The dataset is synthetic with 1,000 raw records and eight columns. We deliberately injected errors. The cleaning module removed ${cl.duplicates_removed} duplicates, fixed invalid values, standardised ${cl.department_values_standardized} department spellings and dropped unusable rows, leaving ${cl.rows_after} clean records with no missing values.`);
s.addText(bul(["Synthetic data, Indian names, seed = 42 (reproducible)", "8 columns: ID, Name, Department, Semester, Subject, Marks, Attendance, Year",
  "5 departments: IT, Computer Science, AI, Commerce, Management", "Injected: missing values, duplicates, wrong spellings, invalid marks/attendance"]),
  { x: 0.5, y: 1.1, w: 5.2, h: 3.6, fontFace: F, fontSize: 15, color: INK, isTextBox: true, valign: "top", margin: 0 });
const stats = [[cl.rows_before, "Raw rows"], [cl.duplicates_removed, "Duplicates removed"], [cl.department_values_standardized, "Names standardised"], [cl.rows_after, "Clean rows"]];
stats.forEach((st, i) => {
  const x = 6.0 + (i % 2) * 1.95, y = 1.15 + Math.floor(i / 2) * 1.7;
  s.addShape(pres.ShapeType.rect, { x, y, w: 1.8, h: 1.5, fill: { color: BG }, line: { color: NAVY, width: 1.25 } });
  s.addText(String(st[0]), { x, y: y + 0.15, w: 1.8, h: 0.7, fontFace: F, fontSize: 30, bold: true, color: NAVY, align: "center", isTextBox: true, margin: 0 });
  s.addText(st[1], { x, y: y + 0.85, w: 1.8, h: 0.5, fontFace: F, fontSize: 12, color: GREY, align: "center", isTextBox: true, margin: 0 });
});

// 7 implementation
s = base("Python Implementation", "The project has six core modules plus a Streamlit dashboard. main.py runs everything in under a minute. We store data in SQLite with two tables and demonstrate five SQL queries. The same SQL would work on PostgreSQL with small changes.");
s.addText(bul(["data_generator → synthetic records with errors", "data_cleaning → missing, duplicates, invalid, names, types",
  "data_processing → averages, top students, attendance < 75%", "database_manager → SQLite tables + 5 SQL queries",
  "cost_comparison → editable cost model", "performance_testing → timing with Python time module",
  "app.py → Streamlit dashboard (9 sections)"]), { x: 0.5, y: 1.1, w: 9, h: 3.5, fontFace: F, fontSize: 17, color: INK, isTextBox: true, valign: "top", margin: 0 });
warn(s, "Run: python main.py   |   streamlit run app.py   |   python -m pytest tests -v", 4.7);

// 8 cost
s = base("Cost Comparison (Estimates)", `This chart uses assumptions we chose, not official vendor prices. For a common workload of 5,000 students and 25 dashboard users, the open-source stack is about $${tot["Open-Source"][2]} per year and the proprietary stack about $${tot["Proprietary"][2]}. Open-source cost is mostly staff time; proprietary cost is mostly per-user licences. Changing assumptions changes the answer, and the dashboard lets you do that.`);
s.addChart(pres.charts.BAR, [{ name: "Yearly cost (USD)", labels: ["Open-Source", "Proprietary"], values: [Number(tot["Open-Source"][2]), Number(tot["Proprietary"][2])] }],
  { x: 0.5, y: 1.0, w: 4.8, h: 3.6, barDir: "col", chartColors: [GREEN, BLUE], showTitle: true, title: "Estimated yearly cost (USD)", titleFontSize: 14,
    showValue: true, dataLabelFormatCode: "$#,##0", dataLabelFontSize: 12, showLegend: false, catAxisLabelFontSize: 12, valAxisLabelFontSize: 10,
    valGridLine: { color: "E3E8EF", size: 0.5 }, catGridLine: { style: "none" }, valAxisTitle: "USD per year", showValAxisTitle: true, invertedColors: [BLUE] });
s.addText(bul(["Open-source: no licence, but ~20 admin hours/month", "Proprietary: per-user licence + support plan, fewer admin hours",
  `3-year estimate: $${Number(tot["Open-Source"][3]).toLocaleString()} vs $${Number(tot["Proprietary"][3]).toLocaleString()}`, "All values are editable assumptions"]),
  { x: 5.5, y: 1.1, w: 4.1, h: 3.4, fontFace: F, fontSize: 14, color: INK, isTextBox: true, valign: "top", margin: 0 });
warn(s, "Estimates only – not vendor prices and not real expenses.");

// 9 performance
s = base("Performance Comparison (Local Prototype)", `These are local timings with Python's time module, averaged over three runs. At 50,000 records the open-source pipeline took ${get(50000, "Open-Source", "Total_Time_s")} seconds and the simulated proprietary pipeline ${get(50000, "Proprietary", "Total_Time_s")} seconds. The simulation adds staging and an assumed network delay, so the difference comes from how we built it. It is not a benchmark of real Azure.`);
const sizes = ["1,000", "5,000", "10,000", "50,000"], sz = [1000, 5000, 10000, 50000];
s.addChart(pres.charts.LINE, [{ name: "Open-Source", labels: sizes, values: sz.map(n => get(n, "Open-Source", "Total_Time_s")) },
  { name: "Proprietary (simulated)", labels: sizes, values: sz.map(n => get(n, "Proprietary", "Total_Time_s")) }],
  { x: 0.5, y: 1.0, w: 5.4, h: 3.6, chartColors: [GREEN, BLUE], lineSize: 3, lineDataSymbolSize: 8, showTitle: true, title: "Total processing time (s)", titleFontSize: 14,
    showLegend: true, legendPos: "b", legendFontSize: 11, catAxisTitle: "Number of records", showCatAxisTitle: true, valAxisTitle: "Seconds", showValAxisTitle: true,
    valGridLine: { color: "E3E8EF", size: 0.5 }, catGridLine: { style: "none" } });
s.addText(bul(["Both grow roughly in line with data size", "Simulation includes batch staging + assumed 0.02 s/batch delay", "Local prototype timings ≠ Azure service performance"]),
  { x: 6.1, y: 1.1, w: 3.5, h: 3.4, fontFace: F, fontSize: 14, color: INK, isTextBox: true, valign: "top", margin: 0 });
warn(s, "Prototype benchmark only. Azure services were not deployed or measured.");

// 10 results
const dept = data.dept.rows; const passed = data.tests.rows.filter(r => r[4] === "Pass").length;
s = base("Results and Testing", `Analytics: Commerce had the highest average marks in this synthetic data, but differences are small because the data is random. 81 students have average attendance below 75 percent. We wrote 12 test cases and all ${passed} passed. One test failed during development because our expectation was wrong; the code was correct, so we fixed the test.`);
s.addTable([[{ text: "Department", options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } }, { text: "Avg Marks", options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } }, { text: "Avg Attendance", options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } }],
  ...dept.map(r => [r[0], r[2], r[3]])], { x: 0.5, y: 1.1, w: 5.2, colW: [2.1, 1.4, 1.7], fontFace: F, fontSize: 13, border: { type: "solid", color: "D0D7E2", pt: 0.75 }, color: INK });
s.addShape(pres.ShapeType.rect, { x: 6.0, y: 1.1, w: 3.5, h: 1.6, fill: { color: BG }, line: { color: GREEN, width: 2 } });
s.addText(`${passed} / ${data.tests.rows.length}`, { x: 6.0, y: 1.2, w: 3.5, h: 0.9, fontFace: F, fontSize: 40, bold: true, color: GREEN, align: "center", isTextBox: true, margin: 0 });
s.addText("test cases passed", { x: 6.0, y: 2.1, w: 3.5, h: 0.4, fontFace: F, fontSize: 14, color: GREY, align: "center", isTextBox: true, margin: 0 });
s.addText(bul(["81 students below 75% attendance", "SQL results match Pandas results"]), { x: 6.0, y: 2.9, w: 3.5, h: 1.4, fontFace: F, fontSize: 13, color: INK, isTextBox: true, valign: "top", margin: 0 });

// 11 conclusion
s = base("Conclusion and Recommendation", "We do not say one stack is always better. Small colleges with limited budgets and some technical staff can use the open-source stack. Large universities that need guaranteed support, high availability and less administration may prefer managed proprietary services. Medium institutions can combine both. Our conclusions rest on a simulation and assumed costs, so a real pilot is needed before deciding.");
s.addTable([["Institution", "Suggested direction", "Main reason"],
  ["Small college", "Open-source", "Low cost, small data, one server"],
  ["Medium institution", "Open-source core or hybrid", "Cost control + managed services where needed"],
  ["Large university", "Proprietary / cloud or hybrid", "Scale, SLA support, less admin"]],
  { x: 0.5, y: 1.1, w: 9, colW: [2.3, 2.9, 3.8], fontFace: F, fontSize: 14, border: { type: "solid", color: "D0D7E2", pt: 0.75 }, color: INK, fill: { color: "FFFFFF" } });
s.addText(bul(["Open-source: free, flexible, interoperable – but staff manage it", "Proprietary: managed, scalable, supported – but recurring cost and lock-in",
  "Final choice depends on size, budget, skills and growth"]), { x: 0.5, y: 3.1, w: 9, h: 1.6, fontFace: F, fontSize: 15, color: INK, isTextBox: true, valign: "top", margin: 0 });

// 12 future
s = base("Limitations and Future Scope", "Our main limitations are that Azure was simulated, SQLite replaced PostgreSQL, the data is synthetic and costs are assumptions. In future we would deploy both stacks for real, use official prices with source and date, test bigger data and failure recovery, and add privacy controls. Thank you. We are happy to take questions.");
s.addText("Limitations", { x: 0.5, y: 1.05, w: 4.3, h: 0.4, fontFace: F, fontSize: 18, bold: true, color: NAVY, isTextBox: true, margin: 0 });
s.addText(bul(["Stack B is a local simulation", "SQLite instead of PostgreSQL; Airflow/Metabase not run", "Synthetic data", "Costs are assumptions; timings are local"]),
  { x: 0.5, y: 1.5, w: 4.3, h: 3.0, fontFace: F, fontSize: 15, color: INK, isTextBox: true, valign: "top", margin: 0 });
s.addText("Future scope", { x: 5.2, y: 1.05, w: 4.3, h: 0.4, fontFace: F, fontSize: 18, bold: true, color: GREEN, isTextBox: true, margin: 0 });
s.addText(bul(["Real PostgreSQL + Airflow + Metabase deployment", "Trial Azure deployment and real measurement", "Official prices with source and date", "Larger data, failure recovery, privacy controls"]),
  { x: 5.2, y: 1.5, w: 4.3, h: 3.0, fontFace: F, fontSize: 15, color: INK, isTextBox: true, valign: "top", margin: 0 });
s.addText("Thank you – Questions?", { x: 0.5, y: 4.55, w: 9, h: 0.5, fontFace: F, fontSize: 20, bold: true, color: NAVY, align: "center", isTextBox: true, margin: 0 });

pres.writeFile({ fileName: "Project_Presentation.pptx" }).then(() => console.log("ok"));
