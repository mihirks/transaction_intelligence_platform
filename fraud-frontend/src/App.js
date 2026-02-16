import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [form, setForm] = useState({
    accountId: "",
    deviceId: "",
    userId: "",
    amount: "",
    isFailed: false,
    label: 0
  });

  const [logs, setLogs] = useState([]);
  const [showModal, setShowModal] = useState(false);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;

    setForm({
      ...form,
      [name]: type === "checkbox" ? checked : value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const payload = {
      ...form,
      amount: Number(form.amount)
    };

    try {
      const res = await axios.post(
        "http://localhost:8080/api/txn",
        payload
      );

      const now = new Date().toISOString();
      const data = res.data;

      setLogs([
        `fraud-service | ${now} Message sent to Kafka: ${JSON.stringify(payload)}`,
        `fraud-service | ${now} FraudService received transaction`,
        `fraud-service | ${now} Generated Features: ${JSON.stringify(
          data.generatedFeatures
        )}`,
        `fraud-service | ${now} RISK=${data.risk} DECISION=${data.decision} SOURCE=${data.source}`
      ]);

    } catch (err) {
      setLogs([
        `fraud-service | ERROR: ${
          err.response?.data || err.message
        }`
      ]);
    }

    setShowModal(true);
  };

  return (
    <div className="container">
      <div className="card">
        <h2>💳 Fraud Detection Transaction</h2>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <input name="accountId" placeholder="Account ID" value={form.accountId} onChange={handleChange} required />
          </div>

          <div className="form-group">
            <input name="deviceId" placeholder="Device ID" value={form.deviceId} onChange={handleChange} required />
          </div>

          <div className="form-group">
            <input name="userId" placeholder="User ID" value={form.userId} onChange={handleChange} required />
          </div>

          <div className="form-group">
            <input name="amount" type="number" placeholder="Amount" value={form.amount} onChange={handleChange} required />
          </div>

          <div className="checkbox-group">
            <label>
              <input type="checkbox" name="isFailed" checked={form.isFailed} onChange={handleChange} />
              Failed Transaction
            </label>
          </div>

          <button type="submit" className="btn">
            Send Transaction
          </button>
        </form>
      </div>

      {/* output data modal */}
      {showModal && (
        <div className="modal-overlay">
          <div className="modal">
            <h3>📜 Fraud Service Logs</h3>
            <div className="terminal">
              {logs.map((log, index) => {
                let className = "log-line";

                if (log.includes("DECISION=ALLOW")) {
                  className += " allow";
                } else if (log.includes("DECISION=BLOCK")) {
                  className += " block";
                } else if (log.includes("DECISION=2FA")) {
                  className += " twofa";
                }

                return (
                  <div key={index} className={className}> {log} </div>
                );
              })}
            </div>

            <button className="btn close-btn" onClick={() => setShowModal(false)} >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
