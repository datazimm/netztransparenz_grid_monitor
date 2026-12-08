from datetime import timedelta

DOMAIN = "netztransparenz_grid_monitor"
CONF_CLIENT_ID = "client_id"
CONF_CLIENT_SECRET = "client_secret"
TOKEN_URL = "https://identity.netztransparenz.de/users/connect/token"
API_BASE = "https://ds.netztransparenz.de/api/v1"
TRAFFIC_LIGHT_PATH = "/data/Trafficlight"
HEALTH_PATH = "/health"
SCAN_INTERVAL = timedelta(seconds=60)
