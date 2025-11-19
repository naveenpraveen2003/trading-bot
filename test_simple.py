from binance import Client

print("🤖 Welcome to your trading bot!")
print("Let's test if everything works...")

# REPLACE THESE WITH YOUR ACTUAL KEYS LATER!
API_KEY = "uTG8gUhWywqd71JiOmjX4JPYifAQgxB6UFApShCGiZt7Bobt8C9Kg85hVnZiStH2"
API_SECRET = "lKn6IlFG1mLn8lgeoQ6cniduGKn2Cf7xl9bMYRdEDJcQ3aYeWm0IeffHLpNgjzJf"

try:
    # Connect to the practice website
    client = Client(API_KEY, API_SECRET, testnet=True)
    client.FUTURES_URL = 'https://testnet.binancefuture.com'
    
    # Test connection
    server_time = client.futures_time()
    print("✅ Connected successfully!")
    
    # Check balance
    account = client.futures_account()
    print("\n💰 Your Practice Balance:")
    
    for asset in account['assets']:
        balance = float(asset['walletBalance'])
        if balance > 0:
            print(f"   {asset['asset']}: {balance}")
    
    print("\n🎯 Ready to start trading!")
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("Please check your API keys and internet connection")