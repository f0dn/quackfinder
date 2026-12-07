import osmnx as ox
from Point import Point


class Points:

    def __init__(self):
        self.points = []

    def get_points_within_distance(lat, lon, dist):
        center = (lat, lon)
        G = ox.graph_from_point(center, dist=dist, network_type="walk")

        node_points = [(data["y"], data["x"]) for _, data in G.nodes(data=True)]
        return node_points


    def get_lat_and_lon(street_name):
        lat, lon = ox.geocode(street_name)
        print(f"Latitude: {lat}, Longtitude: {lon}")
        return lat, lon


    def get_length_of_street(lat_orig, lon_orig, lat_dest, lon_dest, dist):
        orig_point = (lat_orig, lon_orig)
        dest_point = (lat_dest, lon_dest)

        G = ox.graph_from_point(orig_point, dist=dist, network_type="walk")

        orig_node = ox.distance.nearest_nodes(G, X=orig_point[1], Y=orig_point[0])
        dest_node = ox.distance.nearest_nodes(G, X=dest_point[1], Y=dest_point[0])

        route = ox.shortest_path(G, orig_node, dest_node, weight="length")

        route_gdf = ox.routing.route_to_gdf(G, route, weight="length")
        total_length = route_gdf["length"].sum()

        return total_length

    def append_points(self, lat, lon):
        point = Point(lat, lon)
        self.points.append(point)

    def get_points(self):
        return self.points
