# Global Markets & Commodities Features

## Overview
The application has been expanded to support comprehensive global market analysis, including:
- **NYSE**: 100+ major stocks
- **East Asian Markets**: Japan, China, South Korea, Taiwan, Hong Kong
- **European Markets**: UK, Germany, France
- **Commodities**: Precious metals, energy, industrial metals, agriculture, materials

## New Features

### 1. Market Data Module (`common/markets.py`)
- Comprehensive ticker lists organized by market category
- Easy access to market-specific tickers
- Support for international exchanges and commodity futures

### 2. Enhanced Dashboard UI
- **Market Selection**: Dropdown to select market categories (NYSE, East Asia, Commodities, etc.)
- **Quick Presets**:
  - 🌏 East Asia Markets: Nikkei, Samsung, TSMC, Tencent, etc.
  - 💰 Commodities: Gold, Silver, Oil, Copper, Corn, etc.
  - 🌍 Global Markets Comparison: Mix of US, Asian, and commodity markets
- **Smart Ticker Input**: Supports stocks, commodities (GC=F), and indices (^N225)

### 3. Advanced Visualizations

#### Market Comparison Chart
- **Normalized Comparison**: Compare multiple markets/assets on equal footing
- Shows percentage returns from start date
- Toggle between normalized and absolute price views
- Color-coded by asset for easy identification

#### Performance Metrics Heatmap
- Compares key metrics across all selected assets:
  - Price Change %
  - Annual Volatility
  - RSI
  - Current Price (normalized)
- Visual heatmap makes it easy to spot outliers and patterns

#### Regional Performance Chart
- Automatically categorizes assets by region:
  - US Markets
  - Japan
  - China
  - South Korea
  - Taiwan
  - Hong Kong
  - Commodities
- Shows average returns by region for quick geographic insights

## Supported Markets

### NYSE Major Stocks (100+)
Tech: AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA, NFLX
Finance: JPM, BAC, WFC, GS, MS, C
Healthcare: JNJ, UNH, PFE, ABBV, MRK
Consumer: WMT, HD, MCD, NKE, SBUX
Energy: XOM, CVX, COP, SLB
... and many more

### East Asian Markets

**Japan**:
- Indices: ^N225 (Nikkei 225)
- Stocks: 7203.T (Toyota), 6758.T (Sony), 9984.T (SoftBank), etc.

**China**:
- Indices: 000001.SS (Shanghai), 399001.SZ (Shenzhen)
- Stocks: 600519.SS (Kweichow Moutai), 000858.SZ (Wuliangye), etc.

**South Korea**:
- Indices: ^KS11 (KOSPI)
- Stocks: 005930.KS (Samsung), 000660.KS (SK Hynix), 035420.KS (Naver), etc.

**Taiwan**:
- Indices: ^TWII (Taiwan Weighted)
- Stocks: 2330.TW (TSMC), 2317.TW (Hon Hai/Foxconn), etc.

**Hong Kong**:
- Indices: ^HSI (Hang Seng)
- Stocks: 0700.HK (Tencent), 0941.HK (China Mobile), 9988.HK (Alibaba), etc.

### Commodities

**Precious Metals**:
- GC=F (Gold Futures)
- SI=F (Silver Futures)
- PL=F (Platinum)
- PA=F (Palladium)
- GLD, SLV (ETFs)

**Energy**:
- CL=F (Crude Oil WTI)
- BZ=F (Brent Crude)
- NG=F (Natural Gas)
- HO=F (Heating Oil)
- RB=F (Gasoline)
- USO (Oil ETF)

**Industrial Metals**:
- HG=F (Copper)
- ALI=F (Aluminum)
- ZN=F (Zinc)
- NI=F (Nickel)

**Agriculture**:
- ZC=F (Corn)
- ZW=F (Wheat)
- ZS=F (Soybeans)
- SB=F (Sugar)
- KC=F (Coffee)
- CT=F (Cotton)

**Materials**:
- LIT (Lithium ETF)
- REMX (Rare Earth ETF)
- COPX (Copper ETF)

## Usage Examples

### Example 1: Compare US Tech vs Asian Tech
1. Click "🌏 East Asia Markets" preset
2. Add AAPL, MSFT to compare
3. View Market Comparison chart to see relative performance
4. Check Regional Performance to see geographic trends

### Example 2: Analyze Commodities
1. Click "💰 Commodities" preset
2. Select Gold (GC=F), Oil (CL=F), Copper (HG=F)
3. View normalized comparison to see which commodity performed best
4. Check Performance Heatmap for volatility and RSI comparisons

### Example 3: Global Market Analysis
1. Click "🌍 Global Markets Comparison" preset
2. Includes mix of US stocks, Asian indices, and commodities
3. View all three visualization types:
   - Market Comparison (normalized)
   - Performance Metrics Heatmap
   - Regional Performance

### Example 4: Load Entire NYSE Category
1. Select "NYSE Major" from Market Selection dropdown
2. Click "Load NYSE Major Tickers"
3. Select multiple stocks from the loaded list
4. Run analysis to compare performance across NYSE stocks

## Technical Details

### Ticker Format
- **US Stocks**: Standard ticker (AAPL, MSFT)
- **International Stocks**: Exchange suffix (.T for Tokyo, .KS for Korea, etc.)
- **Indices**: ^ prefix (^N225 for Nikkei, ^KS11 for KOSPI)
- **Commodities**: =F suffix (GC=F for Gold, CL=F for Oil)

### Data Sources
- **Stocks**: Yahoo Finance (yfinance library)
- **Commodities**: Yahoo Finance futures data
- **International Markets**: Yahoo Finance with exchange codes
- **Macro Data**: FRED API (unchanged)

### Performance Considerations
- Large ticker lists (100+) are supported via distributed processing
- ThreadPoolExecutor handles parallel data fetching
- ProcessPoolExecutor handles parallel analytics computation
- System scales horizontally with more workers

## Future Enhancements
- Real-time data streaming
- Sector-based analysis
- Currency conversion for international comparisons
- Custom portfolio builder
- Historical backtesting
- More commodity categories (rare earths, silicon, etc.)

