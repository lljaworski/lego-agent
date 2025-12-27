"""
LEGO API Tools for fetching set information from Rebrickable and Brickset APIs.

These tools provide structured data about LEGO sets including:
- Set details (name, theme, year, piece count)
- Minifigures
- Images
- GTIN/EAN codes (via Brickset)
"""

import os
import requests
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class LegoAPIError(Exception):
    """Base exception for LEGO API errors."""
    pass


def search_lego_set(set_number: str) -> Dict[str, Any]:
    """
    Search for LEGO set information using Rebrickable API.

    This tool fetches comprehensive information about a LEGO set including:
    - Official set name
    - Theme/series
    - Release year
    - Number of pieces
    - Official product images
    - Set URL for additional information

    Args:
        set_number: LEGO set number (e.g., "75192", "10294", "21348")
                   Can be with or without variant suffix (e.g., "75192" or "75192-1")

    Returns:
        Dictionary containing:
        - found (bool): Whether the set was found
        - set_number (str): Full set number with variant
        - name (str): Official LEGO set name
        - year (int): Release year
        - theme_id (int): Theme identifier
        - num_parts (int): Total number of pieces
        - image_url (str): URL to official product image
        - set_url (str): URL to Rebrickable page for more details
        - error (str): Error message if not found

    Example:
        >>> result = search_lego_set("75192")
        >>> print(result['name'])
        'Millennium Falcon'
    """
    api_key = os.getenv("REBRICKABLE_API_KEY")

    if not api_key:
        return {
            "found": False,
            "error": "REBRICKABLE_API_KEY not set in environment variables. "
                    "Get your free API key at https://rebrickable.com/api/"
        }

    # Normalize set number - add -1 suffix if not present
    if "-" not in set_number:
        set_number = f"{set_number}-1"

    url = f"https://rebrickable.com/api/v3/lego/sets/{set_number}/"
    headers = {"Authorization": f"key {api_key}"}

    try:
        logger.info(f"Fetching LEGO set {set_number} from Rebrickable")
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            return {
                "found": True,
                "set_number": data.get("set_num"),
                "name": data.get("name"),
                "year": data.get("year"),
                "theme_id": data.get("theme_id"),
                "num_parts": data.get("num_parts"),
                "image_url": data.get("set_img_url"),
                "set_url": data.get("set_url"),
            }
        elif response.status_code == 404:
            return {
                "found": False,
                "error": f"LEGO set {set_number} not found in Rebrickable database. "
                        "Please verify the set number is correct."
            }
        else:
            return {
                "found": False,
                "error": f"API error: {response.status_code} - {response.text}"
            }
    except requests.RequestException as e:
        logger.error(f"Request failed for set {set_number}: {e}")
        return {
            "found": False,
            "error": f"Network error while fetching set data: {str(e)}"
        }


def get_set_minifigs(set_number: str) -> Dict[str, Any]:
    """
    Get list of minifigures included in a LEGO set.

    This tool retrieves all minifigures that come with a specific LEGO set,
    including their names and quantities.

    Args:
        set_number: LEGO set number (e.g., "75192", "10294")

    Returns:
        Dictionary containing:
        - found (bool): Whether minifigure data was found
        - count (int): Total number of minifigures
        - minifigs (list): List of minifigure dictionaries with:
            - set_num: Minifigure number
            - set_name: Minifigure name
            - set_img_url: Image URL
            - quantity: Number of this minifig in the set
        - error (str): Error message if any

    Example:
        >>> result = get_set_minifigs("75192")
        >>> print(f"This set includes {result['count']} minifigures")
    """
    api_key = os.getenv("REBRICKABLE_API_KEY")

    if not api_key:
        return {
            "found": False,
            "error": "REBRICKABLE_API_KEY not set in environment variables"
        }

    # Normalize set number
    if "-" not in set_number:
        set_number = f"{set_number}-1"

    url = f"https://rebrickable.com/api/v3/lego/sets/{set_number}/minifigs/"
    headers = {"Authorization": f"key {api_key}"}

    try:
        logger.info(f"Fetching minifigures for set {set_number}")
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])

            minifigs = []
            for item in results:
                minifig = item.get("set_minifig", {})
                minifigs.append({
                    "set_num": minifig.get("set_num"),
                    "set_name": minifig.get("set_name"),
                    "set_img_url": minifig.get("set_img_url"),
                    "quantity": item.get("quantity", 1)
                })

            return {
                "found": True,
                "count": len(minifigs),
                "minifigs": minifigs
            }
        elif response.status_code == 404:
            return {
                "found": True,
                "count": 0,
                "minifigs": [],
                "note": "Set found but no minifigures data available"
            }
        else:
            return {
                "found": False,
                "error": f"API error: {response.status_code}"
            }
    except requests.RequestException as e:
        logger.error(f"Request failed for minifigs {set_number}: {e}")
        return {
            "found": False,
            "error": f"Network error: {str(e)}"
        }


def get_set_alternate_images(set_number: str) -> Dict[str, Any]:
    """
    Get alternate/additional images for a LEGO set.

    This tool fetches additional product images beyond the main image,
    useful for creating comprehensive auction listings with multiple views.

    Args:
        set_number: LEGO set number (e.g., "75192")

    Returns:
        Dictionary containing:
        - found (bool): Whether images were found
        - count (int): Number of alternate images
        - images (list): List of image URL strings
        - error (str): Error message if any
    """
    api_key = os.getenv("REBRICKABLE_API_KEY")

    if not api_key:
        return {
            "found": False,
            "error": "REBRICKABLE_API_KEY not set"
        }

    # Normalize set number
    if "-" not in set_number:
        set_number = f"{set_number}-1"

    url = f"https://rebrickable.com/api/v3/lego/sets/{set_number}/alternates/"
    headers = {"Authorization": f"key {api_key}"}

    try:
        logger.info(f"Fetching alternate images for set {set_number}")
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            results = data.get("results", [])

            images = []
            for alt in results:
                if alt.get("set_img_url"):
                    images.append(alt["set_img_url"])

            return {
                "found": True,
                "count": len(images),
                "images": images
            }
        else:
            return {
                "found": True,
                "count": 0,
                "images": [],
                "note": "No alternate images available"
            }
    except requests.RequestException as e:
        logger.error(f"Request failed for alternate images {set_number}: {e}")
        return {
            "found": False,
            "error": f"Network error: {str(e)}"
        }


def get_brickset_set_info(set_number: str) -> Dict[str, Any]:
    """
    Get LEGO set information from Brickset API including GTIN/EAN codes.

    Brickset provides additional data not available in Rebrickable, particularly:
    - EAN/UPC barcodes (GTIN codes) - required for many Allegro categories
    - Retail pricing information
    - Age range recommendations
    - Detailed availability status

    Args:
        set_number: LEGO set number without variant (e.g., "75192", not "75192-1")

    Returns:
        Dictionary containing:
        - found (bool): Whether the set was found
        - number (str): Set number
        - name (str): Set name
        - year (int): Release year
        - theme (str): Theme name
        - subtheme (str): Subtheme name
        - pieces (int): Number of pieces
        - minifigs (int): Number of minifigures
        - ean_codes (list): List of EAN/UPC codes (GTIN)
        - age_range (dict): Min and max age
        - retail_price (dict): Price information by region
        - image (str): Image URL
        - error (str): Error message if any

    Example:
        >>> result = get_brickset_set_info("75192")
        >>> print(result['ean_codes'])
        ['5702015869386']
    """
    api_key = os.getenv("BRICKSET_API_KEY")

    if not api_key:
        return {
            "found": False,
            "error": "BRICKSET_API_KEY not set in environment variables. "
                    "Get your free API key at https://brickset.com/tools/webservices/requestkey"
        }

    # Remove variant suffix if present
    if "-" in set_number:
        set_number = set_number.split("-")[0]

    # Brickset uses a SOAP-style API
    url = "https://brickset.com/api/v3.asmx/getSets"
    params = {
        "apiKey": api_key,
        "userHash": "",  # Optional, only needed for user-specific data
        "params": f'{{"setNumber":"{set_number}"}}'
    }

    try:
        logger.info(f"Fetching LEGO set {set_number} from Brickset")
        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()
            sets = data.get("sets", [])

            if not sets:
                return {
                    "found": False,
                    "error": f"Set {set_number} not found in Brickset database"
                }

            # Take the first match (usually the main set)
            set_data = sets[0]

            # Extract EAN codes
            ean_codes = []
            if set_data.get("barcode", {}).get("EAN"):
                ean_codes.append(set_data["barcode"]["EAN"])
            if set_data.get("barcode", {}).get("UPC"):
                ean_codes.append(set_data["barcode"]["UPC"])

            # Extract age range
            age_range = {
                "min": set_data.get("ageRange", {}).get("min"),
                "max": set_data.get("ageRange", {}).get("max")
            }

            # Extract retail prices
            retail_price = {}
            if set_data.get("LEGOCom"):
                lego_com = set_data["LEGOCom"]
                if lego_com.get("US"):
                    retail_price["US"] = lego_com["US"].get("retailPrice")
                if lego_com.get("UK"):
                    retail_price["UK"] = lego_com["UK"].get("retailPrice")
                if lego_com.get("DE"):
                    retail_price["DE"] = lego_com["DE"].get("retailPrice")

            return {
                "found": True,
                "number": set_data.get("number"),
                "name": set_data.get("name"),
                "year": set_data.get("year"),
                "theme": set_data.get("theme"),
                "subtheme": set_data.get("subtheme"),
                "pieces": set_data.get("pieces"),
                "minifigs": set_data.get("minifigs"),
                "ean_codes": ean_codes,
                "age_range": age_range,
                "retail_price": retail_price,
                "image": set_data.get("image", {}).get("imageURL"),
                "thumbnail": set_data.get("image", {}).get("thumbnailURL")
            }
        else:
            return {
                "found": False,
                "error": f"Brickset API error: {response.status_code}"
            }
    except requests.RequestException as e:
        logger.error(f"Request failed for Brickset set {set_number}: {e}")
        return {
            "found": False,
            "error": f"Network error: {str(e)}"
        }
    except Exception as e:
        logger.error(f"Error parsing Brickset response: {e}")
        return {
            "found": False,
            "error": f"Error processing Brickset data: {str(e)}"
        }


def get_complete_set_info(set_number: str) -> Dict[str, Any]:
    """
    Get comprehensive LEGO set information from both Rebrickable and Brickset APIs.

    This is a convenience function that combines data from both APIs to provide
    the most complete information about a LEGO set. It's the recommended tool
    for getting all data needed for Allegro listings.

    Args:
        set_number: LEGO set number (e.g., "75192", "10294")

    Returns:
        Dictionary containing combined data from both APIs:
        - found (bool): Whether the set was found in at least one API
        - set_number (str): Set number
        - name (str): Official set name
        - year (int): Release year
        - theme (str): Theme name
        - subtheme (str): Subtheme name (if available)
        - num_parts (int): Number of pieces
        - minifigs_count (int): Number of minifigures
        - minifigs_details (list): Detailed minifigure information
        - age_range (dict): Age recommendation
        - gtin (str): Primary GTIN/EAN code for Allegro
        - all_ean_codes (list): All available EAN/UPC codes
        - images (list): All available image URLs
        - main_image (str): Primary product image URL
        - rebrickable_url (str): Link to Rebrickable page
        - retail_price (dict): Original retail prices by region
        - sources (dict): Which APIs provided data
        - errors (list): Any errors encountered

    Example:
        >>> result = get_complete_set_info("75192")
        >>> print(f"{result['name']} - {result['num_parts']} pieces")
        >>> print(f"GTIN: {result['gtin']}")
    """
    errors = []
    sources = {"rebrickable": False, "brickset": False}

    # Fetch from Rebrickable
    rebrickable_data = search_lego_set(set_number)
    if rebrickable_data.get("found"):
        sources["rebrickable"] = True
    elif rebrickable_data.get("error"):
        errors.append(f"Rebrickable: {rebrickable_data['error']}")

    # Fetch minifigures from Rebrickable
    minifigs_data = get_set_minifigs(set_number)
    minifigs_details = minifigs_data.get("minifigs", []) if minifigs_data.get("found") else []

    # Fetch from Brickset (for GTIN codes)
    brickset_data = get_brickset_set_info(set_number)
    if brickset_data.get("found"):
        sources["brickset"] = True
    elif brickset_data.get("error"):
        errors.append(f"Brickset: {brickset_data['error']}")

    # Check if we got data from at least one source
    if not (sources["rebrickable"] or sources["brickset"]):
        return {
            "found": False,
            "error": "Set not found in either Rebrickable or Brickset",
            "errors": errors
        }

    # Combine data, preferring Rebrickable for most fields, Brickset for EAN codes
    images = []
    if rebrickable_data.get("image_url"):
        images.append(rebrickable_data["image_url"])
    if brickset_data.get("image") and brickset_data["image"] not in images:
        images.append(brickset_data["image"])

    # Get primary GTIN (first EAN code if available)
    all_ean_codes = brickset_data.get("ean_codes", [])
    gtin = all_ean_codes[0] if all_ean_codes else None

    result = {
        "found": True,
        "set_number": rebrickable_data.get("set_number") or set_number,
        "name": rebrickable_data.get("name") or brickset_data.get("name"),
        "year": rebrickable_data.get("year") or brickset_data.get("year"),
        "theme": brickset_data.get("theme"),
        "subtheme": brickset_data.get("subtheme"),
        "num_parts": rebrickable_data.get("num_parts") or brickset_data.get("pieces"),
        "minifigs_count": brickset_data.get("minifigs") or len(minifigs_details),
        "minifigs_details": minifigs_details,
        "age_range": brickset_data.get("age_range", {}),
        "gtin": gtin,
        "all_ean_codes": all_ean_codes,
        "images": images,
        "main_image": images[0] if images else None,
        "rebrickable_url": rebrickable_data.get("set_url"),
        "retail_price": brickset_data.get("retail_price", {}),
        "sources": sources,
    }

    if errors:
        result["warnings"] = errors

    return result

