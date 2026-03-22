import logging
from passporteye import read_mrz

logger = logging.getLogger(__name__)

def extract_mrz_data(image_path: str) -> dict:
    """
    Reads an image from the given path, deterministically finds the MRZ zone, 
    and returns a dictionary with the extracted candidate fields.
    
    If it fails to read or a field is absent, it returns the field as "Missing".
    """
    # Core target fields initialized with distinct 'Missing' flags
    result = {
        "first_name": "Missing",
        "last_name": "Missing",
        "sex": "Missing",
        "nationality": "Missing",
        "passport_or_document_number": "Missing",
        "date_of_birth": "Missing",
        "expiry_date": "Missing",
        "personal_number": "Missing",
    }
    
    try:
        # read_mrz extracts the MRZ zone deterministically using OCR boundaries
        mrz = read_mrz(image_path, save_roi=False)
        
        if mrz is None:
            logger.warning(f"Could not find or read MRZ zone in image: {image_path}")
            return result
        
        # Convert the parsed MRZ object to a dictionary for safe key retrieval
        mrz_data = mrz.to_dict()
        
        # Map fields to our strict schema
        if mrz_data.get("names"):
            result["first_name"] = mrz_data.get("names")
            
        if mrz_data.get("surname"):
            result["last_name"] = mrz_data.get("surname")
            
        if mrz_data.get("sex"):
            result["sex"] = mrz_data.get("sex")
            
        if mrz_data.get("nationality"):
            result["nationality"] = mrz_data.get("nationality")
            
        if mrz_data.get("number"):
            result["passport_or_document_number"] = mrz_data.get("number")
            
        if mrz_data.get("date_of_birth"):
            # MRZ native dates are YYMMDD. Normalization happens in Ticket 6!
            result["date_of_birth"] = mrz_data.get("date_of_birth")
            
        if mrz_data.get("expiration_date"):
            result["expiry_date"] = mrz_data.get("expiration_date")
            
        # Parse Personal Number carefully (called 'personal_number' or 'optional' in some libraries)
        raw_personal = mrz_data.get("personal_number")
        if raw_personal and str(raw_personal).replace("<", "").strip():
            result["personal_number"] = str(raw_personal).replace("<", "").strip()
            
        # Clean up the ubiquitous MRZ filler character '<' across all extracted fields
        for key, value in result.items():
            if value != "Missing":
                # Replaces consecutive filler characters with space and strips edges
                result[key] = str(value).replace("<", " ").strip()
                
    except Exception as e:
        logger.error(f"Error during deterministic MRZ extraction on {image_path}: {e}")
        # Returns the default "Missing" state safely preventing crashes
        
    return result
