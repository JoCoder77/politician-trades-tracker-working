import requests
import xmltodict
import os
import datetime
from database import get_supabase_client
from dotenv import load_dotenv

load_dotenv()

# URL for House Financial Disclosure XML (Index)
# This file lists all filings for the year
YEAR = datetime.datetime.now().year
HOUSE_FD_XML_URL = f"https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{YEAR}FD.xml"

# Base URL for PDFs (if needed, though user requested XML parsing)
HOUSE_PDF_BASE_URL = "https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/"

supabase = get_supabase_client()

def fetch_house_filings():
    """Fetches the latest House FD XML."""
    print(f"Fetching House filings from {HOUSE_FD_XML_URL}...")
    try:
        response = requests.get(HOUSE_FD_XML_URL)
        response.raise_for_status()
        data = xmltodict.parse(response.content)
        return data.get('FinancialDisclosure', {}).get('Member', [])
    except Exception as e:
        print(f"Error fetching House filings: {e}")
        return []

def parse_filing(filing):
    """
    Parses a single filing entry from the XML index.
    Note: The XML index contains metadata. Detailed trade info (asset, ticker) 
    is typically inside the PDF referenced by DocID. 
    However, for this task, we extracting what's available in the XML 
    and preparing the structure for PDF parsing or detailed XML if available.
    """
    doc_id = filing.get('DocID')
    filing_type = filing.get('FilingType')
    
    # We are primarily interested in PTR (Periodic Transaction Reports)
    if filing_type != 'P': 
        return None

    politician_name = f"{filing.get('First')} {filing.get('Last')}"
    state = filing.get('StateDst')
    year = filing.get('Year')
    filing_date_str = filing.get('FilingDate')
    filing_date = None
    if filing_date_str:
        try:
            # House XML often uses M/D/YYYY
            filing_date = datetime.datetime.strptime(filing_date_str, "%m/%d/%Y").strftime("%Y-%m-%d")
        except ValueError:
             try:
                # Try YYYY-MM-DD just in case
                filing_date = datetime.datetime.strptime(filing_date_str, "%Y-%m-%d").strftime("%Y-%m-%d")
             except ValueError:
                filing_date = None # Or keep original if DB accepts it, but safer to None or current date?

    
    # In a real full production system, we would download the PDF here:
    # pdf_url = f"{HOUSE_PDF_BASE_URL}{year}/{doc_id}.pdf"
    # and use pdfplumber or similar to extract trade rows.
    
    # For now, we store the filing metadata.
    return {
        "doc_id": doc_id,
        "politician_name": politician_name,
        "state": state,
        "year": year,
        "filing_date": filing_date,
        "filing_type": filing_type
    }

def process_filings():
    filings = fetch_house_filings()
    print(f"Found {len(filings)} filings.")
    
    new_trades = []
    
    # In a real scenario, we'd check against a 'last_processed_id' in DB 
    # or check if DocID exists to avoid duplicates.
    # For this skeleton, we'll try to insert and ignore duplicates on conflict (if configured)
    # or just check existence.
    
    # Sort filings by date to process oldest first if needed, or keeping XML order
    # XML usually has latest on top or bottom? We'll assume list order.
    
    for entry in filings:
        parsed = parse_filing(entry)
        if parsed:
            print(f"Processing filing for {parsed['politician_name']} ({parsed['doc_id']})")
            
            # 1. UPSERT POLITICIAN
            # We try to find the politician by name (naive) or just insert.
            # Ideally we have a unique ID. House XML has MemberID sometimes?
            # 'Member' tag has attributes?
            # Let's check attributes in a real XML.
            # For now, we use Name + State as a unique composite key or just Name.
            
            pol_data = {
                "name": parsed["politician_name"],
                "chamber": "house",
                "state": parsed["state"]
                # "party": ??? Not always in XML Index.
            }
            
            # Upsert politician. 
            # Note: Supabase upsert requires a unique constraint. 
            # We assume 'name' is unique for this MVP or we just duplicate.
            # Better: query first.
            
            existing_pol = supabase.table("politicians").select("id").eq("name", pol_data["name"]).execute()
            
            pol_id = None
            if existing_pol.data:
                pol_id = existing_pol.data[0]['id']
            else:
                new_pol = supabase.table("politicians").insert(pol_data).execute()
                if new_pol.data:
                    pol_id = new_pol.data[0]['id']
            
            if pol_id:
                # 2. INSERT TRADE/FILING
                # Since we don't have trade details, we create a placeholder trade 
                # or just record the filing.
                # User schema has 'trades' table. 
                # We will insert a record with 'asset_type' = 'Unknown (Filing Only)' 
                # to indicate we captured the filing.
                
                trade_data = {
                    "politician_id": pol_id,
                    "doc_id": parsed["doc_id"],
                    "filing_date": parsed["filing_date"],
                    # "year": parsed["year"], # Schema doesn't have year, and filing_date covers it.
                    "asset_type": "Filing Only (Check PDF)",
                    "ticker": "N/A",
                    "transaction_type": "N/A"
                }
                
                # Check duplication by doc_id
                try:
                    # print(f"Attempting insert: {trade_data}") 
                    supabase.table("trades").insert(trade_data).execute()
                    new_trades.append(trade_data)
                    print(f"Inserted trade/filing for {parsed['politician_name']}")
                except Exception as e:
                    print(f"Error inserting trade for {parsed['politician_name']}: {e}")

    # Send alerts if new trades found
    if new_trades:
        print(f"Sending alerts for {len(new_trades)} new trades...")
        from notifications import send_discord_alert
        send_discord_alert(new_trades)
        
    return new_trades
            
    return new_trades

if __name__ == "__main__":
    process_filings()
