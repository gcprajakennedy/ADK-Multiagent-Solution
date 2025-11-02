"""
Google Maps Platform service for location and route information
"""
import logging
from typing import Dict, Any, List, Optional, Tuple
import googlemaps
from datetime import datetime

from app.core.config import settings

logger = logging.getLogger(__name__)

class MapsService:
    """Service for Google Maps Platform operations"""
    
    def __init__(self):
        """Initialize Maps service"""
        self.client = None
        self.enabled = False
        
        try:
            # Only initialize if API key is provided
            if settings.GOOGLE_MAPS_API_KEY and settings.GOOGLE_MAPS_API_KEY.strip():
                self.client = googlemaps.Client(key=settings.GOOGLE_MAPS_API_KEY)
                self.enabled = True
                logger.info("✅ Google Maps service initialized successfully")
            else:
                logger.warning("⚠️  Google Maps API key not provided - Maps features will be disabled")
        except Exception as e:
            logger.warning(f"⚠️  Failed to initialize Maps service: {str(e)} - Maps features will be disabled")
    
    async def geocode_location(self, address: str) -> Optional[Dict[str, Any]]:
        """
        Geocode an address to get coordinates and place details
        
        Args:
            address: Address to geocode
            
        Returns:
            Location details with coordinates
        """
        if not self.enabled or not self.client:
            logger.warning("Maps service not enabled, returning mock location data")
            return {
                'formatted_address': address,
                'latitude': 28.6139,  # Default to Delhi coordinates
                'longitude': 77.2090,
                'place_id': f'mock_place_{address}',
                'types': ['locality']
            }
        
        try:
            result = self.client.geocode(address)
            
            if result:
                location = result[0]
                return {
                    'formatted_address': location['formatted_address'],
                    'latitude': location['geometry']['location']['lat'],
                    'longitude': location['geometry']['location']['lng'],
                    'place_id': location['place_id'],
                    'types': location.get('types', [])
                }
            return None
        except Exception as e:
            logger.error(f"Error geocoding location: {str(e)}")
            return None
    
    async def reverse_geocode(self, latitude: float, longitude: float) -> Optional[Dict[str, Any]]:
        """
        Reverse geocode coordinates to get address
        
        Args:
            latitude: Latitude
            longitude: Longitude
            
        Returns:
            Address details
        """
        if not self.enabled or not self.client:
            return {
                'formatted_address': f"Location at {latitude}, {longitude}",
                'place_id': f'mock_place_{latitude}_{longitude}',
                'address_components': []
            }
        
        try:
            result = self.client.reverse_geocode((latitude, longitude))
            
            if result:
                location = result[0]
                return {
                    'formatted_address': location['formatted_address'],
                    'place_id': location['place_id'],
                    'address_components': location.get('address_components', [])
                }
            return None
        except Exception as e:
            logger.error(f"Error reverse geocoding: {str(e)}")
            return None
    
    async def get_place_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a place
        
        Args:
            place_id: Google Place ID
            
        Returns:
            Place details
        """
        if not self.enabled or not self.client:
            return None
        
        try:
            result = self.client.place(
                place_id,
                fields=[
                    'name', 'formatted_address', 'geometry', 'rating',
                    'opening_hours', 'formatted_phone_number', 'website',
                    'photos', 'reviews', 'types', 'price_level'
                ]
            )
            
            if result.get('status') == 'OK':
                return result['result']
            return None
        except Exception as e:
            logger.error(f"Error getting place details: {str(e)}")
            return None
    
    async def search_nearby_places(
        self,
        latitude: float,
        longitude: float,
        radius: int = 5000,
        place_type: Optional[str] = None,
        keyword: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for nearby places
        
        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius: Search radius in meters (default 5km)
            place_type: Type of place (restaurant, hotel, etc.)
            keyword: Search keyword
            
        Returns:
            List of nearby places
        """
        if not self.enabled or not self.client:
            return []
        
        try:
            result = self.client.places_nearby(
                location=(latitude, longitude),
                radius=radius,
                type=place_type,
                keyword=keyword
            )
            
            places = []
            if result.get('status') == 'OK':
                for place in result.get('results', []):
                    places.append({
                        'name': place.get('name'),
                        'place_id': place.get('place_id'),
                        'address': place.get('vicinity'),
                        'latitude': place['geometry']['location']['lat'],
                        'longitude': place['geometry']['location']['lng'],
                        'rating': place.get('rating'),
                        'types': place.get('types', []),
                        'price_level': place.get('price_level'),
                        'open_now': place.get('opening_hours', {}).get('open_now')
                    })
            
            return places
        except Exception as e:
            logger.error(f"Error searching nearby places: {str(e)}")
            return []
    
    async def calculate_route(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        mode: str = 'driving',
        waypoints: Optional[List[Tuple[float, float]]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Calculate route between origin and destination
        
        Args:
            origin: Origin coordinates (lat, lng)
            destination: Destination coordinates (lat, lng)
            mode: Travel mode (driving, walking, transit, bicycling)
            waypoints: Optional waypoints
            
        Returns:
            Route information
        """
        if not self.enabled or not self.client:
            return None
        
        try:
            directions = self.client.directions(
                origin=origin,
                destination=destination,
                mode=mode,
                waypoints=waypoints,
                departure_time=datetime.now()
            )
            
            if directions:
                route = directions[0]
                leg = route['legs'][0]
                
                return {
                    'distance': leg['distance']['text'],
                    'distance_meters': leg['distance']['value'],
                    'duration': leg['duration']['text'],
                    'duration_seconds': leg['duration']['value'],
                    'start_address': leg['start_address'],
                    'end_address': leg['end_address'],
                    'steps': [
                        {
                            'instruction': step['html_instructions'],
                            'distance': step['distance']['text'],
                            'duration': step['duration']['text']
                        }
                        for step in leg['steps']
                    ],
                    'polyline': route['overview_polyline']['points']
                }
            return None
        except Exception as e:
            logger.error(f"Error calculating route: {str(e)}")
            return None
    
    async def get_distance_matrix(
        self,
        origins: List[Tuple[float, float]],
        destinations: List[Tuple[float, float]],
        mode: str = 'driving'
    ) -> Optional[Dict[str, Any]]:
        """
        Get distance matrix for multiple origins and destinations
        
        Args:
            origins: List of origin coordinates
            destinations: List of destination coordinates
            mode: Travel mode
            
        Returns:
            Distance matrix
        """
        if not self.enabled or not self.client:
            return None
        
        try:
            result = self.client.distance_matrix(
                origins=origins,
                destinations=destinations,
                mode=mode,
                departure_time=datetime.now()
            )
            
            if result.get('status') == 'OK':
                return result
            return None
        except Exception as e:
            logger.error(f"Error getting distance matrix: {str(e)}")
            return None
    
    async def search_places(
        self,
        query: str,
        location: Optional[Tuple[float, float]] = None,
        radius: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for places by text query
        
        Args:
            query: Search query
            location: Optional center location
            radius: Optional search radius
            
        Returns:
            List of matching places
        """
        if not self.enabled or not self.client:
            return []
        
        try:
            result = self.client.places(
                query=query,
                location=location,
                radius=radius
            )
            
            places = []
            if result.get('status') == 'OK':
                for place in result.get('results', []):
                    places.append({
                        'name': place.get('name'),
                        'place_id': place.get('place_id'),
                        'address': place.get('formatted_address'),
                        'latitude': place['geometry']['location']['lat'],
                        'longitude': place['geometry']['location']['lng'],
                        'rating': place.get('rating'),
                        'types': place.get('types', [])
                    })
            
            return places
        except Exception as e:
            logger.error(f"Error searching places: {str(e)}")
            return []
    
    async def get_place_photo_url(
        self,
        photo_reference: str,
        max_width: int = 400
    ) -> Optional[str]:
        """
        Get URL for a place photo
        
        Args:
            photo_reference: Photo reference from place details
            max_width: Maximum width of photo
            
        Returns:
            Photo URL
        """
        try:
            url = f"https://maps.googleapis.com/maps/api/place/photo"
            url += f"?maxwidth={max_width}"
            url += f"&photo_reference={photo_reference}"
            url += f"&key={settings.GOOGLE_MAPS_API_KEY}"
            return url
        except Exception as e:
            logger.error(f"Error getting place photo URL: {str(e)}")
            return None
