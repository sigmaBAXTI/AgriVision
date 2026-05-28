# Marketplace Integration Code Examples

## 🎯 Quick Integration Examples

### 1. Display All Products in MarketplaceScreen

```javascript
// mobile/src/screens/MarketplaceScreen.js

import { getMarketplaceProducts } from '../services/marketplaceDataService';

export default function MarketplaceScreen({ navigation }) {
  const [products, setProducts] = useState([]);

  useEffect(() => {
    // Load marketplace data
    const marketplaceProducts = getMarketplaceProducts();
    setProducts(marketplaceProducts);
  }, []);

  // Rest of component...
}
```

### 2. Add Category Filter with Stats

```javascript
import { getCategories } from '../services/marketplaceDataService';

const fetchCategories = async () => {
  try {
    const apiCategories = await requestFirstAvailable([
      '/marketplace/categories',
    ]);
    setCategories([{ name: "Barchasi" }, ...apiCategories]);
  } catch (error) {
    // Fallback to mock categories with stats
    const mockCategories = getCategories();
    const formattedCategories = [
      { name: "Barchasi" },
      ...mockCategories.map(cat => ({
        name: cat.name,
        icon: cat.icon,
        count: cat.count,
        rating: cat.avg_rating,
      }))
    ];
    setCategories(formattedCategories);
  }
};
```

### 3. Implement Product Search

```javascript
import { searchProducts } from '../services/marketplaceDataService';

const handleSearch = (query) => {
  setSearchQuery(query);
  
  if (query.trim() === '') {
    setFilteredProducts(products);
  } else {
    const results = searchProducts(query);
    setFilteredProducts(results);
  }
};
```

### 4. Display Stock Status with Badge

```javascript
import { getStockStatus, formatPrice } from '../services/marketplaceDataService';

const ProductCard = ({ product }) => {
  const stockStatus = getStockStatus(product.stock_qty);
  const displayPrice = formatPrice(product.price);

  return (
    <View style={styles.card}>
      <Image source={{ uri: product.image_url }} />
      
      <Text style={styles.title}>{product.title}</Text>
      <Text style={styles.price}>{displayPrice}</Text>
      
      {product.discount_pct > 0 && (
        <View style={styles.discountBadge}>
          <Text style={styles.discountText}>-{product.discount_pct}%</Text>
        </View>
      )}
      
      <View style={[styles.stockBadge, { backgroundColor: stockStatus.color }]}>
        <Text>{stockStatus.emoji} {stockStatus.label}</Text>
      </View>
      
      <View style={styles.rating}>
        <Text>⭐ {product.rating_avg} ({product.reviews_count})</Text>
      </View>
    </View>
  );
};
```

### 5. Top Deals Section for HomePage

```javascript
import { getTopDeals, formatPrice } from '../services/marketplaceDataService';

const HomeScreen = () => {
  const [deals, setDeals] = useState([]);

  useEffect(() => {
    // Get top 5 deals
    const topDeals = getTopDeals(5);
    setDeals(topDeals);
  }, []);

  return (
    <View>
      <Text style={styles.sectionTitle}>🔥 Eng zo'r taklif</Text>
      <FlatList
        horizontal
        data={deals}
        keyExtractor={item => item.id}
        renderItem={({ item }) => (
          <View style={styles.dealCard}>
            <Image source={{ uri: item.image_url }} />
            <Text>{item.title}</Text>
            <Text style={styles.price}>{formatPrice(item.price)}</Text>
            <Text style={styles.oldPrice}>
              {formatPrice(item.original_price)}
            </Text>
            <Text style={styles.discount}>-{item.discount_pct}%</Text>
          </View>
        )}
      />
    </View>
  );
};
```

### 6. Category-based Products

```javascript
import { getProductsByCategory } from '../services/marketplaceDataService';

const handleCategoryChange = (categoryId) => {
  if (categoryId === 'all') {
    setFilteredProducts(products);
  } else {
    const categoryProducts = getProductsByCategory(categoryId);
    setFilteredProducts(categoryProducts);
  }
};
```

### 7. Seller Directory

```javascript
import { getSellers } from '../services/marketplaceDataService';

const SellerListScreen = () => {
  const [sellers, setSellers] = useState([]);

  useEffect(() => {
    const sellersList = getSellers();
    setSellers(sellersList);
  }, []);

  return (
    <FlatList
      data={sellers}
      keyExtractor={item => item.seller_id}
      renderItem={({ item }) => (
        <TouchableOpacity 
          onPress={() => navigation.navigate('SellerDetail', { seller: item })}
        >
          <View style={styles.sellerCard}>
            <Text style={styles.sellerName}>{item.seller_name}</Text>
            <Text>⭐ {item.avg_rating} ({item.product_count} mahsulot)</Text>
          </View>
        </TouchableOpacity>
      )}
    />
  );
};
```

### 8. Regional Products

```javascript
import { getProductsByRegion } from '../services/marketplaceDataService';

const RegionalProductsScreen = ({ route }) => {
  const { regionCode } = route.params;
  const [products, setProducts] = useState([]);

  useEffect(() => {
    const regional = getProductsByRegion(regionCode);
    setProducts(regional);
  }, [regionCode]);

  // Display regional products...
};
```

### 9. Marketplace Statistics

```javascript
import { getMarketplaceStats } from '../services/marketplaceDataService';

const StatisticsScreen = () => {
  const stats = getMarketplaceStats();

  return (
    <View style={styles.container}>
      <StatCard 
        icon="📦" 
        label="Barcha mahsulotlar" 
        value={stats.total_products} 
      />
      <StatCard 
        icon="🏪" 
        label="Sotuvchilar" 
        value={stats.total_sellers} 
      />
      <StatCard 
        icon="📁" 
        label="Kategoriyalar" 
        value={stats.total_categories} 
      />
      <StatCard 
        icon="⭐" 
        label="O'rtacha reyting" 
        value={`${stats.avg_rating}/5`} 
      />
      <StatCard 
        icon="🔥" 
        label="Chegirmali mahsulotlar" 
        value={stats.discounted_products} 
      />
    </View>
  );
};
```

### 10. Product Detail Screen Integration

```javascript
import { formatPrice, getStockStatus } from '../services/marketplaceDataService';

const ProductDetailScreen = ({ route }) => {
  const { product } = route.params;
  const stockStatus = getStockStatus(product.stock_qty);

  return (
    <ScrollView>
      <Image 
        source={{ uri: product.image_url }} 
        style={styles.largeImage} 
      />
      
      <Text style={styles.title}>{product.title}</Text>
      <Text style={styles.brand}>Brendi: {product.brand}</Text>
      
      <View style={styles.priceSection}>
        <Text style={styles.originalPrice}>
          {formatPrice(product.original_price)}
        </Text>
        <Text style={styles.finalPrice}>
          {formatPrice(product.price)}
        </Text>
        {product.discount_pct > 0 && (
          <Text style={styles.discount}>
            -{product.discount_pct}% chegirma
          </Text>
        )}
      </View>
      
      <View style={styles.ratingSection}>
        <Text style={styles.rating}>⭐ {product.rating_avg}/5.0</Text>
        <Text>({product.reviews_count} sharhlar)</Text>
      </View>
      
      <View style={[styles.stockStatus, { backgroundColor: stockStatus.color }]}>
        <Text>{stockStatus.emoji} {stockStatus.label}</Text>
      </View>
      
      <View style={styles.details}>
        <DetailRow label="Sotuvchi" value={product.seller_name} />
        <DetailRow label="Viloyat" value={product.region_name} />
        <DetailRow label="Birligi" value={product.unit} />
        <DetailRow label="Kelib chiqishi" value={product.specs.origin} />
      </View>
      
      <Text style={styles.description}>{product.description}</Text>
      
      <TouchableOpacity style={styles.buyButton}>
        <Text style={styles.buyButtonText}>Savatga qo'shish</Text>
      </TouchableOpacity>
    </ScrollView>
  );
};
```

## 🔄 API Fallback Pattern

```javascript
// Recommended pattern for any API call

const fetchData = async (apiPath, mockFunction) => {
  try {
    setLoading(true);
    const data = await requestFirstAvailable([apiPath]);
    setData(data);
  } catch (error) {
    console.warn(`API failed: ${apiPath}. Using mock data.`);
    const mockData = mockFunction();
    setData(mockData);
  } finally {
    setLoading(false);
  }
};

// Usage:
fetchData('/marketplace/products', getMarketplaceProducts);
fetchData('/marketplace/categories', getCategories);
fetchData('/marketplace/sellers', getSellers);
```

## 📊 Using Data Statistics

```javascript
import { getMarketplaceStats } from '../services/marketplaceDataService';

const stats = getMarketplaceStats();

console.log(`📊 Marketplace Stats:`);
console.log(`   Total products: ${stats.total_products}`);
console.log(`   Total sellers: ${stats.total_sellers}`);
console.log(`   Categories: ${stats.total_categories}`);
console.log(`   Average rating: ${stats.avg_rating}⭐`);
console.log(`   Discounted: ${stats.discounted_products} items`);
console.log(`   Avg discount: ${stats.avg_discount}%`);
console.log(`   Stock: ${stats.total_stock} units`);
console.log(`   Regions: ${stats.regions.join(', ')}`);
```

## 🎨 Styling with Stock Status

```javascript
const getStockColor = (quantity) => {
  if (quantity === 0) return '#CCC'; // Gray
  if (quantity < 10) return '#E74C3C'; // Red
  if (quantity < 100) return '#F39C12'; // Orange
  return '#27AE60'; // Green
};

// Or use the built-in function:
import { getStockStatus } from '../services/marketplaceDataService';
const { color } = getStockStatus(product.stock_qty);
```

## 🚀 Full MarketplaceScreen Integration Example

```javascript
// Complete working example

import React, { useState, useEffect } from 'react';
import { StyleSheet, View, FlatList, Text } from 'react-native';
import {
  getMarketplaceProducts,
  getCategories,
  searchProducts,
  formatPrice,
} from '../services/marketplaceDataService';

export default function MarketplaceScreen() {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [filteredProducts, setFilteredProducts] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    // Load data
    const allProducts = getMarketplaceProducts();
    const allCategories = getCategories();
    
    setProducts(allProducts);
    setCategories(allCategories);
    setFilteredProducts(allProducts);
  }, []);

  useEffect(() => {
    // Filter products
    let results = products;
    
    if (selectedCategory !== 'all') {
      results = results.filter(p => p.category_id === selectedCategory);
    }
    
    if (searchQuery) {
      results = searchProducts(searchQuery);
    }
    
    setFilteredProducts(results);
  }, [selectedCategory, searchQuery, products]);

  const renderProduct = ({ item }) => (
    <View style={styles.productCard}>
      <Text>{item.title}</Text>
      <Text>{formatPrice(item.price)}</Text>
      <Text>⭐ {item.rating_avg}</Text>
    </View>
  );

  return (
    <View style={styles.container}>
      <FlatList
        data={filteredProducts}
        renderItem={renderProduct}
        keyExtractor={item => item.id}
        numColumns={2}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  productCard: { flex: 1, padding: 10, margin: 5, borderWidth: 1 },
});
```

---

**Ready to integrate! Copy-paste these examples into your screens and customize as needed.** 🎉
