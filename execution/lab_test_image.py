import json
import sys
import os
from workflow_extractor import GridExtractor
from workflow_generator import IRealGenerator

def run_iteration(image_path):
    if not os.path.exists(image_path):
        print(f"Error: Image not found at {image_path}")
        return

    print(f"--- Iterating on: {os.path.basename(image_path)} ---")
    
    # 1. Extraction
    extractor = GridExtractor()
    grid_data = extractor.extract_grid(image_path)
    
    print("\n[EXTRACTED JSON]")
    print(json.dumps(grid_data, indent=2))
    
    if "error" in grid_data:
        print("Extraction failed. Stopping iteration.")
        return

    # 2. Generation
    generator = IRealGenerator()
    ireal_result = generator.generate_ireal_string(grid_data)
    
    print("\n[GENERATED IREAL]")
    if "uri" in ireal_result:
        print(f"URI: {ireal_result['uri']}")
        print(f"Raw String: {ireal_result.get('raw_data')}")
    else:
        print(f"Generation Failed: {ireal_result.get('error')}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python lab_test_image.py <image_path>")
    else:
        run_iteration(sys.argv[1])
