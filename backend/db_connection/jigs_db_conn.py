import pandas as pd
import pyodbc
from .connapp import get_sql_connection_with_secret,fetch_table


def database_jigs_jobs():
    conn_Job = None
    conn_Job = get_sql_connection_with_secret()
    table_name = "FT.AssemblyJigJobs"
    jigs_jobs = fetch_table(conn_Job, table_name)
    conn_Job.close()
    jigs_jobs['StartTime'] = pd.to_datetime(jigs_jobs['StartTime'])
    jigs_jobs['EndTime'] = pd.to_datetime(jigs_jobs['EndTime'])

    return jigs_jobs




def database_jigs_work_logs():
    conn_Job = None
    conn_Job = get_sql_connection_with_secret()
    table_name = "FT.AssemblyJigJobWorkLog"
    jigs_work_logs = fetch_table(conn_Job, table_name)
    conn_Job.close()
    jigs_work_logs['StartTime'] = pd.to_datetime(jigs_work_logs['StartTime'])
    jigs_work_logs['EndTime'] = pd.to_datetime(jigs_work_logs['EndTime'])

    return jigs_work_logs






def asite_data_aref(jigs_jobs: pd.DataFrame):
    # Build WHERE clause dynamically
    where_conditions = [
        f"(AssemblyRef = '{row.AssemblyRef}' AND RevisionNo = '{row.RevisionNo}')"
        for _, row in jigs_jobs.iterrows()
    ]
    
    # Return empty DataFrame if no jobs
    if not where_conditions:
        return pd.DataFrame()

    where_sql = " OR ".join(where_conditions)

    # SQL Query
    query = f"""
        SELECT AssemblyRef, ProductionRef, RevisionNo, Stud, Coil, PNUmber, DIMPLE_count
        FROM asite.SFS
        WHERE {where_sql}
    """

    # Database connection
    conn_str_asite_ref = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=192.168.18.179,1432;"
        "DATABASE=merit-howick;"
        "UID=azuretest;"
        "PWD=how is this possible@123;"
        "Encrypt=yes;TrustServerCertificate=yes;"
    )
    
    with pyodbc.connect(conn_str_asite_ref) as conn:
        asite_ref_raw = pd.read_sql(query, conn)
    
    asite_ref=asite_ref_raw.groupby(['AssemblyRef','ProductionRef', 'RevisionNo']).agg(
    Screws=('DIMPLE_count', 'sum'),
    Studs=('Stud', 'count')  
    ).reset_index()

    studs=asite_ref['Studs'].sum()
    screws=asite_ref['Screws'].sum()

    return asite_ref,studs,screws



def database_jigs_jobsheet(aggregate_workers_logs):
    conn_Job = get_sql_connection_with_secret()

    # Extract worker names as a list
    worker_names = aggregate_workers_logs["Worker"].dropna().unique().tolist()

    # Define the work descriptions to include
    work_descriptions = [
        'SD05 - POD Wall assembly',
        'SB02 - Bathroom POD SFS Assembly',
        'SW02 - PAM SFS Assembly',
        'SD02 - POD Floor Cassette',
        'SD06 - POD Roof assembly',
        'SD03 - POD Floor Assembly'
    ]

    # Build the query with placeholders
    query = f"""
    SELECT Date,Name, WorkDescription, WorkTime
    FROM FT.LabourLog
    WHERE WorkDescription IN ({','.join(['?'] * len(work_descriptions))})
      AND Name IN ({','.join(['?'] * len(worker_names))})
    """

    # Combine both lists for parameter binding
    params = work_descriptions + worker_names

    # Run the query
    jigs_jobsheet = pd.read_sql(query, conn_Job, params=params)
    conn_Job.close()

    return jigs_jobsheet
