import urllib.parse
import json
import os

class IRealGenerator:
    """
    Workflow B: The Generator.
    Converts a JSON Grid object into an iReal Pro URI string (irealb://).
    Implements the 'obfusc50' proprietary scrambling algorithm to be compatible with modern iReal Pro.
    """

    def _obfusc50(self, block):
        """
        Symmetric obfuscation/de-obfuscation algorithm.
        Swaps outer 5 chars and specific inner range.
        Logic derived from pyRealParser.
        """
        if len(block) < 50:
            return block # Should usually be padded to 50 if it's the last block? 
            # Actually, standard behavior is to pad with 'X' or similar if strict block mode, 
            # but iReal strings often end with a partial block. 
            # Let's trust that partial blocks aren't scrambled or handle logic later.
            # UPDATE: Per pyRealParser, it slices 50 at a time. Partial blocks simply appended.
            # But we are SCRAMBLING. We must ensure we replicate the encoding behavior.
            return block

        result = list(block)
        # Swap 0-4 with 49-45
        for i in range(5):
            temp = result[i]
            result[i] = result[49 - i]
            result[49 - i] = temp
        
        # Swap 10-23 with 39-26
        for i in range(10, 24):
            temp = result[i]
            result[i] = result[49 - i]
            result[49 - i] = temp
            
        return "".join(result)

    def scramble(self, plain_string):
        """
        Applies obfusc50 to the string in 50-char chunks.
        The prefix '1r34LbKcu7' is NOT part of the scrambled block, it is prepended to it.
        """
        s = plain_string
        
        result = ""
        while len(s) > 50:
            block = s[:50]
            result += self._obfusc50(block)
            s = s[50:]
        
        # Append remaining (unscrambled if < 50? pyRealParser implies last chunk is left alone if < 50 during unscramble loop)
        # But for valid obfuscation, we should probably pad or just append.
        # Based on observed behavior, we append the remainder.
        result += s
        
        return "1r34LbKcu7" + result

    def generate_ireal_string(self, grid_data: dict) -> dict:
        """
        Input: Grid JSON
        Output: Dict with 'uri' and 'html_link'
        Ported from valid JS logic which enforces token slots.
        """
        try:
            # 1. Header Metadata
            title = grid_data.get("title", "Untitled Song")
            composer = grid_data.get("composer", "Unknown")
            if not composer or not composer.strip(): composer = "Unknown"
            style = grid_data.get("style", "Medium Swing")
            if not style or not style.strip(): style = "Medium Swing"
            key = grid_data.get("key", "C")
            if not key or not key.strip(): key = "C"
            
            # 2. MUSIC STRING SANITIZATION & TOKEN SLOT ENFORCER
            music = grid_data.get("music", "")
            
            # Step A: Basic cleanup
            import re
            music = music.strip().replace('\r', '').replace('\n', '')
            music = re.sub(r'```json', '', music, flags=re.IGNORECASE)
            music = music.replace('```', '')

            # Step B: Symbol Translation Safety
            music = music.replace('%', 'x')
            music = music.replace('ø', 'h').replace('∆', '^').replace('|:', '{').replace(':|', '}')
            music = music.replace('sus4', 'sus').replace('Sus4', 'sus') # Normalize sus
            music = music.replace('B-7', 'Bb^7') # Temporary specific fix for common OCR error mentioned
            
            # Step C: Delimiter & Marker Logic
            # Repeats supersede barlines
            music = re.sub(r'\|\s*\{', '{', music)
            music = re.sub(r'\{\s*\|', '{', music)
            music = re.sub(r'\}\s*\|', '}', music)
            music = re.sub(r'\|\s*\}', '}', music)
            music = re.sub(r'\|\s*\|', '|', music)
            music = re.sub(r'\|\|\s*\{', '{', music) 
            music = re.sub(r'\}\s*\|\|', '}', music)
            music = re.sub(r'(\*[A-Za-z])(\{)', r'\2\1', music) # Ensure {*A order
            
            # Step D: THE TOKEN SLOT ENFORCER (1-4 Chords Logic)
            # Split by structural delimiters: | { } [ ]
            # Using capturing group to keep delimiters
            segments = re.split(r'([|{}\[\]])', music)
            segments = [s for s in segments if s] # Filter empty strings
            
            processed_segments = []
            
            for seg in segments:
                # Leave structural delimiters alone
                if re.match(r'^[|{}\[\]]$', seg):
                    processed_segments.append(seg)
                    continue
                
                content = seg
                
                # 1. Extract Markers
                markers = re.findall(r'(\*[A-Za-z])|(N\d)', content)
                # re.findall returns tuples if multiple groups, flatten and join
                marker_string = ""
                for m_tuple in markers:
                    marker_string += "".join([g for g in m_tuple if g])
                
                # 2. Extract Musical Content
                raw_music = content
                # Remove markers from raw_music
                for m_tuple in markers:
                    m_val = "".join([g for g in m_tuple if g])
                    raw_music = raw_music.replace(m_val, '')
                
                raw_music = raw_music.strip()
                
                # 3. Tokenize
                tokens = [t for t in re.split(r'\s+', raw_music) if t]
                
                # --- REBUILD BAR BASED ON CHORD COUNT ---
                if len(tokens) == 0:
                    processed_segments.append('    ') # 4 spaces for empty? No, JS said '    '
                elif tokens[0] == 'x':
                    processed_segments.append(marker_string + ' x  ')
                
                # 1 Chord (Beat 1)
                elif len(tokens) == 1:
                    processed_segments.append(marker_string + tokens[0] + '   ')
                
                # 2 Chords (Beats 1 & 3)
                elif len(tokens) == 2:
                    processed_segments.append(marker_string + tokens[0] + ' ' + tokens[1] + ' ')
                
                # 3 Chords (Beats 1, 3, 4)
                elif len(tokens) == 3:
                    processed_segments.append(marker_string + tokens[0] + ' ' + tokens[1] + tokens[2])
                    
                # 4 Chords (All beats)
                elif len(tokens) >= 4:
                    processed_segments.append(marker_string + "".join(tokens[:4]))
                
                else:
                    processed_segments.append(seg) # Fallback
            
            music = "".join(processed_segments)
            
            # Step E: END OF STRING SANITIZER
            # Remove trailing pipes (| or ||) BEFORE checking for brackets.
            music = music.strip()
            while music.endswith('|'):
                music = music[:-1]
            
            # Step F: Wrapper Integrity (THE FIX)
            if not music.startswith("["):
                music = "[" + music
            
            # FIX: Check if it ends with } OR ].
            if not music.endswith("]") and not music.endswith("}"):
                music = music + "]"
                
            # Step G: Time Signature
            if not music.startswith("[T"):
                music = music.replace("[", "[T44")
                
            # 4. Construct URL
            # Note: The JS example constructs rawString then encodes.
            # irealbook://Title=Composer=Style=Key=n=Body
            
            e_title = urllib.parse.quote(str(title))
            e_composer = urllib.parse.quote(str(composer))
            e_style = urllib.parse.quote(str(style))
            e_key = urllib.parse.quote(str(key))
            e_body = urllib.parse.quote(music)
            
            final_uri = f"irealbook://{e_title}={e_composer}={e_style}={e_key}=n={e_body}"
            
            return {
                "uri": final_uri,
                "html_link": f'<a href="{final_uri}">{title} - Click to Import</a>',
                "raw_data": music
            }

        except Exception as e:
            return {"error": str(e)}

    def _get_safe_filename(self, title):
        # Ensure safe filename (ASCII only)
        safe_title = "".join([c for c in title if (c.isalnum() and c.isascii()) or c==' ']).strip().replace(' ', '_')
        if not safe_title:
            safe_title = "chart"
        return safe_title

    def generate_html_file(self, grid_data: dict, ireal_result: dict, output_dir: str) -> str:
        """
        Generates the HTML file using the updated styling.
        """
        title = grid_data.get("title", "Untitled Song")
        composer = grid_data.get("composer", "Unknown")
        style = grid_data.get("style", "Medium Swing")
        key = grid_data.get("key", "C")
        
        uri = ireal_result.get("uri", "")
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title}</title>
    <style>
        body {{ font-family: Helvetica, Arial, sans-serif; background-color: #1b2730; color: #e6e3da; text-align: center; padding: 40px 20px; }}
        h2 {{ margin-bottom: 5px; color: #fff; }}
        .meta {{ color: #94d5ff; font-size: 0.9em; margin-bottom: 30px; }}
        .btn {{ display: inline-block; padding: 18px 30px; background-color: #94d5ff; color: #1b2730; text-decoration: none; font-weight: bold; border-radius: 8px; font-size: 18px; }}
        .footer {{ margin-top: 50px; font-size: 0.7em; color: #555; }}
    </style>
</head>
<body>
    <h2>{title}</h2>
    <div class="meta">{composer} • {style} • {key}</div>
    <a class="btn" href="{uri}">Import Song into iReal Pro</a>
    <div class="footer">Generated by AI Chart Automation</div>
</body>
</html>
"""
        
        filename = f"{self._get_safe_filename(title)}.html"
        file_path = os.path.join(output_dir, filename)
        
        # Ensure directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)
            
        return file_path

if __name__ == "__main__":
    test_data = {
        "title": "Blue Bossa",
        "composer": "Kenny Dorham",
        "style": "Bossa Nova",
        "key": "Cm",
        "measures": [
            {"chords": ["Cm7"], "end_barline": "|"},
            {"chords": ["Cm7"], "end_barline": "|"},
            {"chords": ["Fm7"], "end_barline": "|"},
            {"chords": ["Bb7"], "end_barline": "||"}
        ]
    }
    
    generator = IRealGenerator()
    result = generator.generate_ireal_string(test_data)
    print("Generated URI:")
    print(result.get("uri"))
