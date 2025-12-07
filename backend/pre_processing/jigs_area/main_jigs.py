from .manufacturing_stats import manufacturing_output
from .headcount_stats import headcount_output



def stats_assembly_jigs(start_date, end_date):
    

    ####################################################################################################
    ###########################   RETURNED STATS  ######################################################
    ####################################################################################################
    
    # Returned Some statistics:
    # prj -> how many project we have assembled within start_date and end_date

    # ass_frames -> how many frames we have assembled within start_date and end_date

    # studs -> how many studs we have fitted within start_date and end_date

    # screws -> how many studs we have fitted within start_date and end_date

    # full_jigs_jobs -> merge asite_ref and jigs jobs so I can display my assembly list with these information
    # "StartDate", "EndDate", "ProjectID", "AssemblyRef", "RevisionNo", "Screws", "Studs", "Stillage"

    # assembly_output -> to plot some aggregate production driven stats for each project and completion date
    # 1- Number of Assembled frames 
    # 2- Studs fitted 
    # 3- Screws fitted 
    # 4- Delta_t_job: gross assembly duration including downtime such as Pause; Stops etc. 
    # 5 - Amount of Unique workers involved in assembly 
    # 6 - Avg_Time_Process =  Uptime_log/(Unique_AssemblyRef*Worker) -> min/(Frame*Worker)


    # jigs_work_logs returns
    # AssemblyJigJobWorkLogID               StartTime                 EndTime WorkDescription          Worker      
    #  WorkSessionID                             Status    LogType                   Remark WorkerID    Jig                    
    #  AssemblyRef RevisionNo  AssemblyJigJobID  Delta_t_log ProjectID                    WorkerStatus   StartDate     EndDate


    prj,ass_frames,studs,screws,full_jigs_jobs,assembly_output,jigs_work_logs, start, end =manufacturing_output(start_date, end_date)





    ####################################################################################################
    ###########################   RETURNED STATS  ######################################################
    ####################################################################################################

    
    # Returned Statistics

    # aggregate_status_logs ->  for each workstatus (e.g., Uptime, Pause and Stop), we have
    # The sum of each time Absolute metrics 
    # The percentage over the total  


    # aggregate_workers_logs -> for each worker and WorkerStatus we compute 
    # 1- Delta time of Worker Status in Hours
    # 2- Total work time on the Job Sheet -> this information is repeated as the same worker has the same Total Work Time. Need to safely compute the point 3 
    # 3- Delta time of Worker Status in Hours/Total work time on the Job Sheet [%]


    # worker_jigs_jobsheet -> for each worker and workdescription in the JobSheet App 
    # 1- Sum of declared work time 





    aggregate_status_logs, aggregate_workers_logs,worker_jigs_jobsheet=headcount_output(jigs_work_logs,start_date, end_date)



    

    return start, end , full_jigs_jobs, ass_frames, studs,screws,prj,assembly_output,aggregate_status_logs, aggregate_workers_logs,worker_jigs_jobsheet











