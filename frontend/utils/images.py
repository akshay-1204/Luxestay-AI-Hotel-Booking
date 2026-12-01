"""
Curated high-resolution photography and styling assets for hotel booking UI.
Uses high-quality, fast-loading Unsplash CDN images with optimized sizing.
"""

# Mapping of hotel names / keywords to curated imagery
HOTEL_IMAGES = {
    "palace": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=900&q=80",
    "grand": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=900&q=80",
    "lake": "https://images.unsplash.com/photo-1582719508461-905c673771fd?auto=format&fit=crop&w=900&q=80",
    "residency": "https://images.unsplash.com/photo-1571896349842-33c89424de2d?auto=format&fit=crop&w=900&q=80",
    "tech": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=900&q=80",
    "executive": "https://images.unsplash.com/photo-1566665797739-1674de7a421a?auto=format&fit=crop&w=900&q=80",
    "suites": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=900&q=80",
    "resort": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=900&q=80",
    "heritage": "https://images.unsplash.com/photo-1549294413-26f195200c16?auto=format&fit=crop&w=900&q=80",
}

# Room categories imagery
ROOM_IMAGES = {
    "deluxe": "https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=800&q=80",
    "executive": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80",
    "suite": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
    "standard": "https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?auto=format&fit=crop&w=800&q=80",
    "presidential": "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?auto=format&fit=crop&w=800&q=80",
    "single": "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=800&q=80",
    "double": "https://images.unsplash.com/photo-1591088398332-8a7791972843?auto=format&fit=crop&w=800&q=80",
}

HERO_BANNER = "https://images.unsplash.com/photo-1571003123894-1f0594d2b5d9?auto=format&fit=crop&w=1600&q=80"

DEFAULT_HOTEL_IMG = "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=900&q=80"
DEFAULT_ROOM_IMG = "https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=800&q=80"

def get_hotel_image(hotel_name: str, location: str = "") -> str:
    """Returns a matching high quality image URL based on hotel name or location."""
    name_lower = (hotel_name or "").lower()
    loc_lower = (location or "").lower()
    
    for key, url in HOTEL_IMAGES.items():
        if key in name_lower or key in loc_lower:
            return url
    
    # Hash name to deterministically pick a nice image from the pool
    pool = list(HOTEL_IMAGES.values())
    idx = sum(ord(c) for c in (hotel_name or "hotel")) % len(pool)
    return pool[idx]

def get_room_image(room_type: str) -> str:
    """Returns a matching high quality room photo based on room type."""
    type_lower = (room_type or "").lower()
    for key, url in ROOM_IMAGES.items():
        if key in type_lower:
            return url
    return DEFAULT_ROOM_IMG
