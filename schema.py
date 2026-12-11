COLUMNS = [
    "source", "listing_id", "listing_url", "listing_date",
    "city", "neighborhood", "property_type", "transaction_type",
    "price_mad", "surface_m2", "bedrooms", "bathrooms", "floor",
    "condition", "garage", "elevator", "furnished", "terrace",
    "description"
]

RENAME_MAP = {
    "price": "price_mad",
    "surface": "surface_m2",
    "rooms": "bedrooms",
    "district": "neighborhood",
    "url": "listing_url",
    "date": "listing_date",
}
