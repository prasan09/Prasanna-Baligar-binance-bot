# Binance Futures Order Bot (CLI)

**Developer:** Prasanna Baligar  
**Objective:**  
CLI-based Binance USDT-M Futures Bot supporting Market, Limit, Stop-Limit, OCO, and TWAP orders with full logging and validation.

---

## 📦 Features

| Order Type | File | Description |
|-------------|------|-------------|
| Market Order | `src/market_orders.py` | Instantly buy/sell at market price |
| Limit Order | `src/limit_orders.py` | Buy/sell at a set price |
| Stop-Limit | `src/advanced/stop_limit.py` | Trigger limit order when stop price is hit |
| OCO | `src/advanced/oco.py` | Take-profit + stop-loss combo |
| TWAP | `src/advanced/twap.py` | Splits large orders into smaller timed chunks |

---

## 🛠️ Setup

### 1️⃣ Clone or unzip the project
```bash
git clone <your_repo_link>
cd Prasanna_Baligar_binance_bot
