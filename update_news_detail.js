const fs = require('fs');

let content = fs.readFileSync('mobile/src/screens/NewsDetailScreen.js', 'utf8');

// Ensure Linking is imported from react-native
if (!content.includes('Linking')) {
    content = content.replace("import { StyleSheet, View, Text, ScrollView, Image, TouchableOpacity } from 'react-native';", "import { StyleSheet, View, Text, ScrollView, Image, TouchableOpacity, Linking, Platform } from 'react-native';");
}

// Remove the whole <View style={styles.header}>...</View> inside the return statement
content = content.replace(/<View style=\{styles\.header\}>[\s\S]*?<\/View>/, '');

// Append link handling
const newLinkSection = `
                    {news.source_url && (
                        <TouchableOpacity style={styles.sourceButton} onPress={() => Linking.openURL(news.source_url)}>
                            <Text style={styles.sourceButtonText}>Manbaga o'tish: {news.source}</Text>
                        </TouchableOpacity>
                    )}
                </View>
`;
content = content.replace(/<\/View>\s*<\/ScrollView>/, newLinkSection + '\n            </ScrollView>');

// Add style for sourceButton
const newStyle = `    sourceButton: {
        marginTop: 25,
        backgroundColor: 'rgba(76, 175, 80, 0.1)',
        paddingVertical: 12,
        paddingHorizontal: 20,
        borderRadius: 8,
        alignItems: 'center',
    },
    sourceButtonText: {
        color: theme.colors.primary,
        fontWeight: 'bold',
        fontSize: 16,
    },
});`;
content = content.replace(/}\);$/, newStyle);

fs.writeFileSync('mobile/src/screens/NewsDetailScreen.js', content);
