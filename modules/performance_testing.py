"""
Module 6 - Performance Testing (LOCAL PROTOTYPE BENCHMARK)
----------------------------------------------------------
Two pipelines are timed with Python's ``time`` module.

 * Open-Source pipeline : CSV -> Pandas read -> Pandas clean -> SQLite -> SQL
 * Proprietary SIMULATION (mimics the *design* of Azure Data Factory +
   Azure SQL Database, but runs 100% locally):
       - Copy activity : CSV read in chunks (like ADF copy batches)
       - Staging       : chunks written to a staging file (like ADF staging)
       - Transform     : chunk-wise cleaning then merge (like a data flow)
       - Load          : batched inserts into a separate database
       - SIMULATED_LATENCY_PER_BATCH_S : a small assumed network delay per
         batch. It is an ASSUMPTION, not a measured Azure value.

These numbers are NOT a benchmark of real Azure services.
"""
import os
import tempfile
import time
import pandas as pd

from modules.data_generator import generate_student_data, save_raw_dataset
from modules.data_cleaning import clean_data
from modules.database_manager import DatabaseManager, SQL_QUERIES

DATASET_SIZES = [1000, 5000, 10000, 50000]
CHUNK_SIZE = 5000
SIMULATED_LATENCY_PER_BATCH_S = 0.02   # assumption (seconds per batch)


def _timed(func, *args, **kwargs):
    start = time.perf_counter()
    result = func(*args, **kwargs)
    return result, time.perf_counter() - start


def _run_analytics(db):
    for sql in SQL_QUERIES.values():
        db.run_query(sql)


def run_open_source_pipeline(csv_path, work_dir):
    """Stack A: Python + Pandas + SQLite (+ SQL analytics)."""
    raw, t_ing = _timed(pd.read_csv, csv_path)
    (cleaned, _), t_clean = _timed(clean_data, raw)
    db = DatabaseManager(os.path.join(work_dir, "open_source.db"))
    db.create_tables()
    _, t_store = _timed(db.insert_dataframe, cleaned)
    _, t_sql = _timed(_run_analytics, db)
    rows = db.count_rows("academic_records")
    db.close()
    return {"Ingestion_s": t_ing, "Cleaning_s": t_clean, "Storage_s": t_store,
            "Analytics_s": t_sql, "Simulated_Latency_s": 0.0, "Rows_Loaded": rows}


def run_proprietary_simulation(csv_path, work_dir,
                               chunk_size=CHUNK_SIZE,
                               latency=SIMULATED_LATENCY_PER_BATCH_S):
    """Stack B: local SIMULATION of ADF -> transformation -> Azure SQL -> reporting."""
    # --- "Azure Data Factory" copy activity: read + stage in batches
    def ingest():
        staged, n_batches = [], 0
        for i, chunk in enumerate(pd.read_csv(csv_path, chunksize=chunk_size)):
            p = os.path.join(work_dir, f"staging_{i}.csv")
            chunk.to_csv(p, index=False)
            staged.append(p)
            n_batches += 1
            time.sleep(latency)
        return staged, n_batches
    (staged, n_ing), t_ing = _timed(ingest)

    # --- "Data transformation": clean each staged batch, then combine
    def transform():
        parts = [pd.read_csv(p) for p in staged]
        combined = pd.concat(parts, ignore_index=True)
        cleaned, _ = clean_data(combined)
        return cleaned
    cleaned, t_clean = _timed(transform)

    # --- "Azure SQL Database": batched inserts with a per-batch latency assumption
    db = DatabaseManager(os.path.join(work_dir, "proprietary_sim.db"))
    db.create_tables()

    def load():
        n = db.insert_dataframe(cleaned, batch_size=chunk_size)
        n_batches = max(1, -(-len(cleaned) // chunk_size))
        time.sleep(latency * n_batches)
        return n, n_batches
    (_, n_load), t_store = _timed(load)

    # --- reporting layer ("Power BI"): the same analytical queries
    _, t_sql = _timed(_run_analytics, db)
    rows = db.count_rows("academic_records")
    db.close()
    return {"Ingestion_s": t_ing, "Cleaning_s": t_clean, "Storage_s": t_store,
            "Analytics_s": t_sql,
            "Simulated_Latency_s": latency * (n_ing + n_load), "Rows_Loaded": rows}


def run_performance_tests(sizes=None, repeats=3, seed=42):
    """Run both pipelines for every dataset size; return mean timings."""
    sizes = sizes or DATASET_SIZES
    records = []
    for n in sizes:
        runs = {"Open-Source": [], "Proprietary": []}
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = save_raw_dataset(generate_student_data(n, seed=seed),
                                        os.path.join(tmp, "raw.csv"))
            for _ in range(repeats):
                a_dir = tempfile.mkdtemp(dir=tmp)
                b_dir = tempfile.mkdtemp(dir=tmp)
                runs["Open-Source"].append(run_open_source_pipeline(csv_path, a_dir))
                runs["Proprietary"].append(run_proprietary_simulation(csv_path, b_dir))
        for stack, lst in runs.items():
            avg = pd.DataFrame(lst).mean()
            rec = {"Records": n, "Stack": stack}
            for col in ["Ingestion_s", "Cleaning_s", "Storage_s", "Analytics_s",
                        "Simulated_Latency_s"]:
                rec[col] = round(float(avg[col]), 4)
            rec["Total_Time_s"] = round(rec["Ingestion_s"] + rec["Cleaning_s"]
                                        + rec["Storage_s"] + rec["Analytics_s"], 4)
            rec["Rows_Loaded"] = int(avg["Rows_Loaded"])
            rec["Runs_Averaged"] = repeats
            records.append(rec)
    return pd.DataFrame(records)
