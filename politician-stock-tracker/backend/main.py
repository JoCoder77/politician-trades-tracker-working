from fastapi import FastAPI, HTTPException, Query
from database import get_supabase_client
from typing import List, Optional

app = FastAPI(title="Politician Stock Tracker API")
supabase = get_supabase_client()

@app.get("/")
def read_root():
    return {"message": "Welcome to Politician Stock Tracker API"}

@app.get("/trades")
def get_trades(
    limit: int = 20, 
    offset: int = 0,
    politician: Optional[str] = None,
    asset_type: Optional[str] = None
):
    query = supabase.table("trades").select("*, politicians(name, party, state)").order("filing_date", desc=True)
    
    if politician:
        # This assumes we have a way to filter by name or ID. 
        # Ideally filter by politician_id, but for MVP we might filter by joined query if Supabase supports it easily via API
        # Or we filter by a known politician ID.
        # For now, let's keep it simple.
        pass

    if asset_type:
        query = query.eq("asset_type", asset_type)
        
    query = query.range(offset, offset + limit - 1)
    response = query.execute()
    
    return response.data

@app.get("/politicians")
def get_politicians():
    response = supabase.table("politicians").select("*").execute()
    return response.data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
