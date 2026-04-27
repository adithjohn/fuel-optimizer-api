
from rest_framework.views import APIView
from rest_framework.response import Response

from .geocoder import geocode_location, get_route, decode_polyline
from .fuel_service import plan_optimal_stops


class HealthView(APIView):
    def get(self, request):
        return Response({"status": "ok"})


class RoutePlannerView(APIView):
    def post(self, request):
        start = request.data.get("start")
        end = request.data.get("end")

        if not start or not end:
            return Response({"error": "start and end required"}, status=400)

        try:
            s_lat, s_lon = geocode_location(start)
            e_lat, e_lon = geocode_location(end)

            route = get_route(s_lat, s_lon, e_lat, e_lon)

            if "routes" not in route or not route["routes"]:
                return Response({"error": "Routing API failed", "details": route}, status=502)

            summary = route["routes"][0]["summary"]
            distance_miles = summary["distance"] * 0.000621371

            encoded_geometry = route["routes"][0]["geometry"]
            route_coords = decode_polyline(encoded_geometry)

            fuel_stops, total_cost = plan_optimal_stops(distance_miles)

            return Response({
                "start": start,
                "end": end,
                "distance_miles": round(distance_miles, 2),
                "map": {
                    "route_polyline": encoded_geometry,
                    "route_coords_preview": route_coords[:100],
                },
                "fuel_stops": fuel_stops,
                "total_cost": total_cost,
                "assumptions": {
                    "vehicle_mpg": 10,
                    "max_range_miles": 500,
                    "note": "Fuel CSV does not include station coordinates, so stops are placed at safe mile intervals and optimized by lowest listed fuel price."
                }
            })

        except Exception as e:
            return Response({"error": str(e)}, status=500)
