# currency_cli.py

import os
import json
import time
from dotenv import load_dotenv
from datetime import datetime, timedelta
import difflib

import click
import requests
from rich.console import Console
from rich.table import Table
from rich import print as rprint

# Import the currency data from the separate file
from currency_data import CURRENCY_DATA


# Load environment variables from the .env file
load_dotenv()

# Access the API key using os.getenv()
API_KEY = os.getenv("API_KEY")

API_BASE_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}"
CACHE_FILE = "rates_cache.json"
CACHE_EXPIRY_MINUTES = 60

# --- Helper Functions ---
def get_console():
    """Returns a Rich Console instance."""
    return Console()

def fetch_rates_from_api(base_currency):
    """
    Fetches exchange rates from the API for a given base currency.
    Returns the JSON data if successful, None otherwise.
    """
    url = f"{API_BASE_URL}/latest/{base_currency}"
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        if data.get("result") == "success":
            return data
        else:
            get_console().log(f"[bold red]API Error:[/bold red] {data.get('error-type', 'Unknown error')}")
            return None
    except requests.exceptions.RequestException as e:
        get_console().log(f"[bold red]Network Error:[/bold red] Could not connect to API. {e}")
        return None

def save_to_cache(data):
    """Saves the fetched exchange rate data to a local cache file."""
    data["timestamp"] = time.time()
    try:
        with open(CACHE_FILE, "w") as f:
            json.dump(data, f)
    except IOError as e:
        get_console().log(f"[bold red]Cache Error:[/bold red] Could not write to cache file. {e}")

def load_from_cache():
    """Loads exchange rate data from the local cache file if it exists and is not expired."""
    if not os.path.exists(CACHE_FILE):
        return None

    try:
        with open(CACHE_FILE, "r") as f:
            data = json.load(f)
        
        # Check if cache is expired
        cached_time = data.get("timestamp")
        if cached_time and (time.time() - cached_time) < (CACHE_EXPIRY_MINUTES * 60):
            return data
        else:
            get_console().log("[yellow]Cache is expired. Fetching new rates...[/yellow]")
            return None
    except (IOError, json.JSONDecodeError) as e:
        get_console().log(f"[bold red]Cache Error:[/bold red] Invalid cache file. {e}")
        return None

def get_rates(base_currency, force_fetch=False):
    """
    Retrieves exchange rates, using a cache for efficiency.
    Returns the rates dictionary, or None if fetching fails.
    
    Args:
        base_currency (str): The currency to get rates for.
        force_fetch (bool): If True, bypasses the cache and fetches from the API.
    """
    if not force_fetch:
        # First, try to load from the cache
        cached_data = load_from_cache()
        if cached_data and cached_data.get("base_code") == base_currency:
            get_console().log("[green]Using cached rates.[/green]")
            return cached_data.get("conversion_rates")

    # If cache is not available or expired, fetch from the API
    data = fetch_rates_from_api(base_currency)
    if data:
        save_to_cache(data)
        return data.get("conversion_rates")
    
    # Fallback to expired cache if API call fails
    cached_data = load_from_cache()
    if cached_data and cached_data.get("base_code") == base_currency:
        get_console().log("[yellow]API call failed. Falling back to expired cache.[/yellow]")
        return cached_data.get("conversion_rates")
    
    return None

def find_similar_currencies(user_input):
    """
    Finds and returns a list of similar currency codes using difflib.
    """
    all_codes = list(CURRENCY_DATA.keys())
    # get_close_matches(word, possibilities, n, cutoff)
    return difflib.get_close_matches(user_input.upper(), all_codes, n=3, cutoff=0.7)

# --- CLI Commands using click ---
@click.group()
@click.version_option(version="1.0.0", message="%(prog)s version %(version)s")
def currency_cli():
    """A simple CLI tool for converting currencies and checking rates."""
    pass

@currency_cli.command()
@click.argument("amount", type=float)
@click.argument("from_currency")
@click.argument("to_currency")
@click.option("--output", "-o", type=click.Choice(['text', 'json']), default='text', help="Specify the output format.")
def convert(amount, from_currency, to_currency, output):
    """Converts a given amount from one currency to another."""
    console = get_console()

    # Check if 'from' currency exists first
    from_currency_upper = from_currency.upper()
    if from_currency_upper not in CURRENCY_DATA:
        suggestions = find_similar_currencies(from_currency_upper)
        rprint(f"[bold red]Error:[/bold red] The currency '{from_currency_upper}' is not supported.")
        if suggestions:
            rprint(f" • Did you mean one of these? [cyan]{', '.join(suggestions)}[/cyan]")
        rprint(" • Use the [bold yellow]list[/bold yellow] command to see all supported currencies.")
        return

    # Use the 'from' currency as the base for the API call
    rates = get_rates(from_currency_upper)
    if not rates:
        console.log("[bold red]Error:[/bold red] Could not fetch rates. Please check your API key or internet connection.")
        return

    # Check if 'to' currency exists
    to_currency_upper = to_currency.upper()
    if to_currency_upper not in rates:
        suggestions = find_similar_currencies(to_currency_upper)
        rprint(f"[bold red]Error:[/bold red] The currency '{to_currency_upper}' is not supported.")
        if suggestions:
            rprint(f" • Did you mean one of these? [cyan]{', '.join(suggestions)}[/cyan]")
        rprint(" • Use the [bold yellow]list[/bold yellow] command to see all supported currencies.")
        return

    # The API provides direct conversion if the 'from' currency is the base
    converted_amount = amount * rates[to_currency_upper]
    
    if output == 'json':
        result = {
            "from_currency": from_currency_upper,
            "to_currency": to_currency_upper,
            "amount": amount,
            "converted_amount": round(converted_amount, 2)
        }
        console.print(json.dumps(result, indent=2))
    else:
        # Default to text output
        console.print(f"[bold green]{amount:,.2f} {from_currency_upper} is {converted_amount:,.2f} {to_currency_upper}[/bold green]")

@currency_cli.command()
@click.argument("base_currency")
@click.option("--plain", is_flag=True, default=False, help="Display rates as plain JSON instead of a table.")
def rates(base_currency, plain):
    """Shows the latest exchange rates for a given base currency."""
    console = get_console()

    # Check if base currency exists
    base_currency_upper = base_currency.upper()
    if base_currency_upper not in CURRENCY_DATA:
        suggestions = find_similar_currencies(base_currency_upper)
        rprint(f"[bold red]Error:[/bold red] The currency '{base_currency_upper}' is not supported.")
        if suggestions:
            rprint(f" • Did you mean one of these? [cyan]{', '.join(suggestions)}[/cyan]")
        rprint(" • Use the [bold yellow]list[/bold yellow] command to see all supported currencies.")
        return

    rates_data = get_rates(base_currency_upper)
    
    if not rates_data:
        console.log("[bold red]Error:[/bold red] Could not fetch rates. Please check your API key or internet connection.")
        return

    if plain:
        console.print(json.dumps(rates_data, indent=2))
        return

    table = Table(title=f"Exchange Rates for {base_currency_upper}", style="cyan")
    table.add_column("Currency", style="magenta", justify="left")
    table.add_column("Rate", style="green", justify="right")

    for currency, rate in rates_data.items():
        table.add_row(currency, f"{rate:,.4f}")

    console.print(table)

@currency_cli.command(name="list")
def list_currencies():
    """Displays a list of all supported currency codes and their countries."""
    console = get_console()
    table = Table(title="Currency Codes and Countries", style="cyan")
    table.add_column("Code", style="magenta", justify="left")
    table.add_column("Country", style="green", justify="left")

    # Sort the data alphabetically by country for easier reading
    sorted_data = sorted(CURRENCY_DATA.items(), key=lambda x: x[1])

    for code, country in sorted_data:
        table.add_row(code, country)
    
    console.print(table)

@currency_cli.command()
@click.argument("query")
def search(query):
    """Searches for a currency code by country name or vice versa."""
    console = get_console()
    found_matches = []
    
    # Case-insensitive search
    query_lower = query.lower()
    
    for code, country in CURRENCY_DATA.items():
        if query_lower in code.lower() or query_lower in country.lower():
            found_matches.append((code, country))

    if not found_matches:
        rprint(f"[bold red]No matches found for '{query}'.[/bold red]")
        suggestions = find_similar_currencies(query)
        if suggestions:
            rprint(f" • Did you mean one of these? [cyan]{', '.join(suggestions)}[/cyan]")
        rprint(" • Use the [bold yellow]list[/bold yellow] command to see all supported currencies.")
        return
        
    rprint(f"\n[bold green]Found {len(found_matches)} matches for '{query}':[/bold green]")
    for code, country in found_matches:
        rprint(f" • [bold]{code}[/bold] is the currency for [green]{country}[/green]")
    
    console.print()

@currency_cli.command(name="live-convert")
@click.argument("amount", type=float)
@click.argument("from_currency")
@click.argument("to_currency")
@click.option("--interval", "-i", default=5, type=float, help="The refresh interval in seconds.")
def live_convert(amount, from_currency, to_currency, interval):
    """Continuously converts a given amount and updates in real-time.
    
    Press Ctrl+C to exit."""
    console = get_console()

    try:
        while True:
            # Check if 'from' currency exists first
            from_currency_upper = from_currency.upper()
            if from_currency_upper not in CURRENCY_DATA:
                suggestions = find_similar_currencies(from_currency_upper)
                rprint(f"[bold red]Error:[/bold red] The currency '{from_currency_upper}' is not supported.")
                if suggestions:
                    rprint(f" • Did you mean one of these? [cyan]{', '.join(suggestions)}[/cyan]")
                rprint(" • Use the [bold yellow]list[/bold yellow] command to see all supported currencies.")
                break # Exit the loop if the currency is not supported

            # Force a fresh fetch from the API by passing force_fetch=True
            rates = get_rates(from_currency_upper, force_fetch=True)
            if not rates:
                console.log("[bold red]Error:[/bold red] Could not fetch rates. Retrying...")
                time.sleep(interval)
                continue

            # Check if 'to' currency exists
            to_currency_upper = to_currency.upper()
            if to_currency_upper not in rates:
                suggestions = find_similar_currencies(to_currency_upper)
                rprint(f"[bold red]Error:[/bold red] The currency '{to_currency_upper}' is not supported.")
                if suggestions:
                    rprint(f" • Did you mean one of these? [cyan]{', '.join(suggestions)}[/cyan]")
                rprint(" • Use the [bold yellow]list[/bold yellow] command to see all supported currencies.")
                break # Exit the loop if the currency is not supported

            # The API provides direct conversion if the 'from' currency is the base
            converted_amount = amount * rates[to_currency_upper]
            
            # Print on a new line each time
            console.print(f"[bold green]{amount:,.2f} {from_currency_upper} is {converted_amount:,.2f} {to_currency_upper} (Last updated: {datetime.now().strftime('%H:%M:%S')})[/bold green]")
            
            time.sleep(interval)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]Live conversion stopped.[/yellow]")


# --- Entry Point ---
if __name__ == "__main__":
    # This is needed to run the CLI with arguments passed via the script
    # It allows you to run it like: `python your_script_name.py rates USD`
    currency_cli()
