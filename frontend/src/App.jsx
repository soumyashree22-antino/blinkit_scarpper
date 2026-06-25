import { useState, useEffect } from 'react'
import './index.css'
import './App.css'

function App() {
  const [query, setQuery] = useState('honey')
  const [locationName, setLocationName] = useState('Delhi')
  
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  
  const [products, setProducts] = useState([])
  const [diff, setDiff] = useState(null)
  const [isLive, setIsLive] = useState(false)

  const handleSearch = async (e) => {
    if (e) e.preventDefault();
    setLoading(true);
    setError(null);
    
    try {
      // Build query string
      const params = new URLSearchParams({
        query: query,
      });
      if (locationName) params.append('location_name', locationName);
      
      const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8001';
      const res = await fetch(`${API_BASE}/api/search?${params.toString()}`);
      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || `Server error: ${res.status}`);
      }
      
      const data = await res.json();
      setProducts(data.top_20 || []);
      setDiff(data.diff || null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Initial load
  useEffect(() => {
    handleSearch();
  }, []);

  // Live polling
  useEffect(() => {
    let interval;
    if (isLive) {
      interval = setInterval(async () => {
        try {
          const params = new URLSearchParams({ query });
          if (locationName) params.append('location_name', locationName);
          
          const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8001';
          const res = await fetch(`${API_BASE}/api/latest?${params.toString()}`);
          if (res.ok) {
            const data = await res.json();
            setProducts(data.top_20 || []);
            setDiff(data.diff || null);
          }
        } catch (err) {
          console.error("Live fetch error", err);
        }
      }, 10000); // 10 seconds
    }
    return () => clearInterval(interval);
  }, [isLive, query, locationName]);

  return (
    <div className="app-container">
      <header className="app-header glass-panel animate-fade-in">
        <div className="header-content">
          <h1>Blinkit <span className="gradient-text">Scraper AI</span></h1>
          <form onSubmit={handleSearch} className="search-bar">
            <input 
              type="text" 
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search product (e.g. honey)"
              className="search-input"
            />
            <input 
              type="text" 
              value={locationName}
              onChange={(e) => setLocationName(e.target.value)}
              placeholder="Location (e.g. Delhi)"
              className="search-input"
            />
            <button type="submit" className="search-button" disabled={loading}>
              {loading ? 'Scanning...' : 'Scan Now'}
            </button>
            <label className="live-toggle">
              <input 
                type="checkbox" 
                checked={isLive} 
                onChange={(e) => setIsLive(e.target.checked)} 
              />
              <span className={`live-indicator ${isLive ? 'active' : ''}`}></span>
              Live Monitor
            </label>
          </form>
        </div>
      </header>

      <main className="app-main">
        {error && (
          <div className="error-banner animate-fade-in glass-panel">
            ⚠️ {error}
          </div>
        )}

        {loading ? (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Intercepting Blinkit API in {locationName || 'default location'}...</p>
          </div>
        ) : (
          <>
            {diff && !diff.is_empty && (
              <section className="dashboard-section animate-fade-in">
                <h2>Tracking Diff Summary</h2>
                <div className="diff-cards">
                  {diff.new_products?.length > 0 && (
                    <div className="diff-card glass-panel new-items">
                      <h3>🟢 New Products</h3>
                      <ul>
                        {diff.new_products.map((p, i) => (
                          <li key={i}>[{p.rank}] {p.name} - ₹{p.price}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {diff.dropped_products?.length > 0 && (
                    <div className="diff-card glass-panel dropped-items">
                      <h3>🔴 Dropped</h3>
                      <ul>
                        {diff.dropped_products.map((p, i) => (
                          <li key={i}>[Old {p.rank}] {p.name}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {diff.rank_changes?.length > 0 && (
                    <div className="diff-card glass-panel rank-changes">
                      <h3>↕️ Rank Changes</h3>
                      <ul>
                        {diff.rank_changes.map((rc, i) => (
                          <li key={i}>
                            {rc.new_rank < rc.old_rank ? '⬆️' : '⬇️'} {rc.product.name} 
                            <span className="rank-badge">{rc.old_rank} → {rc.new_rank}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </section>
            )}

            {diff?.is_empty && (
              <div className="glass-panel empty-diff animate-fade-in">
                No ranking or price changes detected since the last scan for this location.
              </div>
            )}
            
            {!diff && products.length > 0 && (
              <div className="glass-panel empty-diff animate-fade-in">
                Baseline captured. No previous run to compare against for this location.
              </div>
            )}

            {products.length > 0 && (
              <section className="terminal-list-section animate-fade-in" style={{ animationDelay: '0.1s' }}>
                <h2>Results</h2>
                <div className="glass-panel terminal-list">
                  {products.map(p => (
                    <div key={p.product_id} className="terminal-list-item">
                      {p.rank}. {p.name} | {p.variant} | Rs. {p.price} (MRP: Rs. {p.mrp}) | {p.in_stock ? "In Stock" : "Out of Stock"}
                    </div>
                  ))}
                </div>
              </section>
            )}

            <section className="product-section animate-fade-in" style={{ animationDelay: '0.2s' }}>
              <h2>Top {products.length} Products</h2>
              <div className="product-grid">
                {products.map((product) => (
                  <div key={product.product_id} className="product-card glass-panel">
                    <div className="card-badge">#{product.rank}</div>
                    <img src={product.image_url} alt={product.name} className="product-image" />
                    <div className="card-content">
                      <h3 className="product-title">{product.name}</h3>
                      <p className="product-variant">{product.variant}</p>
                      
                      <div className="price-row">
                        <span className="current-price">₹{product.price}</span>
                        {product.mrp > product.price && (
                          <span className="mrp">₹{product.mrp}</span>
                        )}
                        {product.discount_text && (
                          <span className="discount">{product.discount_text}</span>
                        )}
                      </div>
                      
                      <div className={`stock-status ${product.in_stock ? 'in-stock' : 'out-of-stock'}`}>
                        {product.in_stock ? '✓ In Stock' : '✗ Out of Stock'}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </>
        )}
      </main>
    </div>
  )
}

export default App
