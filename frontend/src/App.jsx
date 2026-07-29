import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Activity, Calendar, TrendingDown, CheckCircle, RefreshCw, Flag } from 'lucide-react';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, ReferenceLine, CartesianGrid } from 'recharts';
import './App.css';

const API_BASE_URL = 'http://127.0.0.1:5000/api';

function App() {
  const [data, setData] = useState(null);
  const [events, setEvents] = useState([]);
  const [timeSeries, setTimeSeries] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchMetrics = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.get(`${API_BASE_URL}/change-point`);
      if (response.data.status === 'success') {
        setData(response.data.data);
        setEvents(response.data.events || []);
        setTimeSeries(response.data.time_series || []);
      } else {
        setError('Failed to load metrics from API.');
      }
    } catch (err) {
      setError('Could not connect to Flask API. Ensure backend is running.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMetrics();
  }, []);

  return (
    <div className="dashboard-container">
      <header className="header">
        <div>
          <h1>Birhan Energies</h1>
          <p className="subtitle">Brent Crude Oil Change-Point & Geopolitical Impact Dashboard</p>
        </div>
        <button className="refresh-btn" onClick={fetchMetrics} disabled={loading}>
          <RefreshCw className={loading ? 'spin' : ''} size={16} /> Refresh Data
        </button>
      </header>

      {loading && <div className="card status-card">Loading Change-Point Analysis...</div>}

      {error && <div className="card error-card"><strong>Error:</strong> {error}</div>}

      {!loading && !error && data && (
        <>
          {/* Key Metric Cards */}
          <main className="grid">
            <div className="card metric-card highlight">
              <div className="card-header">
                <Calendar size={20} className="icon-blue" />
                <span>Detected Change Point</span>
              </div>
              <div className="metric-value">{data.change_date}</div>
              <div className="metric-sub">Series Index: #{data.tau_index}</div>
            </div>

            <div className="card metric-card">
              <div className="card-header">
                <Activity size={20} className="icon-green" />
                <span>Pre-Shift Mean (μ₁)</span>
              </div>
              <div className="metric-value">${data.mu_1.toFixed(2)}</div>
              <div className="metric-sub">Mean price before shift</div>
            </div>

            <div className="card metric-card">
              <div className="card-header">
                <TrendingDown size={20} className="icon-red" />
                <span>Post-Shift Mean (μ₂)</span>
              </div>
              <div className="metric-value">${data.mu_2.toFixed(2)}</div>
              <div className="metric-sub">Mean price after shift</div>
            </div>

            <div className="card metric-card">
              <div className="card-header">
                <TrendingDown size={20} className="icon-red" />
                <span>Magnitude Shift</span>
              </div>
              <div className="metric-value badge-down">{data.pct_change}%</div>
              <div className="metric-sub">Regime price differential</div>
            </div>
          </main>

          {/* Time Series Chart */}
          <section className="card chart-card">
            <h2 className="section-title">Brent Crude Oil Price Trend & Regime Switch Line</h2>
            <div className="chart-wrapper">
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={timeSeries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                  <XAxis dataKey="date" stroke="#94a3b8" />
                  <YAxis stroke="#94a3b8" domain={['auto', 'auto']} unit="$" />
                  <Tooltip contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f8fafc' }} />
                  <Line 
  type="monotone" 
  dataKey="price" 
  stroke="#38bdf8" 
  strokeWidth={2} 
  dot={false} 
  connectNulls={true} 
/>
  
                  {/* Vertical line marking detected change point */}
                  <ReferenceLine x={data.change_date} stroke="#f87171" strokeDasharray="4 4" label={{ value: 'Change Point', fill: '#f87171', position: 'top' }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </section>

          {/* Key Geopolitical Events List */}
          <section className="card full-width">
            <div className="card-header">
              <Flag size={20} className="icon-blue" />
              <span>Correlated Market & Geopolitical Events</span>
            </div>
            <ul className="events-list">
              {events.map((e, idx) => (
                <li key={idx} className={e.date === data.change_date ? 'event-item active-event' : 'event-item'}>
                  <span className="event-date">{e.date}</span>
                  <span className="event-desc">{e.event}</span>
                </li>
              ))}
            </ul>
          </section>
        </>
      )}
    </div>
  );
}

export default App;