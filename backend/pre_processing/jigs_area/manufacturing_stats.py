import pandas as pd 
import numpy as np
from datetime import datetime, time 
from backend.db_connection.jigs_db_conn import database_jigs_jobs,database_jigs_work_logs,asite_data_aref



# Change worklogs EndTimes see comments starting from line 61

def adjust_end_time_worklogs(row):
    if row['StartDate'] != row['EndDate']:
        weekday = row['StartTime'].weekday()
        new_time = time(16, 0) if weekday < 4 else time(13, 30)
        return datetime.combine(row['StartDate'], new_time)
    return row['EndTime']


def manufacturing_output(start_date=None, end_date=None):

    # Accessing the data I need to:
    # Jigs_jobs store process-driven information related to jobs 
    # jigs_work_logs store workers process-driven activities related to jobs 

    jigs_jobs = database_jigs_jobs()    
    jigs_work_logs = database_jigs_work_logs()
    
    

    jigs_jobs["StartTime"]=pd.to_datetime(jigs_jobs["StartTime"], format='%d/%m/%Y %H:%M:%S')
    jigs_jobs["EndTime"]=pd.to_datetime(jigs_jobs["EndTime"],format='%d/%m/%Y %H:%M:%S')

    jigs_work_logs['StartTime'] = pd.to_datetime(jigs_work_logs['StartTime'], format='%d/%m/%Y %H:%M:%S')
    jigs_work_logs['EndTime'] = pd.to_datetime(jigs_work_logs['EndTime'], format='%d/%m/%Y %H:%M:%S')

    # by default when I open the page I plot all data in the DB
    if start_date is None or end_date is None:
        start = jigs_jobs["StartTime"].min().normalize()
        end = jigs_jobs["EndTime"].max().normalize()
    else:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

    # Slice data
    jigs_jobs = jigs_jobs[
        (jigs_jobs['StartTime'] >= start) & (jigs_jobs['EndTime'] <= end)
    ]
    jigs_work_logs= jigs_work_logs[
        (jigs_work_logs['StartTime'] >= start) & (jigs_work_logs['EndTime'] <= end)
    ]
    
    jigs_jobs["Delta_t_job"]=round((jigs_jobs["EndTime"]-jigs_jobs["StartTime"]).dt.total_seconds() / (60),2)  # minutes
    jigs_work_logs["Delta_t_log"]=round((jigs_work_logs["EndTime"]-jigs_work_logs["StartTime"]).dt.total_seconds() / 60,2)  # minutes

    # Add ProjectID to jigs work logs 
    jigs_work_logs['ProjectID'] = jigs_work_logs['AssemblyRef'].str.extract(r'^(\d+)-')


    # Mapping process driven events in work logs 
    # I want to differentiate between Pause and Stop events & Uptime based on App buttons 
    pause_conditions = ['General Break', 'Meeting', 'End of Shift', 'Other Job', 'Tooling issues']
    jigs_work_logs.loc[jigs_work_logs['Remark'].isin(pause_conditions), 'LogType'] = 'Pause'

    jigs_work_logs['WorkerStatus'] = np.where(
    jigs_work_logs['LogType'].isin(['Pause', 'Stop']),
    jigs_work_logs['LogType'] + ' - ' + jigs_work_logs['Remark'],
    jigs_work_logs['LogType']
    )

    jigs_work_logs.loc[jigs_work_logs['LogType'].isin(['WorkStart', 'WorkResume',"2D Assembly"]), 'WorkerStatus'] = 'Uptime'
    
    # Some events such as run of shift will run over even if the time is outside the shift
    # E.g., Work Status :End of Shift,  Start 15:55 23/07/2025 -> End 7:45 24/07/2025
    #  Work Status :Work Resume ,  7:45 24/07/2025 -> End 8:20 24/07/2025
    # I need to break this based on the day -> Work Status :End of Shift,  Start 15:55 23/07/2025 -> End 16:00 or 13:30 if Friday  24/07/2025
    #  Work Status :Work Resume  wont change 

    jigs_work_logs['StartDate'] = jigs_work_logs["StartTime"].dt.date
    jigs_work_logs['EndDate'] = jigs_work_logs["EndTime"].dt.date
    jigs_work_logs['EndTime'] = jigs_work_logs.apply(adjust_end_time_worklogs, axis=1)
    jigs_work_logs["Delta_t_log"]=round((jigs_work_logs["EndTime"]-jigs_work_logs["StartTime"]).dt.total_seconds() / 60,2)  # minutes




    # I call the Asite database by extracting the AssemblyReference and Revision run (presents in jogs jobs) to get some additional statistics 
    # asite_ref is processed by a group by so I have a a frame-based representation

    asite_ref,studs,screws=asite_data_aref(jigs_jobs)
    # Rename Asite columns to match the App ones
    
    #asite_ref = asite_ref.rename(columns={'DocRef': 'AssemblyRef', 'AssemblyRef': 'ProdRef', 'RevNo':'RevisionNo'})


    # Merge Asite data with jigs jobs
    # For each Frame I have 
    # Design Features: DocRef, AssemblyRef, RevNo, Stud, Coil, PNUmber, DIMPLE_count
    # Manufacturing Features: All in the App  
    full_jigs_jobs = pd.merge(jigs_jobs, asite_ref, on=['AssemblyRef', 'RevisionNo'], how='inner')
    
    # Probably the following 2 not needed
    full_jigs_jobs['StartDate'] = full_jigs_jobs["StartTime"].dt.date
    full_jigs_jobs['EndDate'] = full_jigs_jobs["EndTime"].dt.date

    #######################################################################################
    # Further down the line I need to work on full_jigs_jobs to add product types based on 
    # updated naming and convetions 
    ########################################################################################

    # For each project and End Date I want some stats
    # 1- Number of Assembled frames 
    # 2- Studs fitted 
    # 3- Screws fitted 
    # 4- Delta_t_job: gross assembly duration including downtime such as Pause; Stops etc. 
    # 5 - Amount of Unique workers involved in assembly 
    # 6 - Avg_Time_Process =  Uptime_log/(Unique_AssemblyRef*Worker) -> min/(Frame*Worker)

    assembly_output= full_jigs_jobs.groupby(['ProjectID', 'EndDate']).agg(
    Unique_AssemblyRef=('AssemblyRef', 'nunique'),
    Total_Studs=('Studs', 'sum'),
    Total_Screws=('Screws','sum'),
    Delta_time_job=('Delta_t_job','sum')
    ).reset_index()

    work_status = (
    jigs_work_logs[jigs_work_logs['WorkerStatus'] == 'Uptime']
    .groupby(['ProjectID', 'EndDate', 'WorkerStatus'])
    .agg(
        Uptime_log=('Delta_t_log', 'sum'),
        Worker=('Worker','nunique')
        )
    .reset_index()
    )

    assembly_output = pd.merge(assembly_output, work_status, on=['ProjectID', 'EndDate'], how='inner')
    assembly_output['Avg_Time_Process']=assembly_output['Uptime_log']/(assembly_output['Unique_AssemblyRef']*assembly_output['Worker'])

    # Overview stats with studs and screws
    prj=len(jigs_jobs["ProjectID"].unique())
    ass_frames=jigs_jobs["AssemblyRef"].nunique(dropna=True)


    assembly_output.to_csv("assembly_output.csv")
    # Returned statistics:
    # prj -> how many project we have assembled within start_date and end_date

    # ass_frames -> how many frames we have assembled within start_date and end_date

    # studs -> how many studs we have fitted within start_date and end_date

    # screws -> how many studs we have fitted within start_date and end_date

    # full_jigs_jobs -> merge asite_ref and jigs jobs so I can display my assembly list with these information
    # "StartDate", "EndDate", "ProjectID", "AssemblyRef", "RevisionNo", "Screws", "Studs", "Stillage"

    # assembly_output -> to plot some aggregate production driven stats see line 101

    # jigs_work_logs returns
    # AssemblyJigJobWorkLogID               StartTime                 EndTime WorkDescription          Worker      
    #  WorkSessionID                             Status    LogType                   Remark WorkerID    Jig                    
    #  AssemblyRef RevisionNo  AssemblyJigJobID  Delta_t_log ProjectID                    WorkerStatus   StartDate     EndDate

    return prj,ass_frames,studs,screws,full_jigs_jobs,assembly_output,jigs_work_logs, start.date(), end.date()


manufacturing_output(start_date=None, end_date=None)