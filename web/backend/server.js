const express = require('express');
const cors = require('cors');
const fs = require('fs');
const path = require('path');

const app = express();
const PORT = 5000;

app.use(cors());
app.use(express.json());

// Path to dataset
const DATASET_PATH = path.join(__dirname, '../../dataset/agrivision_mock_data/agrivision_mock_data.json');

// In-memory data store
let DB = {
    products: [],
    categories: [],
    sellers: [],
    price_history: [], // We might need to generate this if not in JSON
    reviews: []
};

// Load Data
try {
    console.log("Loading dataset from:", DATASET_PATH);
    const rawData = fs.readFileSync(DATASET_PATH, 'utf8');
    const jsonData = JSON.parse(rawData);

    DB.products = jsonData.products || [];
    DB.categories = jsonData.categories || [];
    DB.sellers = jsonData.sellers || [];

    // If price history is not in the main JSON, we might need to load it from CSV or mock it for now.
    // The user mentioned price_history.csv exists, but requested to use the JSON. 
    // Let's assume for this step we serve what's in the JSON, or mock if missing.

    console.log(`✅ Data Loaded: ${DB.products.length} products, ${DB.categories.length} categories.`);
} catch (error) {
    console.error("❌ Error loading dataset:", error.message);
}

// --- Routes ---

// 1. Get All Products (with filters)
app.get('/api/products', (req, res) => {
    let results = DB.products;
    const { category, search, min_price, max_price, sort, limit } = req.query;

    // Filter by Category
    if (category) {
        results = results.filter(p => p.category_id === category);
    }

    // Filter by Search
    if (search) {
        const q = search.toLowerCase();
        results = results.filter(p =>
            p.title.toLowerCase().includes(q) ||
            (p.description_uz && p.description_uz.toLowerCase().includes(q))
        );
    }

    // Filter by Price
    if (min_price) results = results.filter(p => p.final_price_uzs >= Number(min_price));
    if (max_price) results = results.filter(p => p.final_price_uzs <= Number(max_price));

    // Sort
    if (sort === 'price_asc') results.sort((a, b) => a.final_price_uzs - b.final_price_uzs);
    if (sort === 'price_desc') results.sort((a, b) => b.final_price_uzs - a.final_price_uzs);
    if (sort === 'rating') results.sort((a, b) => b.rating_avg - a.rating_avg);

    // Limit
    if (limit) {
        results = results.slice(0, Number(limit));
    }

    res.json(results);
});

// 2. Get Single Product
app.get('/api/products/:id', (req, res) => {
    const product = DB.products.find(p => p.product_id === req.params.id);
    if (product) {
        res.json(product);
    } else {
        res.status(404).json({ message: "Product not found" });
    }
});

// 3. Get Categories
app.get('/api/categories', (req, res) => {
    res.json(DB.categories);
});

// 4. Get Featured (Best rated products)
app.get('/api/featured', (req, res) => {
    const featured = [...DB.products]
        .sort((a, b) => b.rating_avg - a.rating_avg)
        .slice(0, 8);
    res.json(featured);
});

// 5. Get Seller Details
app.get('/api/sellers/:id', (req, res) => {
    const seller = DB.sellers.find(s => s.seller_id === req.params.id);
    if (seller) {
        // Find seller products
        const sellerProducts = DB.products.filter(p => p.seller_id === req.params.id);
        res.json({ ...seller, products: sellerProducts });
    } else {
        res.status(404).json({ message: "Seller not found" });
    }
});

// 6. Get Price History (Mock Generation based on current price if missing)
app.get('/api/price-history', (req, res) => {
    const { product_id } = req.query;
    const product = DB.products.find(p => p.product_id === product_id);

    if (!product) return res.status(404).json({ message: "Product not found" });

    // Generate mock history for now (6 months)
    const history = [];
    let currentPrice = product.final_price_uzs;
    const months = 6;

    for (let i = months; i >= 0; i--) {
        const date = new Date();
        date.setMonth(date.getMonth() - i);

        // Random fluctuation
        const fluctuation = (Math.random() - 0.5) * 0.1; // +/- 5%
        const price = Math.round(currentPrice * (1 + (fluctuation * i))); // Diverge more as we go back in time

        history.push({
            date: date.toISOString().split('T')[0],
            price: price
        });
    }

    res.json(history);
});

// Start Server
app.listen(PORT, () => {
    console.log(`🚀 AgriVision Backend running on http://localhost:${PORT}`);
});
