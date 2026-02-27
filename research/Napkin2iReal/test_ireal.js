const fs = require('fs');
const path = require('path');
const irealReader = require('../.repos/ireal-reader/index.js');

const inputPath = process.argv[2];

if (!inputPath) {
    console.error("Please provide a file URL or path");
    process.exit(1);
}

// Constructing a string that strictly matches the 7-part logic in index.js
// Logic: [title, composer, style, key, music, bpm, repeats]
// Music part must contain the prefix "1r34LbKcu7" for parseMusic to work.
const musicData = "1r34LbKcu7XyQ"; // Minimal valid music string (prefix + empty/end token)
const validTestString = `irealb://Test Title=Test Composer=Test Style=C=${musicData}=120=3`;

console.log("Testing with constructed valid string:", validTestString);

try {
    const result = irealReader(validTestString);
    console.log(JSON.stringify(result, null, 2));
} catch (e) {
    console.error("Error parsing:", e);
    // Print stack trace if available
    if (e.stack) console.error(e.stack);
}
