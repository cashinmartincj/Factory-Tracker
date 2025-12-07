import pandas as pd
import pyodbc
from .connapp import get_sql_connection_with_secret,fetch_table

def load_erp_data():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=192.168.18.179,1432;"
        "DATABASE=merit-howick;"
        "UID=azuretest;"
        "PWD=how is this possible@123;"
        "Encrypt=yes;TrustServerCertificate=yes;"
    )
    conn = pyodbc.connect(conn_str)
    df = pd.read_sql("SELECT * FROM ERP_logs", conn)
    df['DateTime'] = pd.to_datetime(df['DateTime'])
    return df




def load_asite_data_full():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=192.168.18.179,1432;"
        "DATABASE=merit-howick;"
        "UID=azuretest;"
        "PWD=how is this possible@123;"
        "Encrypt=yes;TrustServerCertificate=yes;"
    )
    conn = pyodbc.connect(conn_str)
    df = pd.read_sql("SELECT * FROM asite.SFS", conn)
    return df



def database_howick_jobs():
    conn_Job = None
    conn_Job = get_sql_connection_with_secret()
    table_name = "FT.HowickJobs"
    howick_jobs = fetch_table(conn_Job, table_name)
    conn_Job.close()
    return howick_jobs



def database_howick_worklogs():
    conn_JobWorkLog = None
    conn_JobWorkLog = get_sql_connection_with_secret()
    table_name = "FT.HowickJobWorkLog"
    howick_operator = fetch_table(conn_JobWorkLog, table_name)
    conn_JobWorkLog.close()
    return howick_operator