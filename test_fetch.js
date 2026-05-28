const { fetchAgriculturalNews } = require('./mobile/src/api/newsService.js');
fetchAgriculturalNews().then(d => console.log('OK', d.length)).catch(e => console.log('ERROR:', e.message));
