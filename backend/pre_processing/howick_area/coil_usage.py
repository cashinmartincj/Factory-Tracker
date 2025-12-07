import pandas as pd
import numpy as np


def coil_consumption(data_howick):

    # Coil Consumption
    coil_changes=data_howick[~data_howick['PNUmber'].isin([None, 'Manual Components','Initial Waste'])] 
    coil_changes = coil_changes.groupby('date_only').agg(
        projects_run=('PNUmber', 'nunique'),              
        projects_ids=('PNUmber', lambda x: list(x.unique())),  
        changes =('Profile_mm', 'nunique'),             
        coil_profiles=('Profile_mm', lambda x: [int(v) if float(v).is_integer() else float(v) for v in x.unique()])
    ).reset_index()

    coil_profile_consumption=  data_howick.groupby(['Profile_mm']).agg(
    total_waste=('Waste_mm', 'sum'),
    length=('StudLen_mm', 'sum'),

    ).reset_index()
    coil_profile_consumption['total_waste']=round(coil_profile_consumption['total_waste']/1000,2)
    coil_profile_consumption['length']=round(coil_profile_consumption['length']/1000,2)


    waste_tot = round(coil_profile_consumption["total_waste"].sum(),2) # meters
    len_tot = round(coil_profile_consumption["length"].sum(),2) # meters

    coil_consumption_daily = data_howick.groupby(['PNUmber', 'date_only']).agg(
    total_waste=('Waste_mm', 'sum'),
    length=('StudLen_mm', 'sum')  
    ).reset_index()

    coil_consumption_daily['total_waste']=round(coil_consumption_daily['total_waste']/1000,2)
    coil_consumption_daily['length']=round(coil_consumption_daily['length']/1000,2)


    ######################################################################
    ################## Returned variables ################################
    ######################################################################

    # 1-  waste_tot: total waste over the period
    # 2-  len_tot: total length run over the period 
    # 3-  coil_changes: daily summary of projects run and coil changes
    # they do not consider as coil change a replacement of the same coil 
    # 4-  coil_profile_consumption: for each coil profile-> total waste and total length run
    # 5-  coil_consumption_daily: for each day and project -> total waste and total length run


    return waste_tot, len_tot,coil_changes,coil_profile_consumption,coil_consumption_daily