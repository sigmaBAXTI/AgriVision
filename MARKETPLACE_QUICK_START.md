# 🛒 Marketplace Integration - Quick Start Guide

## What's Been Created

### 1. **Dataset Documentation** 
📄 `MARKETPLACE_DATA_INTEGRATION.md`
- Complete dataset structure and schema
- Field mapping to UI components
- Implementation recommendations
- Data-driven features guide

### 2. **Data Service Layer**
📱 `mobile/src/services/marketplaceDataService.js`
- Pre-loaded with 7 featured products from `/dataset/featured_products.json`
- Provides 15+ utility functions for marketplace operations
- Handles data normalization and enrichment

## Quick Usage Examples

### Get All Products
```javascript
import { getMarketplaceProducts } from '../services/marketplaceDataService';

const products = getMarketplaceProducts();
// Returns array of normalized products
```

### Get Categories with Stats
```javascript
import { getCategories } from '../services/marketplaceDataService';

const categories = getCategories();
// Returns: [
//   { id: 'machinery', name: 'Texnika', icon: '🚜', count: 3, avg_rating: 4.8 },
//   { id: 'irrigation', name: 'Sug\'orish', icon: '💧', count: 2, avg_rating: 4.7 },
//   ...
// ]
```

### Get Top Deals
```javascript
import { getTopDeals } from '../services/marketplaceDataService';

const deals = getTopDeals(5);
// Returns top 5 discounted products sorted by discount %
```

### Search Products
```javascript
import { searchProducts } from '../services/marketplaceDataService';

const results = searchProducts('traktor');
// Returns all products matching "traktor" in title/description/brand/seller
```

### Get Stock Status
```javascript
import { getStockStatus } from '../services/marketplaceDataService';

const status = getStockStatus(3);
// Returns: { label: 'Juda kam: 3', color: '#e74c3c', emoji: '🔴' }
```

## Available Functions

| Function | Returns | Example |
|----------|---------|---------|
| `getMarketplaceProducts()` | All products (normalized) | All 7 featured items |
| `getCategories()` | Categories with stats | 5 categories |
| `getTopDeals(limit)` | Top discounted products | `getTopDeals(3)` |
| `getProductsByCategory(id)` | Products in category | `getProductsByCategory('seeds')` |
| `searchProducts(query)` | Matching products | `searchProducts('nasos')` |
| `getSellers()` | All sellers with ratings | 7 sellers |
| `getMarketplaceStats()` | Overall statistics | Total, avg rating, etc. |
| `getProductsByRegion(code)` | Products from region | `getProductsByRegion('TOS')` |
| `getFeaturedProducts(limit)` | Best products for homepage | `getFeaturedProducts(8)` |
| `formatPrice(price)` | Formatted price string | `formatPrice(20962940)` |
| `getStockStatus(qty)` | Stock badge info | Color, emoji, label |

## Data Structure Example

```javascript
{
  id: "P100136",
  title: "Diskali borona",
  category_name: "Texnika",
  category_icon: "🚜",
  brand: "Kubota",
  seller_name: "Baraka Service",
  region_name: "Xorazm",
  original_price: 26203680,
  price: 20962940,
  discount_pct: 20,
  stock_qty: 10,
  rating_avg: 5.0,
  reviews_count: 24,
  image_url: "https://example.com/images/machinery/diskali-borona-P100136.jpg",
  description: "Diskali borona — Kubota brendi...",
  display_price: "20,962,940 so'm",
  stock_status: {
    label: "Juda kam: 10",
    color: "#e74c3c",
    emoji: "🔴"
  }
}
```

## Integration with MarketplaceScreen

Update `mobile/src/screens/MarketplaceScreen.js`:

```javascript
import { getMarketplaceProducts, getCategories } from '../services/marketplaceDataService';

// In fetchProducts function, add fallback:
const fetchProducts = async () => {
  try {
    // Try API first
    const data = await requestFirstAvailable(['/marketplace/products', '/products']);
    const normalized = data.map(item => normalizeProduct(item));
    setProducts(normalized);
  } catch (error) {
    // Fallback to mock data
    console.log('Loading mock marketplace data...');
    const mockProducts = getMarketplaceProducts();
    setProducts(mockProducts);
  }
};

// In fetchCategories, add fallback:
const fetchCategories = async () => {
  try {
    const data = await requestFirstAvailable(['/marketplace/categories']);
    setCategories([{ name: "Barchasi" }, ...data]);
  } catch (error) {
    // Use mock categories
    const mockCategories = getCategories();
    setCategories([
      { name: "Barchasi" },
      ...mockCategories.map(c => ({ name: c.name }))
    ]);
  }
};
```

## Data Categories Available

### 🚜 Texnika (Machinery) - 3 products
- Diskali borona (Disk harrow)
- Chopiq apparat (Harvester)
- Mini traktor (Mini tractor)

### 💧 Sug'orish (Irrigation) - 2 products
- Nasos (Water pumps)
- Various water systems

### 🌱 Urug'lar (Seeds) - 1 product
- Pomidor urug'i (Tomato seeds)

### 🧪 Agrokimyo (Agrochemicals) - 1 product
- Yaproq o'g'iti (Leaf fertilizer)

### 🌾 O'g'itlar (Fertilizers) - 1 product
- Karbamid (Urea fertilizer)

## Current Dataset Stats

- **Total Products**: 7 featured items
- **Total Sellers**: 7 verified sellers
- **Total Categories**: 5
- **Average Rating**: 4.7★
- **Discounted Items**: 7 (all 20% off)
- **Total Stock**: 727 units
- **Regions Covered**: 6 (Xorazm, Toshkent, Surxondaryo, Farg'ona, Buxoro)

## Next Steps for Full Integration

1. ✅ **Data Service Created** - Ready to use
2. ⏳ **Add product images** - Update image URLs or use placeholders
3. ⏳ **Implement stock badge** - Use `stock_status` object
4. ⏳ **Add category filter** - Use `getProductsByCategory()`
5. ⏳ **Implement search** - Use `searchProducts()`
6. ⏳ **Add seller profiles** - Use `getSellers()`
7. ⏳ **Create seller detail page** - Show products by seller
8. ⏳ **Add price history** - Integrate `/dataset/price_history.csv`
9. ⏳ **Display reviews** - Integrate `/dataset/reviews.csv`
10. ⏳ **Regional filtering** - Use `getProductsByRegion()`

## File Locations

| File | Location | Purpose |
|------|----------|---------|
| Data Service | `mobile/src/services/marketplaceDataService.js` | Core functionality |
| Integration Guide | `MARKETPLACE_DATA_INTEGRATION.md` | Detailed documentation |
| Dataset (Raw) | `dataset/agrivision_mock_data/featured_products.json` | Source data |
| Marketplace UI | `mobile/src/screens/MarketplaceScreen.js` | Display component |
| Product Card | `mobile/src/components/ProductCard.js` | Product tile |

## Uzbek Terminology Reference

| Uz Term | English | Context |
|---------|---------|---------|
| Do'kon | Store/Marketplace | Header title |
| Mahsulotlar | Products | List title |
| Narx | Price | Price label |
| So'm | Soum (currency) | Price unit |
| Sharhlar | Reviews | Review count suffix |
| Mavjud | Available | Stock indicator |
| Sotuvda yo'q | Out of stock | Stock status |
| Tekstnika | Machinery | Category |
| Sug'orish | Irrigation | Category |
| O'g'itlar | Fertilizers | Category |
| Urug'lar | Seeds | Category |
| Agrokimyo | Agrochemicals | Category |

---

**Ready to use!** Import and start using the marketplace data service in your mobile components. 🎉
