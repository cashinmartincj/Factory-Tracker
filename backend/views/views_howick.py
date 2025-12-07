from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from backend.pre_processing.howick_area.main_howick import stats_howick_machine


class HowickStatsView(APIView):
    """
    Handles all manufacturing stats in one view.
    Calls manufacturing_output() only once per request.
    """
    def get(self, request, stat_type=None):
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")

        try:
            (
                studs, frame, prj, avg_util,waste_tot, len_tot, 
                howick_output, run_list_howick,daily_utilization_rate,
                coil_changes,coil_profile_consumption,
                coil_consumption_daily,grouped_daily_logs, 
                grouped_worker_logs,  grouped_status_logs
            ) = stats_howick_machine(start_date, end_date)

            stats_map = {
                "studs_run": studs,
                "frames_run": frame,
                "projects": prj,
                "avg_howick_util": avg_util,
                "waste": waste_tot,
                "len_run": len_tot, 
                "howick_output": howick_output.to_dict(orient="records"), 
                "run_list_howick": run_list_howick.to_dict(orient="records"),
                "daily_utilization_rate":daily_utilization_rate.to_dict(orient="records"),
                "coil_changes": coil_changes.to_dict(orient="records"),
                "coil_profile_consumption": coil_profile_consumption.to_dict(orient="records"),
                "coil_consumption_daily": coil_consumption_daily.to_dict(orient="records"),
                "grouped_daily_logs": grouped_daily_logs.to_dict(orient="records"),
                "grouped_worker_logs": grouped_worker_logs.to_dict(orient="records"),
                "grouped_worker_logs": grouped_status_logs.to_dict(orient="records"),


            }

            if stat_type == "all":
                return Response(stats_map, status=status.HTTP_200_OK)

            if stat_type in stats_map:
                return Response({stat_type: stats_map[stat_type]}, status=status.HTTP_200_OK)

            return Response({"error": f"Invalid stat type '{stat_type}'"}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
