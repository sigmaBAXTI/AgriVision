const fs = require('fs');

let content = fs.readFileSync('mobile/src/screens/HomeScreen.js', 'utf8');

// Ensure paddingBottom inside contentContainerStyle
content = content.replace("contentContainerStyle={styles.scrollContent}", "contentContainerStyle={[styles.scrollContent, { paddingBottom: 100 }]}");

fs.writeFileSync('mobile/src/screens/HomeScreen.js', content);
