
# AI SMART TRADING BOT
# Initial Demo Configuration

BOT_NAME = "AI Smart Trading Bot"

# Safety mode
TRADING_MODE = "DEMO"
ALLOW_LIVE_TRADING = False

# Daily trading limits
MAX_TRADES_PER_DAY = 6
MAX_DAILY_LOSS_PERCENT = 1.5

# Risk management
RISK_PER_TRADE_PERCENT = 0.5
MAX_CONSECUTIVE_LOSSES = 2

# Trading platforms
ENABLE_MT5 = False
ENABLE_BINANCE_SPOT = False

# Demo settings
REQUIRE_STOP_LOSS = True
REQUIRE_TAKE_PROFIT = True
USE_MARTINGALE = False

# Emergency protection
EMERGENCY_STOP = False
STOP_ON_CONNECTION_ERROR = True
