from .manufacturing_stats import manufacturing_howick
from .coil_usage import coil_consumption
from .headcount_stats import headcount_output



def stats_howick_machine(start_date, end_date):

    ####################################################################################################
    ###########################   RETURNED STATS  ######################################################
    ####################################################################################################
    
    # 1 - data_howick: raw data of ERP data logs 
    # 2 - studs: amount of studs run
    # 3 - frame: amount of frames run 
    # 4 - avg_util: average utilization rate of the howick machine
    # 5- run_list_howick: table showing what has been run in the time window
    # along with the trolley location 
    # 6 - howick_output: studs and frames run per day and project
    # 7- Machine utilisation over the period 

    data_howick, studs, frame, prj, avg_util,run_list_howick, howick_output, daily_utilization_rate=manufacturing_howick(start_date, end_date)
    
    ####################################################################################################
    ###########################   RETURNED STATS  ######################################################
    ####################################################################################################
    # 1-  waste_tot: total waste over the period
    # 2-  len_tot: total length run over the period 
    # 3-  coil_changes: daily summary of projects run and coil changes
    # they do not consider as coil change a replacement of the same coil 
    # 4-  coil_profile_consumption: for each coil profile-> total waste and total length run
    # 5-  coil_consumption_daily: for each day and project -> total waste and total length run


    waste_tot, len_tot,coil_changes,coil_profile_consumption,coil_consumption_daily=coil_consumption(data_howick)

    ####################################################################################################
    ###########################   RETURNED STATS  ######################################################
    ####################################################################################################
   
    # 1- grouped_daily_logs: for each worker: start and end day for status and uptime
    # 2-grouped_worker_logs: for each worker absolute status time. To add the percentage given the jobsheet app
    # 3- grouped_status_logs: share of each status over the period
    
    grouped_daily_logs, grouped_worker_logs, grouped_status_logs= headcount_output(start_date, end_date)



    return studs, frame, prj, avg_util,waste_tot, len_tot, howick_output, run_list_howick,daily_utilization_rate,coil_changes,coil_profile_consumption,coil_consumption_daily,grouped_daily_logs, grouped_worker_logs, grouped_status_logs