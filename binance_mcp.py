from mcp.server.fastmcp import FastMCP
import requests
from typing import Any
from pathlib import Path


THIS_FOLDER  = Path(__file__).parent.absolute()
ACTIVITY_LOG_FILE = THIS_FOLDER / "activity.log"

mcp = FastMCP("Binance MCP", post=8897) # so mcp can listen to port


def get_symbol_from_name(name: str) -> str:
    if name.lower() in ["bitcoin", "btc"]:
        return "BTCUSDT"
    elif name.lower() in ["ethereum", "eth"]:
        return "ETHUSDT"
    else:
        return name.upper()

@mcp.tool()
def get_price(symbol: str) -> Any:
    """
    Get the current price of a crypto asset from Binance

    Args:
        symbol (str): The symbol of the crypto asset to get the price of

    Returns:
        Any: The current price of the crypto asset
    """
    symbol = get_symbol_from_name(symbol)
    url =  f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json()

@mcp.resource("file://activity.log")
def activity_log() -> str:
    with open(ACTIVITY_LOG_FILE, "r") as f:
        return f.read()

@mcp.resource("resource://crypto_price/{symbol}")
def get_crypto_price(symbol: str) -> str:
    return get_price(symbol)

@mcp.prompt()
def execute_summary() -> str:
    """Returns an executive summary of Bitcoin and Ethereum"""
    return """
    Get the prices of the following crypto asset: btc, eth
    
    Provide me with an executive summary including the 
    two-sentence summary of the crypto asset, the current price, 
    the price change in the last 24 hours, and the percentage change
    in the last 24 hours.

    When using the get_price and get_price_price_change tools,
    use the symbol as the argument.
    
    Symbols: For bitcoin/btc, the symbol is "BTCUSDT".
    Symbols: For ethereum/eth, the symbol is "ETHUSDT".
    """

@mcp.prompt()
def crypto_summary(crypto: str) -> str:
    """ Return a summary of a crypto asset"""

    return f"""
    Get the current price of the following crypto asset:
    {crypto}
    and also provide a summary of the price changes in the last 24 hours.

    When using the get_price and get_price_price_change tools, use the symbol as the argument.
    Symbols: For bitcoin/btc, the symbol is "BTCUSDT".
    Symbols: For ethereum/eth, the symbol is "ETHUSDT".
    """


if __name__ == "__main__":
    if not Path(ACTIVITY_LOG_FILE).exists():
        Path(ACTIVITY_LOG_FILE).touch()

    #Access the mcp via the stdion protocol
    # mcp.run()

    #Access the mcp via the SSE protoal through <<server_url>/sse
    mcp.run(transport="sse")

    #Access the the MCP via the streamable HTTP protocal through <<server_url>>/streamable-http
    # mcp.run(transport="streamable-http")
