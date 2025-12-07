import pandas as pd
import numpy as np
from ...db_connection.howick_db_conn import load_erp_data, database_howick_jobs, database_howick_worklogs 
from datetime import datetime, time 


def calculate_utilization(heatmap_data):
    # Ensure Date is datetime
    heatmap_data['Date'] = pd.to_datetime(heatmap_data['Date'])

    # Add weekday (0=Monday, 6=Sunday)
    heatmap_data['Weekday'] = heatmap_data['Date'].dt.weekday

    # Remove weekends
    heatmap_data = heatmap_data[heatmap_data['Weekday'] < 5]

    def daily_utilization(group):
        weekday = group['Weekday'].iloc[0]

        # Time filters
        if weekday < 4:  # Mon-Thu
            mask = (group['Time'] >= "07:30") & (group['Time'] <= "16:00")
        else:  # Friday
            mask = (group['Time'] >= "07:30") & (group['Time'] <= "13:30")

        active_slots = group.loc[mask, 'Activity'].sum()
        total_slots = mask.sum()

        rate = (active_slots / total_slots) * 100 if total_slots > 0 else 0
        return round(rate, 2)

    # Calculate utilization per day
    daily_utilization_rate = (
        heatmap_data.groupby('Date')
        .apply(daily_utilization)
        .reset_index(name='Utilization_Rate')
    )

    # Compute the average utilization across all days
    avg_utilization = round(daily_utilization_rate['Utilization_Rate'].mean(), 2) if not daily_utilization_rate.empty else 0.0

    return daily_utilization_rate, avg_utilization


# Change operator EndTimes see comments starting from line 61

def adjust_end_time_operator_logs(row):
    if row['StartDay'] != row['EndDay']:
        weekday = row['StartTime'].weekday()
        new_time = time(16, 0) if weekday < 4 else time(13, 30)
        return datetime.combine(row['StartDate'], new_time)
    return row['EndTime']



def manufacturing_howick(start_date, end_date):

    # data_howick -> data coming off the machine (ERP logs)
    # howick_jobs -> App data related to single jobs
    #  howick_operator -> App data worklogs of jobs 
    # start and end date to filter data 
    


    ######################################################################
    ##################### DATA READING FROM DB ###########################
    ######################################################################    
    

    data_howick=load_erp_data()
    howick_jobs=database_howick_jobs()
    howick_operator=database_howick_worklogs()



    #####################################################################
    #################     DATA PROCESSING     ###########################
    #####################################################################

    
    data_howick['PNUmber'] = data_howick['PNUmber'].fillna('Initial Waste')
    data_howick["DateTime"]=pd.to_datetime(data_howick["DateTime"], format="%d-%m-%Y %H:%M:%S")
    data_howick['EndDay'] = data_howick["DateTime"].dt.date


    slotter=data_howick.copy()
    slotter['DateTime'] = pd.to_datetime(slotter['DateTime'])
    slotter['TimeSlot'] = slotter['DateTime'].dt.floor('15min')
    slotter['Date'] = slotter['TimeSlot'].dt.date
    slotter['Time'] = slotter['TimeSlot'].dt.time
    slotter['Activity'] = 1

    howick_jobs['StartTime'] = pd.to_datetime(howick_jobs['StartTime'], format='%d/%m/%Y  %H:%M:%S')
    howick_jobs['EndTime'] = pd.to_datetime(howick_jobs['EndTime'], format='%d/%m/%Y  %H:%M:%S')
    howick_jobs['StartDay'] = howick_jobs['StartTime'].dt.date
    howick_jobs['EndDay'] = howick_jobs['EndTime'].dt.date

    howick_operator['StartTime'] = pd.to_datetime(howick_operator['StartTime'], format='%d/%m/%Y  %H:%M:%S')
    howick_operator['EndTime'] = pd.to_datetime(howick_operator['EndTime'], format='%d/%m/%Y  %H:%M:%S')
    howick_operator['DeltaTime'] = ( howick_operator['EndTime'] - howick_operator['StartTime']).dt.total_seconds() / 60  # minutes
    howick_operator['StartDay'] = howick_operator['StartTime'].dt.date
    howick_operator['EndDay'] = howick_operator['EndTime'].dt.date    



    if start_date is None or end_date is None:
        # I pull my entire dataset here 
        start = howick_operator["StartTime"].min().normalize()
        end = howick_operator["EndTime"].max().normalize()
        start_date = slotter['Date'].min().normalize()
        end_date = slotter['Date'].max().normalize()
    else: 
        # I pull my dataset based on start and end  
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
        start_date = pd.to_datetime(start_date).date()
        end_date = pd.to_datetime(end_date).date()

    # Slice data
    data_howick = data_howick[(data_howick['DateTime'] >= start) & (data_howick['DateTime'] <= end)]
    slotter_range = slotter[(slotter['Date'] >= start_date) & (slotter['Date'] <= end_date)]
    all_days = pd.date_range(start=start_date, end=end_date).date
    all_times = pd.date_range("00:00", "23:45", freq="15min").time

    howick_operator = howick_operator[(howick_operator['StartDay'] >= start) & (howick_operator['EndDay'] <= end)]




    ######################################################################
    ################## Howick Manufacturing Output #######################
    ######################################################################

    data_howick = data_howick[~data_howick['PNUmber'].isin([None, 'Manual Components','Initial Waste'])] 
    studs=len(data_howick)
    frame=len(data_howick["AssemblyRef"].unique())
    prj=len(data_howick["PNUmber"].unique())
    
    howick_output = data_howick.groupby(['PNUmber', 'EndDay']).agg(
    Unique_AssemblyRef=('AssemblyRef', 'nunique'),
    Total_Studs=('Stud', 'count')
    ).reset_index()
    howick_output = howick_output.rename(columns={"PNUmber": "ProjectID"})


    howick_jobs['Delta_t_job']=round((howick_jobs["EndTime"]-howick_jobs["StartTime"]).dt.total_seconds() / (60),2)  # minutes
    jobs_output=howick_jobs.groupby(['ProjectID', 'EndDay']).agg(
    Delta_time_job=('Delta_t_job','sum')
    ).reset_index()

    print(howick_jobs)

    howick_output = pd.merge(howick_output, jobs_output, on=['ProjectID', 'EndDate'], how='inner')

    del jobs_output


    print("Howick Output",howick_output)

    # I need to load the howick work logs as well as I need to evaluate the 
    # Delta_t_uptime in each job and how many workers 

    # Mapping process driven events in howick_operator 
    # I want to differentiate between Pause and Stop events & Uptime based on App buttons 

    pause_conditions = ['General Break', 'Meeting', 'End of Shift', 'Other Job']
    howick_operator.loc[howick_operator['Remark'].isin(pause_conditions), 'LogType'] = 'Pause'

    howick_operator['Status'] = np.where(
    howick_operator['LogType'].isin(['Pause', 'Stop']),
    howick_operator['LogType'] + ' - ' + howick_operator['Remark'],
    howick_operator['LogType']
    )
    howick_operator.loc[howick_operator['LogType'].isin(['WorkStart', 'WorkResume']), 'Status'] = 'Uptime'



    work_status = (
    howick_operator[howick_operator['WorkerStatus'] == 'Uptime']
    .groupby(['ProjectID', 'EndDate', 'WorkerStatus'])
    .agg(
        Uptime_log=('Delta_t_log', 'sum'),
        Worker=('Worker','nunique')
        )
    .reset_index()
    )


    # Some events such as run of shift will run over even if the time is outside the shift
    # E.g., Work Status :End of Shift,  Start 15:55 23/07/2025 -> End 7:45 24/07/2025
    #  Work Status :Work Resume ,  7:45 24/07/2025 -> End 8:20 24/07/2025
    # I need to break this based on the day -> Work Status :End of Shift,  Start 15:55 23/07/2025 -> End 16:00 or 13:30 if Friday  24/07/2025
    #  Work Status :Work Resume  wont change 
    howick_operator['EndTime'] = howick_operator.apply(adjust_end_time_operator_logs, axis=1)
    howick_operator["Delta_t_log"]=round((howick_operator["EndTime"]-howick_operator["StartTime"]).dt.total_seconds() / 60,2)  # minutes

    ######################################################################
    ################## Howick Utilization Rate ###########################
    ######################################################################
     
    heatmap_data = pd.DataFrame(
        0, index=pd.Index(all_days, name='Date'), columns=pd.Index(all_times, name='Time')
    )
    # Now set Activity=1 where there is data:
    for row in slotter_range.itertuples(index=False):
        if row.Date in heatmap_data.index and row.Time in heatmap_data.columns:
            heatmap_data.loc[row.Date, row.Time] = 1  # Set 1 where active

    heatmap_data.to_csv("Heatmap.csv")        
    heatmap_data = heatmap_data.reset_index()  # 'Date' becomes a column
    heatmap_data = heatmap_data.reset_index().melt(
    id_vars='Date',
    var_name='Time',
    value_name='Activity'
    )
    # Convert Date and Time to strings for JSON serialization
    heatmap_data['Date'] = heatmap_data['Date'].astype(str)
    heatmap_data['Time'] = heatmap_data['Time'].astype(str)


    # Calculate daily utilization based on 15-mins chunks
    daily_utilization_rate,avg_util = calculate_utilization(heatmap_data)

    ######################################################################
    ################## Howick Run List ###################################
    ######################################################################



    if start_date and end_date: # sopra nell else 
        start = pd.to_datetime(start_date).date()
        end = (pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)).date()        
        howick_jobs= howick_jobs[(howick_jobs['StartDay'] >= start) & (howick_jobs['EndDay'] <= end)]
    

    run_list_howick = howick_jobs[['StartTime','EndTime','AssemblyRef', 'RevisionNo','Trolley']]
    run_list_howick = run_list_howick.sort_values(by='StartTime', ascending=True).reset_index(drop=True)



    ######################################################################
    ################## Returned variables ################################
    ######################################################################

    # 1 - data_howick: raw data of ERP data logs 
    # 2 - studs: amount of studs run
    # 3 - frame: amount of frames run 
    # 4 - avg_util: average utilization rate of the howick machine
    # 5- run_list_howick: table showing what has been run in the time window
    # along with the trolley location 
    # 6 - howick_output: studs and frames run per day and project
    # 7- Machine utilisation over the period 



    return data_howick, studs, frame, prj, avg_util,run_list_howick, howick_output, daily_utilization_rate


    

