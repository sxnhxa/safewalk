from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
# [중요] routing.py에서 니가 만든 함수 import
from ai.routing import find_route_coords

router = APIRouter()

class RouteRequest(BaseModel):
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float

@router.post("/route/calculate")
async def get_safe_route(request: Request, route_req: RouteRequest):
    graph = request.app.state.graph
    if graph is None:
        raise HTTPException(status_code=503, detail="Map data is loading...")

    result = find_route_coords(
        graph,
        route_req.start_lat,
        route_req.start_lon,
        route_req.end_lat,
        route_req.end_lon
    )

    if not result:
        raise HTTPException(status_code=404, detail="No path found.")

    return result

