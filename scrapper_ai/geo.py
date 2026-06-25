from geopy.geocoders import Nominatim
from typing import Tuple, Optional

def get_coordinates(location_name: str) -> Optional[Tuple[str, str]]:
    """
    Takes a location name and returns a tuple of (latitude, longitude) as strings.
    Returns None if the location cannot be found.
    """
    geolocator = Nominatim(user_agent="blinkit_scraper_ai_v1")
    try:
        location = geolocator.geocode(location_name)
        if location:
            return str(location.latitude), str(location.longitude)
    except Exception as e:
        print(f"Geocoding error for '{location_name}': {e}")
        
    return None
