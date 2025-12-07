import pandas as pd
import numpy as np 
from ...db_connection.howick_db_conn import  database_howick_worklogs 



def headcount_output(howick_operator):


    #howick_operator=database_howick_worklogs()

    # howick_operator['StartTime'] = pd.to_datetime(howick_operator['StartTime'], format='%d/%m/%Y  %H:%M:%S')
    # howick_operator['EndTime'] = pd.to_datetime(howick_operator['EndTime'], format='%d/%m/%Y  %H:%M:%S')
    # howick_operator['DeltaTime'] = ( howick_operator['EndTime'] - howick_operator['StartTime']).dt.total_seconds() / 60  # minutes


    # howick_operator['StartDay'] = howick_operator['StartTime'].dt.date
    # howick_operator['EndDay'] = howick_operator['EndTime'].dt.date    


    # if start_date is None and end_date is None:
    #         start = howick_operator["StartTime"].min().normalize()
    #         end = howick_operator["EndTime"].max().normalize()
    # else:
    #     start = pd.to_datetime(start_date).date()
    #     end = (pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)).date()        
        
    
    
    # howick_operator = howick_operator[(howick_operator['StartDay'] >= start) & (howick_operator['EndDay'] <= end)]
    
    
    pause_conditions = ['General Break', 'Meeting', 'End of Shift', 'Other Job']
    howick_operator.loc[howick_operator['Remark'].isin(pause_conditions), 'LogType'] = 'Pause'

    howick_operator['Status'] = np.where(
    howick_operator['LogType'].isin(['Pause', 'Stop']),
    howick_operator['LogType'] + ' - ' + howick_operator['Remark'],
    howick_operator['LogType']
    )
    howick_operator.loc[howick_operator['LogType'].isin(['WorkStart', 'WorkResume']), 'Status'] = 'Uptime'

    # Some events before the end of the shift last till the next day. We need to stop them



    
    grouped_daily_logs=howick_operator.groupby(['Worker', 'StartDay', 'EndDay', 'Status'])['DeltaTime'].sum().reset_index()


    grouped_worker_logs=grouped_daily_logs.groupby(['Worker', 'Status'])['DeltaTime'].sum().reset_index()
    
    grouped_status_logs=grouped_daily_logs.groupby(['Status'])['DeltaTime'].sum().reset_index()
    
    
    ####################################################################################################
    ###########################   RETURNED STATS  ######################################################
    ####################################################################################################
    # 1- grouped_daily_logs: for each worker: start and end day for status and uptime
    # 2-grouped_worker_logs: for each worker absolute status time. To add the percentage given the jobsheet app
    # 3- grouped_status_logs: share of each status over the period
    
    return grouped_daily_logs, grouped_worker_logs, grouped_status_logs