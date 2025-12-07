from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from backend.pre_processing.jigs_area.main_jigs import stats_assembly_jigs


class JigsStatsView(APIView):
    """
    Handles all manufacturing stats in one view.
    Calls manufacturing_output() only once per request.
    """
    def get(self, request, stat_type=None):
        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")

        try:
            (
                start, end , full_jigs_jobs, ass_frames, studs,screws,
                prj,assembly_output,aggregate_status_logs, 
                aggregate_workers_logs,worker_jigs_jobsheet
            ) = stats_assembly_jigs(start_date, end_date)

            stats_map = {
                "start_date": str(start.isoformat()) if start else "None",
                "end_date": str(end.isoformat()) if end else "None",
                "full_jigs_jobs": full_jigs_jobs.to_dict(orient="records"),
                "assembled_frames": ass_frames,
                "studs_fitted": studs,
                "screws_fitted": screws,
                "projects": prj,
                "assembly_output": assembly_output.to_dict(orient="records"),
                "aggregate_status_logs": aggregate_status_logs.to_dict(orient="records"),
                "aggregate_workers_logs": aggregate_workers_logs.to_dict(orient="records"), 
                "worker_jigs_jobsheet": worker_jigs_jobsheet.to_dict(orient="records")
            }

            if stat_type == "all":
                return Response(stats_map, status=status.HTTP_200_OK)

            if stat_type in stats_map:
                return Response({stat_type: stats_map[stat_type]}, status=status.HTTP_200_OK)

            return Response({"error": f"Invalid stat type '{stat_type}'"}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
