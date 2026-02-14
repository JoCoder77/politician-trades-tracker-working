import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [trades, setTrades] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Modify this URL to point to your deployed FastAPI backend
    fetch('http://localhost:8000/trades')
      .then(res => res.json())
      .then(data => {
        setTrades(data)
        setLoading(false)
      })
      .catch(err => {
        console.error("Error fetching trades:", err)
        setLoading(false)
      })
  }, [])

  return (
    <div className="container mx-auto p-4">
      <h1 className="text-3xl font-bold mb-4">Politician Stock Tracker</h1>

      {loading ? (
        <p>Loading trades...</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full bg-white border border-gray-300">
            <thead>
              <tr className="bg-gray-100">
                <th className="py-2 px-4 border-b">Politician</th>
                <th className="py-2 px-4 border-b">Party/State</th>
                <th className="py-2 px-4 border-b">Asset</th>
                <th className="py-2 px-4 border-b">Ticker</th>
                <th className="py-2 px-4 border-b">Type</th>
                <th className="py-2 px-4 border-b">Date</th>
                <th className="py-2 px-4 border-b">Doc</th>
              </tr>
            </thead>
            <tbody>
              {trades.map((trade) => (
                <tr key={trade.id} className="hover:bg-gray-50">
                  <td className="py-2 px-4 border-b">{trade.politicians?.name || 'Unknown'}</td>
                  <td className="py-2 px-4 border-b">{trade.politicians?.party} ({trade.politicians?.state})</td>
                  <td className="py-2 px-4 border-b">{trade.asset_type}</td>
                  <td className="py-2 px-4 border-b font-mono">{trade.ticker}</td>
                  <td className="py-2 px-4 border-b">
                    <span className={`px-2 py-1 rounded text-sm ${trade.transaction_type === 'Purchase' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                      }`}>
                      {trade.transaction_type}
                    </span>
                  </td>
                  <td className="py-2 px-4 border-b">{trade.filing_date}</td>
                  <td className="py-2 px-4 border-b">
                    <a
                      href={`https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/${trade.year}/${trade.doc_id}.pdf`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:underline"
                    >
                      PDF
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {trades.length === 0 && <p className="text-center mt-4">No trades found or database empty.</p>}
        </div>
      )}
    </div>
  )
}

export default App
