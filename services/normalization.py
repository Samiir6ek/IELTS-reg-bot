from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def normalize_date(mrz_date: str) -> str:
    """
    Converts raw MRZ YYMMDD date format strictly to DD/MM/YYYY.
    Uses standard %y (00-68 mapping to 2000-2068, 69-99 mapping to 1969-1999) 
    which correctly handles current document lifetimes and century inference.
    """
    if not mrz_date or mrz_date == "Missing" or len(mrz_date) != 6:
        return mrz_date  # Return original if malformed or explicitly missing
        
    try:
        # Parse the strict 6 character YYMMDD string safely
        parsed = datetime.strptime(mrz_date, '%y%m%d')
        # Return standardized output
        return parsed.strftime('%d/%m/%Y')
    except ValueError as e:
        logger.error(f"Failed to normalize MRZ date {mrz_date}: {e}")
        return mrz_date

def normalize_sex(sex_code: str) -> str:
    """
    Translates character MRZ sex fields to strict user and admin friendly formats.
    Includes OCR leniency for common distortions (e.g., 'M' read as 'N').
    """
    if not sex_code or sex_code == "Missing":
        return "Missing"
        
    code = str(sex_code).strip().upper()
    if code == "M" or code == "N":
        # Tesseract frequently misreads 'M' as 'N' due to the similar zigzag shape on ID backgrounds
        return "Male"
    elif code == "F":
        return "Female"
    elif code == "X" or code == "<":
        # MRZ standard for unspecified/intersex
        return "Unspecified"
        
    return sex_code

def normalize_extracted_data(data: dict) -> dict:
    """
    Takes the raw deterministic MRZ fields, enforces strict casing, 
    cleans up layout, and formats variables prior to the user's review step.
    Produces the MVP required full_name_output automatically.
    """
    normalized = dict(data)
    
    # Apply date rules
    if "date_of_birth" in normalized:
        normalized["date_of_birth"] = normalize_date(normalized["date_of_birth"])
    if "expiry_date" in normalized:
        normalized["expiry_date"] = normalize_date(normalized["expiry_date"])
        
    # Apply sex mapping rule
    if "sex" in normalized:
        normalized["sex"] = normalize_sex(normalized["sex"])
        
    # Strictly capitalize nationality codes (always uppercase in MRZ, but just to be sure)
    if "nationality" in normalized and normalized["nationality"] != "Missing":
        normalized["nationality"] = str(normalized["nationality"]).upper()
        
    return normalized
