import os
import sys
import json
import asyncio
from workflow_extractor import GridExtractor
from workflow_generator import IRealGenerator
import logging

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_test(image_input, output_dir_name, expected_html_path):
    # 1. Setup Output Directory
    output_dir = os.path.join("Test_Images", "Iterative_Test_Files", output_dir_name)
    os.makedirs(output_dir, exist_ok=True)
    
    # 2. Files
    image_path = os.path.abspath(image_input)
    
    # 3. Extraction (Workflow A)
    logging.info(f"Starting extraction for: {image_path}")
    extractor = GridExtractor()
    grid_data = extractor.extract_grid(image_path)
    
    if "error" in grid_data:
        logging.error(f"Extraction failed: {grid_data['error']}")
        return
        
    logging.info("Extraction complete. Grid data:")
    # print(json.dumps(grid_data, indent=2))
    
    # 4. Save Grid Data for inspection
    with open(os.path.join(output_dir, "grid_data.json"), "w") as f:
        json.dump(grid_data, f, indent=2)

    # 5. Generation (Workflow B)
    logging.info("Starting generation...")
    generator = IRealGenerator()
    ireal_result = generator.generate_ireal_string(grid_data)
    
    if "error" in ireal_result:
        logging.error(f"Generation failed: {ireal_result['error']}")
        return

    # 6. HTML File Creation
    generated_html_path = generator.generate_html_file(grid_data, ireal_result, output_dir)
    logging.info(f"Generated HTML: {generated_html_path}")
    
    # 7. Comparison Logic
    compare_results(generated_html_path, expected_html_path)

def compare_results(generated_path, expected_path):
    logging.info("\n--- COMPARISON ---")
    
    # Read Generated
    with open(generated_path, "r", encoding="utf-8") as f:
        gen_content = f.read()
        
    # Read Expected
    with open(expected_path, "r", encoding="utf-8") as f:
        exp_content = f.read()

    # Extract Links
    import re
    # Pattern to extract href="irealb://..." or irealbook://
    # Note: Expectation file uses irealb://... 
    # Our generator uses irealbook://...
    
    link_pattern = re.compile(r'href="(ireal[^"]+)"')
    
    gen_match = link_pattern.search(gen_content)
    exp_match = link_pattern.search(exp_content)
    
    gen_link = gen_match.group(1) if gen_match else "NOT FOUND"
    exp_link = exp_match.group(1) if exp_match else "NOT FOUND"
    
    logging.info(f"Generated Link: {gen_link}")
    logging.info(f"Expected Link:  {exp_link}")
    
    # Basic Validation
    if gen_link == "NOT FOUND":
        logging.error("FAILED: Could not find iReal link in generated output.")
        return

    # Decode and compare parts
    # Expected: irealb://New%20Blues=Unknown==Medium%20Swing=C=0=1r34LbKcu7...
    # Generated: irealbook://New%20Blues=Composer=...
    
    # 1. Check Protocol
    if gen_link.startswith("irealbook://") and exp_link.startswith("irealb://"):
        logging.warning("PROTOCOL MISMATCH: Generated uses 'irealbook://', Expected uses 'irealb://'. (We intentionally switched to irealbook, so this might be okay if valid).")
        
    # 2. Check Title
    if "New%20Blues" not in gen_link:
        logging.error("TITLE MISMATCH: 'New Blues' not found in link.")
    else:
        logging.info("Title check passed.")
        
    # 3. Check Body Scramble/Chords
    # Only if we aren't scrambling, we can check for plain chords
    # Expected is SCRAMBLED (starts with 1r34...).
    # Generated is PLAIN (should contain |C7| etc).
    
    if "1r34LbKcu7" in gen_link:
         logging.info("Scramble detected in generated link.")
    else:
         logging.info("No scramble in generated link (Plain text format).")

    # 4. Check Body/Chords content
    # Extract the 'body' part of the generated link
    # irealbook://Title=Composer=Style=Key=n=BODY
    parts = gen_link.split('=')
    if len(parts) >= 6:
        body = parts[5]
        # Decode body
        import urllib.parse
        decoded_body = urllib.parse.unquote(body)
        
        # Replace special OCR tokens with iReal symbols for comparison
        # This assumes the generator outputs these tokens, which it should.
        # This is a temporary measure for comparison, the generator itself should handle this.
        processed_body = decoded_body.replace("Delta", "^7").replace("delta", "^7")
        processed_body = processed_body.replace("Phi", "h7").replace("phi", "h7") # Half-diminished
        
        logging.info(f"Generated Chord String (processed): {processed_body}")
        
        # Verify if it matches structure (very basic check)
        if "{" in processed_body and "}" in processed_body:
             logging.info("Chord string contains repeat formatting {} which suggests section structure.")
        else:
             logging.info("Chord string is missing explicit Repeat Braces {} (might be okay if not present in source).")
    else:
        logging.error("Generated link format is invalid (fewer than 6 parts).")

    logging.info("--- END COMPARISON ---")


    # TODO: Add logic to replace special chord names with iReal symbols
    # 'Delta' -> '^7'
    # 'phi' -> 'h7'
    # 'Bb_delta' -> 'Bb^7'
    # This should be done in Workflow Generator, not here, but flagging it.

    # 4. Check for Body/Chords content is already handled above in the block starting at line 109


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output_dir", required=True)
    parser.add_argument("--expected", required=True)
    
    args = parser.parse_args()
    
    run_test(args.input, args.output_dir, args.expected)
