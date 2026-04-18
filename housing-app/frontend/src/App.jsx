import { useState, useEffect, useRef } from "react";
import "./App.css";

const API = "http://localhost:5000/api";

const INIT = {
  area: 5000,
  bedrooms: 3,
  bathrooms: 2,
  stories: 2,
  mainroad: "yes",
  guestroom: "no",
  basement: "no",
  hotwaterheating: "no",
  airconditioning: "no",
  parking: 1,
  prefarea: "no",
  furnishingstatus: "semi-furnished",
};

function BarChart(props) {
  let data = props.data;
  if (data === null || data === undefined) {
      return null;
  }
  
  let entries = Object.entries(data);
  entries.sort(function(a, b) {
      let valA = Math.abs(a[1]);
      let valB = Math.abs(b[1]);
      return valB - valA;
  });
  
  let max = 0;
  for (let i = 0; i < entries.length; i++) {
      let val = Math.abs(entries[i][1]);
      if (val > max) {
          max = val;
      }
  }

  let elements = [];
  for (let i = 0; i < entries.length; i++) {
      let key = entries[i][0];
      let val = entries[i][1];
      
      let pct = 0;
      if (max !== 0) {
          pct = (Math.abs(val) / max) * 100;
      }
      
      let positive = true;
      if (val < 0) {
          positive = false;
      }
      
      let color = "";
      if (positive) {
          color = "#00c853";
      } else {
          color = "#ff1744";
      }
      
      let displayVal = val.toLocaleString();
      if (val > 0) {
          displayVal = "+" + displayVal;
      }
      
      elements.push(
          <div key={key} className="bar-row">
            <span className="bar-label">{key}</span>
            <div className="bar-track">
              <div
                className="bar-fill"
                style={{
                  width: pct + "%",
                  background: color,
                }}
              />
            </div>
            <span
              className="bar-value"
              style={{
                color: color,
              }}
            >
              {displayVal}
            </span>
          </div>
      );
  }

  return (
    <div className="bar-chart-container">
      {elements}
    </div>
  );
}


export default function App() {
  const [form, setForm] = useState(INIT);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  function handleChange(field, value) {
    let newForm = Object.assign({}, form);
    newForm[field] = value;
    setForm(newForm);
  }

  const predict = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const data = await res.json();
      if (data.error) setError(data.error);
      else setResult(data);
    } catch (e) {
      setError("Cannot reach backend. Is Flask running on port 5000?");
    }
    setLoading(false);
  };

  function ToggleRow(props) {
    let label = props.label;
    let field = props.field;
    
    let isYes = false;
    if (form[field] === "yes") {
        isYes = true;
    }
    
    let isNo = false;
    if (form[field] === "no") {
        isNo = true;
    }

    return (
      <div className="row-style">
        <label className="label-style">{label}</label>
        <div className="toggle-container">
           <button
              onClick={function() { handleChange(field, "yes"); }}
              style={{
                background: isYes ? "#00c853" : "#1a1a1a",
                color: isYes ? "#fff" : "#555",
                borderColor: isYes ? "transparent" : "#2a2a2a",
              }}
              className="toggle-style"
           >
              yes
           </button>
           <button
              onClick={function() { handleChange(field, "no"); }}
              style={{
                background: isNo ? "#444" : "#1a1a1a",
                color: isNo ? "#fff" : "#555",
                borderColor: isNo ? "transparent" : "#2a2a2a",
              }}
              className="toggle-style"
           >
              no
           </button>
        </div>
      </div>
    );
  }

  function NumRow(props) {
    let label = props.label;
    let field = props.field;
    let min = props.min;
    let max = props.max;
    let step = props.step;
    
    if (step === undefined) {
        step = 1;
    }

    function handleMinus() {
        let currentVal = Number(form[field]);
        let newVal = currentVal - step;
        if (newVal < min) {
            newVal = min;
        }
        handleChange(field, newVal);
    }
    
    function handlePlus() {
        let currentVal = Number(form[field]);
        let newVal = currentVal + step;
        if (newVal > max) {
            newVal = max;
        }
        handleChange(field, newVal);
    }
    
    let displayValue = form[field];
    if (field === "area") {
        displayValue = Number(form[field]).toLocaleString();
    }

    return (
      <div className="row-style">
        <label className="label-style">{label}</label>
        <div className="num-row-controls">
          <button onClick={handleMinus} className="step-btn">−</button>
          <span className="num-value">{displayValue}</span>
          <button onClick={handlePlus} className="step-btn">+</button>
        </div>
      </div>
    );
  }

  return (
    <div className="app-wrapper">
      <div className="header">
        <div className="header-content">
          <div className="logo-container">
            <span className="logo-text">
              HousePricer
            </span>
          </div>
        </div>
      </div>

      <div className="main-container">
        {!result ? (
          <div className="form-container">
            <div className="card">
              <NumRow label="Area (sq ft)" field="area" min={500} max={20000} step={100} />
              <NumRow label="Bedrooms" field="bedrooms" min={1} max={6} />
              <NumRow label="Bathrooms" field="bathrooms" min={1} max={4} />
              <NumRow label="Stories" field="stories" min={1} max={4} />
              <NumRow label="Parking spots" field="parking" min={0} max={3} />
              <ToggleRow label="Main road access" field="mainroad" />
              <ToggleRow label="Guest room" field="guestroom" />
              <ToggleRow label="Basement" field="basement" />
              <ToggleRow label="Hot water heating" field="hotwaterheating" />
              <ToggleRow label="Air conditioning" field="airconditioning" />
              <ToggleRow label="Preferred area" field="prefarea" />
              <div className="row-style">
                <label className="label-style">Furnishing</label>
                <select
                  value={form.furnishingstatus}
                  onChange={function(e) { handleChange("furnishingstatus", e.target.value); }}
                  className="furnishing-select"
                >
                  <option value="furnished">furnished</option>
                  <option value="semi-furnished">semi-furnished</option>
                  <option value="unfurnished">unfurnished</option>
                </select>
              </div>
            </div>

            <button
              onClick={predict}
              disabled={loading}
              className="predict-btn"
            >
              {loading ? "RUNNING MODEL..." : "▶  PREDICT PRICE"}
            </button>
            {error && (
              <div className="error-box">
                ERROR: {error}
              </div>
            )}
          </div>
        ) : (
          <div className="result-container">
            <button 
              onClick={() => setResult(null)} 
              className="back-btn"
            >
              ← BACK TO FORM
            </button>
            
            <div className="card price-card">
              <div className="price-label">
                ESTIMATED PRICE
              </div>
              <div className="price-value">
                {result.formatted}
              </div>
              <div className="price-subtext">
                ≈ ₹{(result.prediction / 1e5).toFixed(2)} Lakhs
              </div>
            </div>

            <div className="card section-margin">
              <div className="chart-title">Feature Sensitivity (₹/unit)</div>
              <BarChart data={result.sensitivities} />
            </div>


          </div>
        )}
      </div>
    </div>
  );
}


