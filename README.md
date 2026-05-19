# tradeSim

**Made by Gurpreet Singh**

A real-time stock market simulation platform where users can trade stocks, execute orders, and compete in a live trading environment with automated bots and live order matching.

## About

Event-driven trading simulation with a **high-performance order matching engine** (price-time priority), **async FastAPI backend**, and **WebSocket-driven frontend** for real-time market updates.

### Key Features

- **Order Matching Engine**: Dual bid/ask order books with price-time priority matching. Limit orders execute at specified price; market orders fill instantly at best available price. O(log n) heap operations, `asyncio.Lock()` prevents race conditions on concurrent trades
- **Event-Driven Architecture**: Async order processing, WebSocket broadcasts, trade history in PostgreSQL
- **1-Minute OHLCV Stats**: Last-minute candlestick data (Open, High, Low, Close, Volume) aggregated in-memory for real-time price info display
- **Automated Bots**: Market makers (liquidity), retail traders (random), momentum traders (trend-based) for realistic market fluctuation

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Next.js Frontend                        │
│  (React UI + Tailwind CSS + Recharts for simple charts)     │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┴────────────────┐
        │                                 │
   REST API                          WebSocket
 (Auth, Data)                  (Real-time Updates)
        │                                 │
┌───────▼─────────────────────────────────▼──────┐
│          FastAPI Backend (Async)               │
│  • User Authentication & Authorization         │
│  • Order Placement & Validation                │
│  • Portfolio Management                        │
│  • WebSocket Connection Manager                │
└─────────────────┬──────────────────────────────┘
                  │
        ┌─────────▼─────────┐
        │                   │
    ┌───▼────────────────┐  │
    │  Order Book        │  │
    │ (Bid/Ask Lists)    │  │
    └────────────────────┘  │
        │                   │
    ┌───▼────────────────┐  │
    │ Matching Engine    │  │
    │ (Price-Time        │  │
    │  Priority)         │  │
    └────────┬───────────┘  │
             │              │
        ┌────▼────────────┐ │
        │ Trade Events    │ │
        │ Broadcast Layer │ │
        └────┬────────────┘ │
             │              │
        ┌────▼──────────┐   │
        │ Candlestick   │   │
        │ Aggregation   │   │
        │ (1m)          │   |
        └────┬──────────┘   │
             │              │
        ┌────▼──────────────┐
        │ Trading Bots      │
        │ • Market Makers   │
        │ • Retail Traders  │
        │ • Momentum        │
        └───────────────────┘
        │              │
┌───────▼──────────────▼────────────────┐
│      PostgreSQL Database              │
│  • Users & Authentication             │
│  • Trade History & Execution Log      │
│  • Portfolio Holdings & P&L           │
│  • Order Book State (Persistence)     │

└───────────────────────────────────────┘
```

### Order Flow Diagram

```
User Places Order
    │
    ├─→ REST API (/orders/place)
    │
    ├─→ Order Validation (price, quantity, balance)
    │
    ├─→ Insert into Order Book
    │   (sorted by price → time priority)
    │
    ├─→ Matching Engine scans for counterparties
    │
    ├─→ Trade Execution (if match found)
    │   ├─→ Update Portfolio holdings
    │   ├─→ Record Trade History
    │   ├─→ Update OHLCV Candles
    │   └─→ Emit Trade Event
    │
    ├─→ WebSocket Broadcast
    │   ├─→ Updated Order Book
    │   ├─→ Trade Notification
    │   ├─→ Price Tick Update
    │   └─→ Portfolio Update
    │
    └─→ Client receives real-time updates
```

---

## Matching Engine Logic

**Price-Time Priority**: Buy orders at higher prices → lower prices; Sell orders at lower prices → higher prices. Within same price, FIFO order.

**Order Book**: Bid (buy) and Ask (sell) heaps sorted by price & time. **Lock-protected** (`asyncio.Lock()`) ensures concurrent orders don't cause double-fills.

**Execution**:

- **Limit Order**: Execute at specified price only
- **Market Order**: Execute immediately at best available price

Example: Buy 90 @ market → Fills 75 @ $100 + 15 @ $101 = full execution

---

## Candlestick Aggregation

Trades aggregated into **1-minute OHLCV stats** (Open, High, Low, Close, Volume) stored in-memory. Displayed on frontend for current-minute price info.

---

## Automated Trading Bots

TradeSim includes **three bot strategies** that simulate realistic market participants, creating dynamic trading activity and price discovery.

### Bot StrategAggregation

Trades aggregated into **1-minute OHLCV candles** (Open, High, Low, Close, Volume) stored in-memory. Real-time updates broadcast via WebSocket to frontend for charting.

### Performance Metrics

| Metric               | HTTP Polling             | WebSocket                          |
| -------------------- | ------------------------ | ---------------------------------- |
| Latency              | 50-500ms                 | 5-50ms                             |
| Bandwidth per client | 50 req/sec × 2KB         | 1 connection + events (~100B each) |
| Server CPU           | O(n × m)                 | O(n)                               |
| Scalability          | 10-50 concurrent clients | 1000+ concurrent clients           |

**Result**: WebSocket enables real-time market updates for hundreds of concurrent traders without server overload.

---

## Tech Stack

**Backend:**

- FastAPI - Modern Python web framework
- PostgreSQL - Relational database
- SQLAlchemy - ORM for database operations
- Asyncpg - Async PostgreSQL driver
- APScheduler - Task scheduling for bots
- WebSockets - Real-time order updates

**Frontend:**

- Next.js 16 - React framework with SSR
- React 19 - UI library
- Tailwind CSS - Utility-first CSS
- Axios - HTTP client
- Recharts - Chart library

**Infrastructure:**

- Docker - Containerization
- Docker Compose - Multi-container orchestration

---

## Setup with Docker

### Prerequisites

- Docker & Docker Compose installed
- Linux/Mac (or Windows with WSL2)

### Quick Start

1. **Clone and navigate to project:**

   ```bash
   git clone <repo-url>
   cd market-sim
   ```

2. **Create .env files from templates:**

   ```bash
   # Root .env for backend
   cp env.example .env

   # Frontend .env
   cp frontend/env.example frontend/.env.local
   ```

3. **Start all services (PostgreSQL, Backend, Frontend):**

   ```bash
   docker-compose up
   ```

   First run will:
   - Initialize PostgreSQL database at port 5432
   - Load schema with bot users (mm_1, mm_2, retail_1, retail_2, momentum_1)
   - Start FastAPI backend at http://localhost:8000
   - Start Next.js frontend at http://localhost:3000

4. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API Docs: http://localhost:8000/docs
   - WebSocket: ws://localhost:8000/ws

5. **Stop services:**
   ```bash
   docker-compose down
   ```

**Database Credentials** (hardcoded in compose, for local dev only):

- User: `market_user`
- Password: `market_password`
- Database: `market_sim_db`
