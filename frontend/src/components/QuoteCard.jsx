import { useState, useEffect } from "react";
import client from "../api/client";

export default function QuoteCard() {
  const [quote, setQuote] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchQuote = async () => {
      try {
        const response = await client.get("/integrations/tips/");
        setQuote(response.data);
      } catch (err) {
        setQuote({
          quote: "Stay focused and keep going!",
          author: "System",
        });
      } finally {
        setLoading(false);
      }
    };

    fetchQuote();
  }, []);

  if (loading) {
    return (
      <div className="quote-card">
        <div className="quote-label">💡 Productivity Tip</div>
        <div className="quote-text" style={{ color: "var(--color-text-muted)" }}>
          Loading inspiration...
        </div>
      </div>
    );
  }

  return (
    <div className="quote-card" id="quote-card">
      <div className="quote-label">💡 Productivity Tip</div>
      <div className="quote-text">{quote?.quote}</div>
      <div className="quote-author">— {quote?.author}</div>
    </div>
  );
}
