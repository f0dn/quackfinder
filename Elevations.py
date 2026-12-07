import time

import requests


class Elevations:
    @staticmethod
    def get_single_elevation(lat, lon, dataset="ned10m"):
        url = f"https://api.opentopodata.org/v1/{dataset}"
        params = {"locations": f"{lat},{lon}"}
        response = requests.get(url, params=params)
        data = response.json()
        return data["results"][0]["elevation"]

    @staticmethod
    def get_elevations_batch(coordinates, dataset="ned10m"):
        url = f"https://api.opentopodata.org/v1/{dataset}"
        elevations = []

        for i in range(0, len(coordinates), 100):
            chunk = coordinates[i : i + 100]
            locations_str = "|".join(f"{lat},{lon}" for lat, lon in chunk)

            response = requests.get(url, params={"locations": locations_str})
            response.raise_for_status()
            data = response.json()

            elevations.extend([res["elevation"] for res in data["results"]])

            if i + 100 < len(coordinates):
                time.sleep(1.1)

        return elevations

    def initialize_list(self):
        self.elevations = []

    def add_elevation(self, elevation):
        self.elevations.append(elevation)

    def get_elevations(self):
        return self.elevations
