# Tests for every endpoint in quackfinder/flask_test.py:
#   POST /points, PUT /points/<index>, GET /points, GET /calculate-route, GET /
# The POST/PUT tests record how the routes treat lat/lng right now, including values
# they probably shouldn't accept. Update them when the routes start checking lat/lng.
import pytest

from quackfinder.flask_test import main

# Saved before every test, so PUT /points/0 always has a point to move
START = [40.9, -73.1]

# What each endpoint returns when the point is saved
SAVED_STATUS = {"POST": 201, "PUT": 200}


@pytest.fixture
def client():
    # main() builds a new app with an empty clicked_points list,
    # so each test starts with only START saved
    client = main().test_client()
    client.post("/points", json={"lat": START[0], "lng": START[1]})
    return client


def send_point(client, method, body):
    # POST adds a point; PUT moves the start point (index 0)
    if method == "POST":
        return client.post("/points", json=body)
    return client.put("/points/0", json=body)


def saved_points(client):
    return client.get("/points").get_json()["points"]


@pytest.mark.parametrize("method", ["POST", "PUT"])
@pytest.mark.parametrize("body, expected", [
    ({"lat": 40.9153, "lng": -73.1231}, [40.9153, -73.1231]),  # a normal point
    ({"lat": 90, "lng": 180}, [90.0, 180.0]),                  # edges of the map
    ({"lat": -90, "lng": -180}, [-90.0, -180.0]),
    # There's no range or type check yet, so these are saved too:
    ({"lat": 999, "lng": -500}, [999.0, -500.0]),              # off the map
    ({"lat": "45.5", "lng": "12"}, [45.5, 12.0]),              # numbers sent as strings
    ({"lat": " 45.5 ", "lng": "1_0"}, [45.5, 10.0]),           # float() ignores spaces and _
    ({"lat": True, "lng": False}, [1.0, 0.0]),                 # true/false become 1 and 0
])
def test_point_is_saved(client, method, body, expected):
    res = send_point(client, method, body)
    assert res.status_code == SAVED_STATUS[method]
    assert res.get_json() == expected
    assert expected in saved_points(client)


@pytest.mark.parametrize("method", ["POST", "PUT"])
def test_nan_and_infinity_are_saved(client, method):
    # float("nan") and float("inf") work, so these are saved as well.
    # The response is [NaN,Infinity], which browsers can't read as JSON.
    res = send_point(client, method, {"lat": "nan", "lng": "inf"})
    assert res.status_code == SAVED_STATUS[method]
    assert res.get_data(as_text=True).strip() == "[NaN,Infinity]"


@pytest.mark.parametrize("method", ["POST", "PUT"])
@pytest.mark.parametrize("body", [
    {"lat": "abc", "lng": 0},  # float("abc") raises ValueError
    {"lat": "", "lng": 0},     # float("") raises ValueError
    {"lat": None, "lng": 0},   # float(None) raises TypeError
    {"lng": 0},                # data["lat"] raises KeyError
    {"lat": 0},                # data["lng"] raises KeyError
    [40.9, -73.1],             # data["lat"] on a list raises TypeError
])
def test_bad_point_crashes_the_route(client, method, body):
    # The route raises an error, so Flask answers 500 and nothing is saved
    res = send_point(client, method, body)
    assert res.status_code == 500
    assert saved_points(client) == [START]


def test_third_post_replaces_end_point(client):
    client.post("/points", json={"lat": 41, "lng": -73})
    client.post("/points", json={"lat": 42, "lng": -74})
    assert saved_points(client) == [START, [42.0, -74.0]]


def test_put_to_missing_point_is_404(client):
    # only the start point (index 0) exists
    res = client.put("/points/1", json={"lat": 41, "lng": -73})
    assert res.status_code == 404
    assert saved_points(client) == [START]


# --- GET /points ---

def test_get_points_starts_empty():
    # a brand-new app, without the START point the fixture adds
    res = main().test_client().get("/points")
    assert res.status_code == 200
    assert res.get_json() == {"count": 0, "points": []}


def test_get_points_lists_saved_points(client):
    client.post("/points", json={"lat": 41, "lng": -73})
    res = client.get("/points")
    assert res.status_code == 200
    assert res.get_json() == {"count": 2, "points": [START, [41.0, -73.0]]}


# --- GET /calculate-route ---

def test_route_needs_two_points(client):
    # only START is saved
    res = client.get("/calculate-route")
    assert res.status_code == 400
    assert res.get_json() == {"error": "Two points are required"}


def test_route_between_two_points(client):
    client.post("/points", json={"lat": 41, "lng": -73})
    res = client.get("/calculate-route")
    assert res.status_code == 200
    # test_distras goes start -> [start lat, end lng] -> [end lat, start lng] -> end
    assert res.get_json() == {
        "route": [[40.9, -73.1], [40.9, -73.0], [41.0, -73.1], [41.0, -73.0]]
    }


# --- GET / (the map page) ---

def test_home_page_shows_the_map(client):
    res = client.get("/")
    assert res.status_code == 200
    page = res.get_data(as_text=True)
    assert "QuackFinder Map" in page
    assert "/static/main.js" in page  # the map loads the JavaScript file


def test_home_page_with_two_points(client):
    # with 2 points, home() also works out the route before drawing the map
    client.post("/points", json={"lat": 41, "lng": -73})
    assert client.get("/").status_code == 200


def test_main_js_is_served(client):
    with client.get("/static/main.js") as res:
        assert res.status_code == 200
        assert "function setupClickReporter" in res.get_data(as_text=True)
