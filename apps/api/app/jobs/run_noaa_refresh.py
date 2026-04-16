from app.services.noaa_refresh_service import refresh_all_stations_cache

if __name__ == "__main__":
    result = refresh_all_stations_cache()
    print(result)