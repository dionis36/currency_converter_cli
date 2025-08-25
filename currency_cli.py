
import os
import json
import time
from datetime import datetime, timedelta

import click
import requests
from rich.console import Console
from rich.table import Table
from rich import print as rprint

# --- Configuration ---
# You need to get a free API key from https://www.exchangerate-api.com/
# Sign up, get your key, and paste it here.
API_KEY = "228e1e8b9a7f2a83d8f64632"
API_BASE_URL = f"https://v6.exchangerate-api.com/v6/{API_KEY}"
CACHE_FILE = "rates_cache.json"
CACHE_EXPIRY_MINUTES = 60

# Data for currency codes and countries. Embedded for simplicity.
# Sourced from a public domain list.
CURRENCY_DATA = {
    "AFN": "Afghanistan",
    "EUR": "Åland Islands",
    "ALL": "Albania",
    "DZD": "Algeria",
    "USD": "American Samoa",
    "EUR": "Andorra",
    "AOA": "Angola",
    "XCD": "Anguilla",
    "XCD": "Antigua and Barbuda",
    "ARS": "Argentina",
    "AMD": "Armenia",
    "AWG": "Aruba",
    "AUD": "Australia",
    "EUR": "Austria",
    "AZN": "Azerbaijan",
    "BSD": "Bahamas (The)",
    "BHD": "Bahrain",
    "BDT": "Bangladesh",
    "BBD": "Barbados",
    "BYN": "Belarus",
    "EUR": "Belgium",
    "BZD": "Belize",
    "XOF": "Benin",
    "BMD": "Bermuda",
    "INR": "Bhutan",
    "BTN": "Bhutan",
    "BOB": "Bolivia (Plurinational State of)",
    "BOV": "Bolivia (Plurinational State of)",
    "BAM": "Bosnia and Herzegovina",
    "BWP": "Botswana",
    "NOK": "Bouvet Island",
    "BRL": "Brazil",
    "USD": "British Indian Ocean Territory (The)",
    "BND": "Brunei Darussalam",
    "BGN": "Bulgaria",
    "XOF": "Burkina Faso",
    "BIF": "Burundi",
    "CVE": "Cabo Verde",
    "KHR": "Cambodia",
    "XAF": "Cameroon",
    "CAD": "Canada",
    "KYD": "Cayman Islands (The)",
    "XAF": "Central African Republic (The)",
    "XAF": "Chad",
    "CLP": "Chile",
    "CLF": "Chile",
    "CNY": "China",
    "AUD": "Christmas Island",
    "AUD": "Cocos (Keeling) Islands (The)",
    "COP": "Colombia",
    "COU": "Colombia",
    "KMF": "Comoros (The)",
    "CDF": "Congo (The Democratic Republic of the)",
    "XAF": "Congo (The)",
    "NZD": "Cook Islands (The)",
    "CRC": "Costa Rica",
    "XOF": "Côte d'Ivoire",
    "HRK": "Croatia",
    "CUP": "Cuba",
    "CUC": "Cuba",
    "ANG": "Curaçao",
    "EUR": "Cyprus",
    "CZK": "Czechia",
    "DKK": "Denmark",
    "DJF": "Djibouti",
    "XCD": "Dominica",
    "DOP": "Dominican Republic (The)",
    "USD": "Ecuador",
    "EGP": "Egypt",
    "USD": "El Salvador",
    "XAF": "Equatorial Guinea",
    "ERN": "Eritrea",
    "EUR": "Estonia",
    "ETB": "Ethiopia",
    "FKP": "Falkland Islands (The) [Malvinas]",
    "DKK": "Faroe Islands (The)",
    "FJD": "Fiji",
    "EUR": "Finland",
    "EUR": "France",
    "EUR": "French Guiana",
    "XPF": "French Polynesia",
    "EUR": "French Southern Territories (The)",
    "XAF": "Gabon",
    "GMD": "Gambia (The)",
    "GEL": "Georgia",
    "EUR": "Germany",
    "GHS": "Ghana",
    "GIP": "Gibraltar",
    "EUR": "Greece",
    "DKK": "Greenland",
    "XCD": "Grenada",
    "EUR": "Guadeloupe",
    "USD": "Guam",
    "GTQ": "Guatemala",
    "GBP": "Guernsey",
    "GNF": "Guinea",
    "XOF": "Guinea-Bissau",
    "GYD": "Guyana",
    "HTG": "Haiti",
    "USD": "Haiti",
    "AUD": "Heard Island and McDonald Islands",
    "EUR": "Holy See (The)",
    "HNL": "Honduras",
    "HKD": "Hong Kong",
    "HUF": "Hungary",
    "ISK": "Iceland",
    "INR": "India",
    "IDR": "Indonesia",
    "XDR": "International Monetary Fund (IMF) ",
    "IRR": "Iran (Islamic Republic of)",
    "IQD": "Iraq",
    "EUR": "Ireland",
    "GBP": "Isle of Man",
    "ILS": "Israel",
    "EUR": "Italy",
    "JMD": "Jamaica",
    "JPY": "Japan",
    "GBP": "Jersey",
    "JOD": "Jordan",
    "KZT": "Kazakhstan",
    "KES": "Kenya",
    "AUD": "Kiribati",
    "KPW": "Korea (the Democratic People's Republic of)",
    "KRW": "Korea (the Republic of)",
    "KWD": "Kuwait",
    "KGS": "Kyrgyzstan",
    "LAK": "Lao People's Democratic Republic (the)",
    "EUR": "Latvia",
    "LBP": "Lebanon",
    "LSL": "Lesotho",
    "ZAR": "Lesotho",
    "LRD": "Liberia",
    "LYD": "Libya",
    "CHF": "Liechtenstein",
    "EUR": "Lithuania",
    "EUR": "Luxembourg",
    "MOP": "Macao",
    "MKD": "North Macedonia",
    "MGA": "Madagascar",
    "MWK": "Malawi",
    "MYR": "Malaysia",
    "MVR": "Maldives",
    "XOF": "Mali",
    "EUR": "Malta",
    "USD": "Marshall Islands (The)",
    "EUR": "Martinique",
    "MRU": "Mauritania",
    "MUR": "Mauritius",
    "EUR": "Mayotte",
    "MXN": "Mexico",
    "MXV": "Mexico",
    "USD": "Micronesia (Federated States of)",
    "MDL": "Moldova (the Republic of)",
    "EUR": "Monaco",
    "MNT": "Mongolia",
    "EUR": "Montenegro",
    "XCD": "Montserrat",
    "MAD": "Morocco",
    "MZN": "Mozambique",
    "MMK": "Myanmar",
    "NAD": "Namibia",
    "ZAR": "Namibia",
    "AUD": "Nauru",
    "NPR": "Nepal",
    "EUR": "Netherlands (The)",
    "XPF": "New Caledonia",
    "NZD": "New Zealand",
    "NIO": "Nicaragua",
    "XOF": "Niger (The)",
    "NGN": "Nigeria",
    "NZD": "Niue",
    "AUD": "Norfolk Island",
    "USD": "Northern Mariana Islands (The)",
    "NOK": "Norway",
    "OMR": "Oman",
    "PKR": "Pakistan",
    "USD": "Palau",
    "PAB": "Panama",
    "USD": "Panama",
    "PGK": "Papua New Guinea",
    "PYG": "Paraguay",
    "PEN": "Peru",
    "PHP": "Philippines (The)",
    "NZD": "Pitcairn",
    "PLN": "Poland",
    "EUR": "Portugal",
    "USD": "Puerto Rico",
    "QAR": "Qatar",
    "EUR": "Réunion",
    "RON": "Romania",
    "RUB": "Russian Federation (The)",
    "RWF": "Rwanda",
    "EUR": "Saint Barthélemy",
    "SHP": "Saint Helena, Ascension and Tristan da Cunha",
    "XCD": "Saint Kitts and Nevis",
    "XCD": "Saint Lucia",
    "EUR": "Saint Martin (French part)",
    "EUR": "Saint Pierre and Miquelon",
    "XCD": "Saint Vincent and the Grenadines",
    "WST": "Samoa",
    "EUR": "San Marino",
    "STN": "Sao Tome and Principe",
    "SAR": "Saudi Arabia",
    "XOF": "Senegal",
    "RSD": "Serbia",
    "SCR": "Seychelles",
    "SLL": "Sierra Leone",
    "SGD": "Singapore",
    "ANG": "Sint Maarten (Dutch part)",
    "SBD": "Solomon Islands",
    "SOS": "Somalia",
    "ZAR": "South Africa",
    "SSP": "South Sudan",
    "EUR": "Spain",
    "LKR": "Sri Lanka",
    "SDG": "Sudan (The)",
    "SRD": "Suriname",
    "NOK": "Svalbard and Jan Mayen",
    "SZL": "Eswatini",
    "SEK": "Sweden",
    "CHE": "Switzerland",
    "CHW": "Switzerland",
    "SYP": "Syrian Arab Republic",
    "TWD": "Taiwan (Province of China)",
    "TJS": "Tajikistan",
    "TZS": "Tanzania, United Republic of",
    "THB": "Thailand",
    "USD": "Timor-Leste",
    "XOF": "Togo",
    "NZD": "Tokelau",
    "TOP": "Tonga",
    "TTD": "Trinidad and Tobago",
    "TND": "Tunisia",
    "TRY": "Turkey",
    "TMT": "Turkmenistan",
    "AUD": "Turks and Caicos Islands",
    "NZD": "Tuvalu",
    "UGX": "Uganda",
    "UAH": "Ukraine",
    "AED": "United Arab Emirates",
    "GBP": "United Kingdom of Great Britain and Northern Ireland (The)",
    "USD": "United States Minor Outlying Islands (The)",
    "USD": "United States of America (The)",
    "UYU": "Uruguay",
    "UZS": "Uzbekistan",
    "VUV": "Vanuatu",
    "VES": "Venezuela (Bolivarian Republic of)",
    "VND": "Viet Nam",
    "USD": "Virgin Islands (British)",
    "USD": "Virgin Islands (U.S.)",
    "WST": "Wallis and Futuna",
    "XAF": "Western Sahara",
    "YER": "Yemen",
    "ZMW": "Zambia",
    "ZWL": "Zimbabwe",
}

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

def get_rates(base_currency):
    """
    Retrieves exchange rates, using a cache for efficiency.
    Returns the rates dictionary, or None if fetching fails.
    """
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
    if cached_data and cached_data.get("base_code") == base_currency:
        get_console().log("[yellow]API call failed. Falling back to expired cache.[/yellow]")
        return cached_data.get("conversion_rates")
    
    return None

def get_exchange_rate(from_currency, to_currency, rates):
    """
    Calculates the exchange rate between two currencies using the retrieved rates.
    Returns the rate or None if currencies are not found.
    """
    from_rate = rates.get(from_currency.upper())
    to_rate = rates.get(to_currency.upper())
    
    if from_rate is None or to_rate is None:
        return None
    
    # The API gives us rates relative to the base currency.
    # To convert from one currency to another, we first convert to the base currency (rate/rate)
    # and then to the target currency (rate*rate).
    return to_rate / from_rate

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

    # Use the 'from' currency as the base for the API call
    rates = get_rates(from_currency.upper())
    if not rates:
        console.log("[bold red]Error:[/bold red] Could not fetch rates. Please check your API key or internet connection.")
        return

    # Check if target currency exists
    if to_currency.upper() not in rates:
        console.log(f"[bold red]Error:[/bold red] Currency '{to_currency.upper()}' not found.")
        return

    # The API provides direct conversion if the 'from' currency is the base
    converted_amount = amount * rates[to_currency.upper()]
    
    if output == 'json':
        result = {
            "from_currency": from_currency.upper(),
            "to_currency": to_currency.upper(),
            "amount": amount,
            "converted_amount": round(converted_amount, 2)
        }
        console.print(json.dumps(result, indent=2))
    else:
        # Default to text output
        console.print(f"[bold green]{amount:,.2f} {from_currency.upper()} is {converted_amount:,.2f} {to_currency.upper()}[/bold green]")

@currency_cli.command()
@click.argument("base_currency")
@click.option("--plain", is_flag=True, default=False, help="Display rates as plain JSON instead of a table.")
def rates(base_currency, plain):
    """Shows the latest exchange rates for a given base currency."""
    console = get_console()
    rates_data = get_rates(base_currency.upper())
    
    if not rates_data:
        console.log("[bold red]Error:[/bold red] Could not fetch rates. Please check your API key or internet connection.")
        return

    if plain:
        console.print(json.dumps(rates_data, indent=2))
        return

    table = Table(title=f"Exchange Rates for {base_currency.upper()}", style="cyan")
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
        return
        
    table = Table(title=f"Search Results for '{query}'", style="cyan")
    table.add_column("Code", style="magenta", justify="left")
    table.add_column("Country", style="green", justify="left")
    
    for code, country in found_matches:
        table.add_row(code, country)

    console.print(table)


# --- Entry Point ---
if __name__ == "__main__":
    # This is needed to run the CLI with arguments passed via the script
    # It allows you to run it like: `python your_script_name.py rates USD`
    currency_cli()
