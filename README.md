Currency Converter CLI
A powerful and user-friendly command-line interface (CLI) tool for real-time currency conversion, rate lookup, and searching. Built with Python, this tool is designed for developers and users who need quick and accurate currency information directly from their terminal.

Key Features
Live Conversion: Convert amounts between currencies with real-time updates.

Exchange Rate Lookup: Get the latest exchange rates for any base currency.

Intelligent Search: Find currency codes by searching for country names or vice versa. The search functionality is flexible and provides helpful matches.

Friendly Error Handling: Get intelligent suggestions for common typos in currency codes, preventing frustration.

Caching: The tool caches exchange rates to reduce API calls and improve performance.

Rich Output: Uses the rich library to provide beautifully formatted, colorful, and easy-to-read output.

Prerequisites
To run this tool, you need the following installed:

Python 3.6+

An API Key from ExchangeRate-API. A free plan is available and sufficient for this tool.

Installation
Follow these steps to set up the project on your local machine.

1. File Structure
Create a new directory for your project and add the following files:

currency_converter_cli/
├── .env
├── .gitignore
├── currency_cli.py
└── currency_data.py

2. Paste the Code
Paste the code for currency_cli.py (from the Canvas document) into currency_cli.py.

Create a new file named currency_data.py and paste the following content into it:

# currency_data.py
CURRENCY_DATA = {
    "USD": "United States Dollar",
    "EUR": "Euro",
    "GBP": "British Pound Sterling",
    "JPY": "Japanese Yen",
    "AUD": "Australian Dollar",
    "CAD": "Canadian Dollar",
    "CHF": "Swiss Franc",
    "CNY": "Chinese Yuan",
    "SEK": "Swedish Krona",
    "NZD": "New Zealand Dollar",
    "MXN": "Mexican Peso",
    "SGD": "Singapore Dollar",
    "HKD": "Hong Kong Dollar",
    "NOK": "Norwegian Krone",
    "KRW": "South Korean Won",
    "TRY": "Turkish Lira",
    "RUB": "Russian Ruble",
    "INR": "Indian Rupee",
    "BRL": "Brazilian Real",
    "ZAR": "South African Rand",
    "AED": "United Arab Emirates Dirham",
    "AFN": "Afghan Afghani",
    "ALL": "Albanian Lek",
    "AMD": "Armenian Dram",
    "AOA": "Angolan Kwanza",
    "ARS": "Argentine Peso",
    "AWG": "Aruban Florin",
    "AZN": "Azerbaijani Manat",
    "BAM": "Bosnia and Herzegovina Convertible Mark",
    "BBD": "Barbadian Dollar",
    "BDT": "Bangladeshi Taka",
    "BGN": "Bulgarian Lev",
    "BHD": "Bahraini Dinar",
    "BIF": "Burundian Franc",
    "BMD": "Bermudian Dollar",
    "BND": "Brunei Dollar",
    "BOB": "Bolivian Boliviano",
    "BSD": "Bahamian Dollar",
    "BTN": "Bhutanese Ngultrum",
    "BWP": "Botswana Pula",
    "BYN": "Belarusian Ruble",
    "BZD": "Belize Dollar",
    "CDF": "Congolese Franc",
    "CLP": "Chilean Peso",
    "COP": "Colombian Peso",
    "CRC": "Costa Rican Colón",
    "CUP": "Cuban Peso",
    "CVE": "Cape Verdean Escudo",
    "CZK": "Czech Koruna",
    "DJF": "Djiboutian Franc",
    "DKK": "Danish Krone",
    "DOP": "Dominican Peso",
    "DZD": "Algerian Dinar",
    "EGP": "Egyptian Pound",
    "ERN": "Eritrean Nakfa",
    "ETB": "Ethiopian Birr",
    "FJD": "Fijian Dollar",
    "FKP": "Falkland Islands Pound",
    "FOK": "Faroese Króna",
    "GEL": "Georgian Lari",
    "GGP": "Guernsey Pound",
    "GHS": "Ghanaian Cedi",
    "GIP": "Gibraltar Pound",
    "GMD": "Gambian Dalasi",
    "GNF": "Guinean Franc",
    "GTQ": "Guatemalan Quetzal",
    "GYD": "Guyanese Dollar",
    "HNL": "Honduran Lempira",
    "HRK": "Croatian Kuna",
    "HTG": "Haitian Gourde",
    "HUF": "Hungarian Forint",
    "IDR": "Indonesian Rupiah",
    "ILS": "Israeli New Shekel",
    "IMP": "Manx Pound",
    "IQD": "Iraqi Dinar",
    "IRR": "Iranian Rial",
    "ISK": "Icelandic Króna",
    "JEP": "Jersey Pound",
    "JMD": "Jamaican Dollar",
    "JOD": "Jordanian Dinar",
    "KES": "Kenyan Shilling",
    "KGS": "Kyrgyzstani Som",
    "KHR": "Cambodian Riel",
    "KID": "Kiribati Dollar",
    "KMF": "Comorian Franc",
    "KWD": "Kuwaiti Dinar",
    "KYD": "Cayman Islands Dollar",
    "KZT": "Kazakhstani Tenge",
    "LAK": "Lao Kip",
    "LBP": "Lebanese Pound",
    "LKR": "Sri Lankan Rupee",
    "LRD": "Liberian Dollar",
    "LSL": "Lesotho Loti",
    "LYD": "Libyan Dinar",
    "MAD": "Moroccan Dirham",
    "MDL": "Moldovan Leu",
    "MGA": "Malagasy Ariary",
    "MKD": "Macedonian Denar",
    "MMK": "Burmese Kyat",
    "MNT": "Mongolian Tögrög",
    "MOP": "Macanese Pataca",
    "MRU": "Mauritanian Ouguiya",
    "MUR": "Mauritian Rupee",
    "MVR": "Maldivian Rufiyaa",
    "MWK": "Malawian Kwacha",
    "MYR": "Malaysian Ringgit",
    "MZN": "Mozambican Metical",
    "NAD": "Namibian Dollar",
    "NGN": "Nigerian Naira",
    "NIO": "Nicaraguan Córdoba",
    "NPR": "Nepalese Rupee",
    "OMR": "Omani Rial",
    "PAB": "Panamanian Balboa",
    "PEN": "Peruvian Sol",
    "PGK": "Papua New Guinean Kina",
    "PHP": "Philippine Peso",
    "PKR": "Pakistani Rupee",
    "PLN": "Polish Złoty",
    "PYG": "Paraguayan Guaraní",
    "QAR": "Qatari Riyal",
    "RON": "Romanian Leu",
    "RSD": "Serbian Dinar",
    "RWF": "Rwandan Franc",
    "SAR": "Saudi Riyal",
    "SBD": "Solomon Islands Dollar",
    "SCR": "Seychellois Rupee",
    "SDG": "Sudanese Pound",
    "SHP": "Saint Helena Pound",
    "SLL": "Sierra Leonean Leone",
    "SOS": "Somali Shilling",
    "SRD": "Surinamese Dollar",
    "SSP": "South Sudanese Pound",
    "STN": "São Tomé and Príncipe Dobra",
    "SYP": "Syrian Pound",
    "SZL": "Eswatini Lilangeni",
    "THB": "Thai Baht",
    "TJS": "Tajikistani Somoni",
    "TMT": "Turkmenistan Manat",
    "TND": "Tunisian Dinar",
    "TOP": "Tongan Paʻanga",
    "TTD": "Trinidad and Tobago Dollar",
    "TVD": "Tuvaluan Dollar",
    "TWD": "New Taiwan Dollar",
    "TZS": "Tanzanian Shilling",
    "UAH": "Ukrainian Hryvnia",
    "UGX": "Ugandan Shilling",
    "UYU": "Uruguayan Peso",
    "UZS": "Uzbekistani Som",
    "VES": "Venezuelan Bolívar Soberano",
    "VND": "Vietnamese Đồng",
    "VUV": "Vanuatu Vatu",
    "WST": "Samoan Tālā",
    "XAF": "Central African CFA Franc",
    "XCD": "East Caribbean Dollar",
    "XDR": "Special Drawing Rights",
    "XOF": "West African CFA Franc",
    "XPF": "CFP Franc",
    "YER": "Yemeni Rial",
    "ZMW": "Zambian Kwacha",
    "ZWL": "Zimbabwean Dollar",
}

3. Install Dependencies
Open your terminal, navigate to the currency_converter_cli directory, and run the following command to install the required Python libraries:

pip install click requests rich

4. Add Your API Key
In currency_cli.py, replace "YOUR_API_KEY_HERE" with the key you obtained from ExchangeRate-API.

Usage
Use the command python currency_cli.py [command] [options] [arguments] to run the tool.

1. convert
Converts a given amount from one currency to another.

Syntax: convert <amount> <from_currency> <to_currency>

Example: python currency_cli.py convert 100 usd eur

Expected Output:

100.00 USD is 92.50 EUR



[Screenshot Placeholder]: Place a screenshot of the output for python currency_cli.py convert 100 usd eur.

2. live-convert
Continuously converts an amount and updates the rate in real-time. The default refresh interval is 5 seconds. Press Ctrl+C to stop the conversion.

Syntax: live-convert <amount> <from_currency> <to_currency> [--interval <seconds>]

Example: python currency_cli.py live-convert 50 aud cad --interval 10

Expected Output:

50.00 AUD is 45.23 CAD (Last updated: 14:30:15)
50.00 AUD is 45.25 CAD (Last updated: 14:30:25)
Live conversion stopped.



[Screenshot Placeholder]: Place a screenshot showing several lines of updated conversion rates for live-convert.

3. rates
Displays the latest exchange rates for a given base currency.

Syntax: rates <base_currency> [--plain]

Example: python currency_cli.py rates USD

Expected Output:

+-----------------+---------+
| Exchange Rates for USD |
+-----------------+---------+
| Currency        |     Rate|
+-----------------+---------+
| EUR             |   0.9250|
| JPY             | 145.7890|
... (many more lines)
+-----------------+---------+



[Screenshot Placeholder]: Place a screenshot of the full table output for python currency_cli.py rates USD.

4. list
Displays a list of all supported currency codes and their corresponding countries.

Syntax: list

Example: python currency_cli.py list

Expected Output:

+-----------------+-----------------------+
| Currency Codes and Countries |
+-----------------+-----------------------+
| Code            | Country               |
+-----------------+-----------------------+
| USD             | United States Dollar  |
| EUR             | Euro                  |
... (many more lines)
+-----------------+-----------------------+



[Screenshot Placeholder]: Place a screenshot of the full list of currencies output.

5. search
Searches for a currency code by a country name or a currency code fragment.

Syntax: search <query>

Example: python currency_cli.py search "united"

Expected Output:

Found 2 matches for 'united':
 • AED is the currency for United Arab Emirates Dirham
 • USD is the currency for United States Dollar



[Screenshot Placeholder]: Place a screenshot of the search results for python currency_cli.py search "united".

Error Handling & User Feedback
This tool is designed to be helpful. If you enter an unsupported currency code, it will not just fail. Instead, it will suggest similar-looking currency codes to help you find the correct one.

Example:

python currency_cli.py convert 100 USD TZS



Expected Output:

[Error]: The currency 'TZS' is not supported.
 • Did you mean one of these? TZD, TND, TRY
 • Use the list command to see all supported currencies.



[Screenshot Placeholder]: Place a screenshot of the output showing a suggested currency from a typo.

Temporary Files
After running the tool, you may notice some temporary files and folders:

rates_cache.json: This file is created to store the most recent exchange rates fetched from the API. The tool uses this cache to avoid making redundant API calls, which is especially useful for the live-convert command. The cache is automatically updated after a set period.

__pycache__: This is a directory created by Python to store pre-compiled bytecode files (.pyc). These files help Python run faster on subsequent executions.

You don't need to commit either of these to version control. They are automatically generated and can be safely ignored. Your .gitignore file correctly handles the .env file, but you may also want to add __pycache__ and rates_cache.json to it if you're not already doing so.