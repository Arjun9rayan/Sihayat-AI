import { useState } from "react";
import "./App.css";

const initialForm = {
  source: "",
  destination: "",
  start_date: "",
  end_date: "",
  travelers: 1,
  budget_inr: 25000,
  travel_class: "3A",
  hotel_category: "3-star",
  interests: ["history", "food", "nature"],
};

const interestOptions = [
  "history",
  "food",
  "nature",
  "adventure",
  "shopping",
  "culture",
  "nightlife",
  "beaches",
];

const trainClasses = [
  { value: "SL", label: "Sleeper" },
  { value: "3A", label: "AC 3 Tier" },
  { value: "2A", label: "AC 2 Tier" },
  { value: "1A", label: "AC First Class" },
  { value: "CC", label: "Chair Car" },
  { value: "EC", label: "Executive Chair Car" },
];

const hotelCategories = [
  { value: "budget", label: "Budget" },
  { value: "3-star", label: "3 Star" },
  { value: "4-star", label: "4 Star" },
  { value: "5-star", label: "5 Star" },
  { value: "luxury", label: "Luxury" },
];

const budgetFields = [
  { key: "train_fare_per_person_one_way", label: "Train fare / person / one way (₹)", placeholder: "e.g. 1500" },
  { key: "hotel_price_per_room_per_night", label: "Hotel / room / night (₹)", placeholder: "e.g. 2500" },
  { key: "hotel_rooms", label: "Number of hotel rooms", placeholder: "e.g. 1", min: 1 },
  { key: "food_cost_per_person_per_day", label: "Food / person / day (₹)", placeholder: "e.g. 500" },
  { key: "local_transport_per_day", label: "Local transport / day (₹)", placeholder: "e.g. 1000" },
  { key: "attraction_cost_per_person", label: "Attractions / person / trip (₹)", placeholder: "e.g. 500" },
];

const displayText = (value) => {
  if (typeof value === "string") return value;

  if (Array.isArray(value)) {
    return value
      .map((item) => displayText(item))
      .filter(Boolean)
      .join("\n\n");
  }

  if (value && typeof value === "object") {
    if (typeof value.text === "string") return value.text;
    if (Array.isArray(value.content)) return displayText(value.content);
    return "";
  }

  return value == null ? "" : String(value);
};

const formatTitle = (key) =>
  key.replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());

function Field({ label, children }) {
  return (
    <div className="field">
      <label>{label}</label>
      {children}
    </div>
  );
}

function App() {
  const [form, setForm] = useState(initialForm);
  const [budgetInputs, setBudgetInputs] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const updateField = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const updateBudget = (field, value) => {
    setBudgetInputs((prev) => ({
      ...prev,
      [field]: value === "" ? undefined : Number(value),
    }));
  };

  const toggleInterest = (interest) => {
    setForm((prev) => ({
      ...prev,
      interests: prev.interests.includes(interest)
        ? prev.interests.filter((item) => item !== interest)
        : [...prev.interests, interest],
    }));
  };

  const generateTrip = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    const cleanBudgetInputs = Object.fromEntries(
      Object.entries(budgetInputs).filter(
        ([, value]) => value !== undefined && value !== null && value !== ""
      )
    );

    try {
      const response = await fetch("http://localhost:8000/api/trips/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          ...form,
          budget_inputs: cleanBudgetInputs,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to generate your trip.");
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message ||
        "Could not connect to Siyahat AI. Check whether the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const breakdown = result?.budget_breakdown;

  return (
    <div className="app">
      <header className="navbar">
        <a className="brand" href="#">
          <span className="brand-icon">✦</span>
          <span>
            Siyahat <span className="brand-highlight">AI</span>
          </span>
        </a>
        <div className="nav-right">
          <span className="status-dot" />
          AI Travel Planner
        </div>
      </header>

      <main className="main-container">
        <section className="hero">
          <span className="eyebrow">Personal AI travel companion</span>
          <h1>
            Your next journey,
            <br />
            <span>intelligently planned.</span>
          </h1>
          <p className="hero-description">
            Tell us where you want to go. Our AI agents research transport,
            hotels and attractions, then build a personalised itinerary.
          </p>
        </section>

        <section className="planner-card">
          <div className="card-heading">
            <div>
              <span className="section-label">Plan your trip</span>
              <h2>Let's create your journey</h2>
            </div>
            <span className="step-indicator">Step 01 · Trip details</span>
          </div>

          <form onSubmit={generateTrip}>
            <div className="form-grid">
              <Field label="From">
                <input
                  type="text"
                  placeholder="e.g. Delhi"
                  value={form.source}
                  onChange={(e) => updateField("source", e.target.value)}
                  minLength={2}
                  required
                />
              </Field>

              <Field label="Destination">
                <input
                  type="text"
                  placeholder="e.g. Pune"
                  value={form.destination}
                  onChange={(e) => updateField("destination", e.target.value)}
                  minLength={2}
                  required
                />
              </Field>

              <Field label="Departure date">
                <input
                  type="date"
                  value={form.start_date}
                  onChange={(e) => updateField("start_date", e.target.value)}
                  required
                />
              </Field>

              <Field label="Return date">
                <input
                  type="date"
                  value={form.end_date}
                  min={form.start_date || undefined}
                  onChange={(e) => updateField("end_date", e.target.value)}
                  required
                />
              </Field>

              <Field label="Travellers">
                <input
                  type="number"
                  min="1"
                  max="20"
                  value={form.travelers}
                  onChange={(e) => updateField("travelers", Number(e.target.value))}
                  required
                />
              </Field>

              <Field label="Total budget (₹)">
                <input
                  type="number"
                  min="1"
                  value={form.budget_inr}
                  onChange={(e) => updateField("budget_inr", Number(e.target.value))}
                  required
                />
              </Field>

              <Field label="Train class">
                <select
                  value={form.travel_class}
                  onChange={(e) => updateField("travel_class", e.target.value)}
                >
                  {trainClasses.map((c) => (
                    <option key={c.value} value={c.value}>
                      {c.label}
                    </option>
                  ))}
                </select>
              </Field>

              <Field label="Hotel category">
                <select
                  value={form.hotel_category}
                  onChange={(e) => updateField("hotel_category", e.target.value)}
                >
                  {hotelCategories.map((c) => (
                    <option key={c.value} value={c.value}>
                      {c.label}
                    </option>
                  ))}
                </select>
              </Field>
            </div>

            <div className="interests-section">
              <span className="section-label">Interests</span>
              <p className="helper-text">Select as many as you like.</p>

              <div className="interest-list">
                {interestOptions.map((interest) => {
                  const selected = form.interests.includes(interest);
                  return (
                    <button
                      type="button"
                      key={interest}
                      aria-pressed={selected}
                      className={`interest-chip ${selected ? "selected" : ""}`}
                      onClick={() => toggleInterest(interest)}
                    >
                      {interest}
                    </button>
                  );
                })}
              </div>
            </div>

            <details className="budget-options">
              <summary>Advanced budget estimates (optional)</summary>
              <p className="helper-text">
                Enter your own price estimates for a more complete budget.
                Leave blank if you don't know them.
              </p>

              <div className="form-grid">
                {budgetFields.map((f) => (
                  <Field key={f.key} label={f.label}>
                    <input
                      type="number"
                      min={f.min ?? 0}
                      placeholder={f.placeholder}
                      onChange={(e) => updateBudget(f.key, e.target.value)}
                    />
                  </Field>
                ))}
              </div>
            </details>

            <button className="generate-button" type="submit" disabled={loading}>
              {loading ? "Your AI agents are working…" : "Generate my trip"}
              {!loading && <span aria-hidden="true">→</span>}
            </button>
          </form>
        </section>

        {loading && (
          <section className="loading-card">
            <div className="loader" />
            <h3>Planning your next adventure</h3>
            <p>
              Train, hotel and itinerary agents are researching your trip.
              This may take a little while.
            </p>
          </section>
        )}

        {error && (
          <div className="error-message">
            <strong>Something went wrong</strong>
            <p>{error}</p>
          </div>
        )}

        {result && (
          <section className="results-section">
            <div className="results-heading">
              <div>
                <span className="section-label">Your personalised plan</span>
                <h2>Your journey is ready</h2>
              </div>
              <span className="success-label">✓ Plan generated</span>
            </div>

            <div className="summary-grid">
              <article className="summary-card">
                <span className="card-icon">🚆</span>
                <h3>Train research</h3>
                <p>{displayText(result.train_summary) || "No train summary available."}</p>
              </article>

              <article className="summary-card">
                <span className="card-icon">🏨</span>
                <h3>Hotel research</h3>
                <p>{displayText(result.hotel_summary) || "No hotel summary available."}</p>
              </article>

              <article className="summary-card">
                <span className="card-icon">🗺️</span>
                <h3>Itinerary research</h3>
                <p>{displayText(result.itinerary_summary) || "No itinerary summary available."}</p>
              </article>
            </div>

            <article className="final-plan">
              <div className="final-plan-heading">
                <span className="section-label">Siyahat AI report</span>
                <h2>Your complete travel plan</h2>
              </div>
              <pre>{result.final_response}</pre>
            </article>

            {breakdown && (
              <article className="budget-result">
                <div className="final-plan-heading">
                  <span className="section-label">Budget calculator</span>
                  <h2>Trip cost breakdown</h2>
                </div>

                <div className="budget-table">
                  {Object.entries(breakdown.breakdown || {}).map(([category, amount]) => (
                    <div className="budget-row" key={category}>
                      <span>{formatTitle(category)}</span>
                      <strong>₹{Number(amount).toLocaleString("en-IN")}</strong>
                    </div>
                  ))}
                  <div className="budget-row budget-total">
                    <span>Known subtotal</span>
                    <strong>
                      ₹{Number(breakdown.known_subtotal_inr || 0).toLocaleString("en-IN")}
                    </strong>
                  </div>
                </div>

                <p className="budget-status">
                  Budget status: <strong>{breakdown.status}</strong>
                </p>

                {!breakdown.is_complete && (
                  <p className="budget-note">
                    Some price information is missing. The total and remaining
                    budget cannot yet be calculated.
                  </p>
                )}

                <p className="disclaimer">
                  Figures are based on your estimates, not verified live booking prices.
                </p>
              </article>
            )}
          </section>
        )}

        <footer>
          <p>Siyahat AI · Powered by LangGraph, MCP and Gemini</p>
          <p>Plan smarter. Travel better.</p>
        </footer>
      </main>
    </div>
  );
}

export default App;