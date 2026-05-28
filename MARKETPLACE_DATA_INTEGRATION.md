# Marketplace Data Integration Guide
## Mobile App - Do'kon (Marketplace) Menu

---

## 📊 Available Dataset Summary

### Data Source Location
- **Path**: `/dataset/agrivision_mock_data/`
- **Files**: 
  - `featured_products.json` (Top 25 featured agricultural products)
  - `products.csv` (Comprehensive product catalog)
  - `sellers.csv` (Seller information)
  - `reviews.csv` (Customer reviews)
  - `price_history.csv` (Price trends)
  - `agrivision_mock_data.json` (Master data reference)

### Current Data Structure (featured_products.json)

```json
{
  "product_id": "P100136",
  "category_id": "machinery",
  "category_name_uz": "Texnika",
  "title": "Diskali borona",
  "brand": "Kubota",
  "seller_id": "S1021",
  "seller_name": "Baraka Service",
  "region_code": "XOR",
  "region_name": "Xorazm",
  "unit": "to'plam",
  "price_uzs": 26203680,
  "discount_pct": 20,
  "final_price_uzs": 20962940,
  "stock_qty": 10,
  "rating_avg": 5.0,
  "reviews_count": 24,
  "image_url": "https://example.com/images/machinery/diskali-borona-P100136.jpg",
  "created_at": "2026-02-04",
  "description_uz": "Diskali borona — Kubota brendi. Qo'llash bo'yicha ko'rsatma...",
  "specs_json": "{\"type\": \"Diskali borona\", \"origin\": \"RU\"...}"
}
```

### Product Categories (from data)
1. **Texnika** (Machinery) - Tractors, borona, cultivators, motors
2. **Sug'orish** (Irrigation) - Pumps, sprinklers, drip systems
3. **Agrokimyo** (Agrochemicals) - Fungicides, herbicides, pesticides
4. **Urug'lar** (Seeds) - Tomato seeds, melon seeds, potato seeds
5. **O'g'itlar** (Fertilizers) - Urea, nitrate, potassium chloride

---

## 🔄 Integration Steps for Mobile App

### Step 1: Create Marketplace Mock Data Service
**File**: `mobile/src/services/marketplaceDataService.js`

```javascript
// Import dataset from /dataset folder
import featuredProductsData from '../../dataset/agrivision_mock_data/featured_products.json';

export const getMarketplaceData = () => {
  return {
    products: featuredProductsData,
    categories: extractUniqueCategories(featuredProductsData),
    stats: generateMarketplaceStats(featuredProductsData),
  };
};

export const extractUniqueCategories = (products) => {
  const categories = new Set();
  products.forEach(p => {
    categories.add({
      id: p.category_id,
      name: p.category_name_uz
    });
  });
  return Array.from(categories);
};

export const generateMarketplaceStats = (products) => {
  return {
    totalProducts: products.length,
    totalSellers: new Set(products.map(p => p.seller_id)).size,
    avgRating: (products.reduce((sum, p) => sum + p.rating_avg, 0) / products.length).toFixed(2),
    discountedProducts: products.filter(p => p.discount_pct > 0).length,
  };
};
```

### Step 2: Update MarketplaceScreen.js
**Current Implementation**: Uses API endpoints
**Enhancement**: Add fallback to local mock data

```javascript
// In fetchProducts function, add as fallback:
const fetchProducts = async () => {
  try {
    const data = await requestFirstAvailable([
      '/marketplace/products',
      '/products',
    ]);
    // ... existing code
  } catch (error) {
    console.warn("API failed, loading mock data...");
    const mockData = await import('../services/marketplaceDataService');
    const { products } = mockData.getMarketplaceData();
    // ... process and set products
  }
};
```

### Step 3: Product Mapping
Map dataset fields to UI components:

| Dataset Field | UI Usage | Display |
|---|---|---|
| `title` | Product name | Large text |
| `final_price_uzs` | Price display | "XXXXX so'm" |
| `category_name_uz` | Category filter | Pills/chips |
| `rating_avg` | Star rating | 1-5 stars |
| `reviews_count` | Review badge | "(XX sharhlar)" |
| `image_url` | Product image | GridView thumbnail |
| `seller_name` | Vendor info | Small text below price |
| `stock_qty` | Availability | "Mavjud: X ta" |
| `discount_pct` | Sale badge | "-20%" label |
| `description_uz` | Product detail | Detail screen |

---

## 📱 Current UI Components Using This Data

### MarketplaceScreen Features:
✅ **Header**: "Do'kon" title + Shopping bag icon  
✅ **Search**: Text input to search products  
✅ **Categories**: Horizontal scrollable category filter  
✅ **Sorting**: Price (asc/desc), Name (A-Z/Z-A)  
✅ **Products Grid**: 2-column grid layout  
✅ **ProductCard**: Individual product display  

### Expected UI Output:
- **Top Section**: Featured deals (20% discounts visible)
- **Categories**: Texnika, Sug'orish, Agrokimyo, Urug'lar, O'g'itlar
- **Product Cards**: Show image, name, price with discount, rating, seller
- **Search Results**: Dynamic filtering by product name/category
- **Sort Options**: 5 sort modes with emoji icons

---

## 🎯 Data-Driven Features to Implement

### Feature 1: Top Deals Section
Display top 5 products by discount:
```
1. Diskali borona - 20% off - 20.9M so'm (was 26.2M)
2. Mini traktor - 20% off - 79.3M so'm (was 99.1M)
...
```

### Feature 2: Category-Wise Stats
Show category overview:
```
- Texnika: 8 products, avg rating 4.3★
- Sug'orish: 8 products, avg rating 4.5★
- O'g'itlar: 7 products, avg rating 4.3★
- Urug'lar: 5 products, avg rating 4.4★
- Agrokimyo: 2 products, avg rating 4.6★
```

### Feature 3: Seller Directory
Link to featured sellers:
```
Baraka Service (2 products, 4.8★)
Hosil Service (3 products, 4.7★)
Farm Supply (2 products, 4.7★)
Dehqon Supply (3 products, 4.5★)
...
```

### Feature 4: Stock Availability Badge
Show real-time stock levels:
- Green: stock_qty > 100 → "Juda ko'p mavjud"
- Yellow: 10 < stock_qty ≤ 100 → "Cheklangan"
- Red: stock_qty ≤ 10 → "Juda kam mavjud"
- Gray: stock_qty = 0 → "Sotuvda yo'q"

### Feature 5: Regional Filter
Products by region (Xorazm, Toshkent, Surxondaryo, Farg'ona, etc.)

---

## 🛠️ Quick Implementation Checklist

- [ ] Create `marketplaceDataService.js` in `mobile/src/services/`
- [ ] Copy dataset JSON to `mobile/public/data/` or bundle with app
- [ ] Update `fetchProducts()` to use mock data as fallback
- [ ] Add region filter to category list
- [ ] Implement stock availability badge in `ProductCard`
- [ ] Add "Top Deals" section to homepage
- [ ] Create seller profile screen
- [ ] Add product review display in detail screen
- [ ] Implement price comparison chart (from `price_history.csv`)

---

## 📋 Sample Product Display

### Product Example:
**Diskali borona** by Kubota  
⭐ 5.0 (24 sharhlar)  
Seller: Baraka Service | Region: Xorazm  

Price breakdown:
- Original: 26,203,680 so'm
- Discount: -20% (-5,240,740 so'm)
- **Final: 20,962,940 so'm**

Stock: ✅ Mavjud: 10 ta  
Unit: to'plam (Set)  
Origin: Russia | Warranty: 0 months  

---

## 🔗 File References

**Dataset Files**:
- `/dataset/agrivision_mock_data/featured_products.json` - Primary UI data
- `/dataset/agrivision_mock_data/products.csv` - Extended product catalog
- `/dataset/agrivision_mock_data/sellers.csv` - Seller details
- `/dataset/agrivision_mock_data/reviews.csv` - Customer reviews

**Mobile App Files**:
- `mobile/src/screens/MarketplaceScreen.js` - Main marketplace UI
- `mobile/src/components/ProductCard.js` - Product tile component
- `mobile/src/screens/ProductDetailScreen.js` - Detail view
- `mobile/src/config.js` - API configuration

---

## 💡 Recommendations

1. **Bundle Strategy**: Include featured_products.json in the app bundle as offline-first fallback
2. **Performance**: Lazy-load product images with placeholder
3. **Caching**: Cache product list and category data locally
4. **Real-time Updates**: Sync with backend API when available
5. **Localization**: All Uzbek text already in dataset - ready for i18n
6. **Search Optimization**: Create search index from title + description fields

---

**Last Updated**: 2026-05-15  
**Dataset Records**: 25 featured products ready for display  
**Categories**: 5 major categories with diverse inventory  
**Total Sellers**: 17 verified sellers
