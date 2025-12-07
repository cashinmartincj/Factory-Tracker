from backend.db_connection.jigs_db_conn import database_jigs_jobsheet
import pandas as pd 



def headcount_output(jigs_work_logs,start_date=None, end_date=None):



    # Using the worklogs of workers in the App I compute for each workstatus (e.g., Uptime, Pause and Stop)
    # The sum of each time Absolute metrics 
    # The percentage over the total  
    print(jigs_work_logs)
    aggregate_status_logs=jigs_work_logs.groupby(['WorkerStatus'])['Delta_t_log'].sum().reset_index()
    aggregate_status_logs["Percentage"] = round((aggregate_status_logs["Delta_t_log"] / aggregate_status_logs["Delta_t_log"].sum())*100,2)

    # Important stat here is aggregate_workers_logs
    # Using the worklogs of workers in the App I compute for each workstatus (e.g., Uptime, Pause and Stop) and worker 
    # The sum of each time Absolute metrics [Hours]

    aggregate_status_daily_logs=jigs_work_logs.groupby(['Worker', 'StartDate', 'EndDate', 'WorkerStatus'])['Delta_t_log'].sum().reset_index()
    aggregate_workers_logs=aggregate_status_daily_logs.groupby(['Worker','WorkerStatus'])['Delta_t_log'].sum().reset_index()
    aggregate_workers_logs['Delta_t_log']=round(aggregate_workers_logs['Delta_t_log']/60,2) # hours
    aggregate_workers_logs = aggregate_workers_logs.sort_values(by='Worker', ascending=False)

    #!!!!!! To have the percentage of aggregate_workers_logs I need to access timesheet data so I can compute 
    # The percentage of WorkStatus e.g., Uptime over the shift
    # Why is important? The same worker in the same day can work both in the assembly jigs and howick but i need to know 
    # how much hours was dedicated to each of the 2 


    ############### ASSY JIGS JOBSHEET DATA FROM DB  ###########

    # jigs_jobsheet has the following info
    # Date,Name, WorkDescription, WorkTime [Hours]

    jigs_jobsheet = database_jigs_jobsheet(aggregate_workers_logs)
    jigs_jobsheet["Date"] = pd.to_datetime(jigs_jobsheet["Date"])





    # by default when I open the page I plot all data in the DB
    if start_date is None or end_date is None:
        start = jigs_jobsheet["Date"].min().normalize()
        end = jigs_jobsheet["Date"].max().normalize()
    else:
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)

    
    jigs_jobsheet = jigs_jobsheet[(jigs_jobsheet['Date'] >= start) & (jigs_jobsheet['Date'] <= end)]

    


    # For each worker Name and Work Description in the Jigs I sum the worktime 
    worker_jigs_jobsheet=jigs_jobsheet.groupby(['Name', 'WorkDescription'])[ 'WorkTime'].sum().reset_index()
    worker_jigs_jobsheet=worker_jigs_jobsheet.sort_values(by='Name', ascending=False)

    # I  calculate the percentage of any workerstatus over the total amount of hours declared in the jobsheet 

    total_worktime_per_worker = worker_jigs_jobsheet.groupby('Name')['WorkTime'].sum().reset_index()
    total_worktime_per_worker.rename(columns={'Name': 'Worker', 'WorkTime': 'TotalWorkTime'}, inplace=True)
    aggregate_workers_logs = aggregate_workers_logs.merge(
    total_worktime_per_worker,
    on='Worker',
    how='left'
    )   

    aggregate_workers_logs['WorkStatusPercentage'] = aggregate_workers_logs.apply(
        lambda row: round((row['Delta_t_log'] / row['TotalWorkTime'])*100, 2)
        if row['TotalWorkTime'] and row['TotalWorkTime'] > 0 else 0,
        axis=1
    )

    # Replace NaNs with 0 to avoid JSON serialization errors
    aggregate_workers_logs['TotalWorkTime'] = aggregate_workers_logs['TotalWorkTime'].fillna(0)

    print("aggregate_workers_logs", aggregate_workers_logs)

    # Returned Statistics

    # aggregate_status_logs ->  for each workstatus (e.g., Uptime, Pause and Stop), we have
    # The sum of each time Absolute metrics 
    # The percentage over the total  


    # aggregate_workers_logs -> for each worker and WorkerStatus we compute 
    # 1- Delta time of Worker Status in Hours
    # 2- Total work time on the Job Sheet -> this information is repeated as the same worker has the same Total Work Time. Need to safely compute the point 3 
    # 3- Delta time of Worker Status in Hours/Total work time on the Job Sheet


    # worker_jigs_jobsheet -> for each worker and workdescription in the JobSheet App 
    # 1- Sum of declared work time 

    return aggregate_status_logs, aggregate_workers_logs, worker_jigs_jobsheet
