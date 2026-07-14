import { useEffect, useState } from "react";
import { getHealth, type Message } from "./api";
import "./App.css";

function App() {
  const [status, setStatus] = useState<Message | null>(null);
  const [error, setError] = useState<string | null>(null);

  // useEffect(() => {
  //   getHealth()
  //     .then(setStatus)
  //     .catch(() => setError("Could not reach the backend. Is it running on port 8000?"));
  // }, []);

interface MyButtonProps {
  /** The text to display inside the button */
  title: string;
  /** Whether the button can be interacted with */
  disabled: boolean;
}

  const handleClick = (event: React.MouseEvent<HTMLButtonElement>) => {
    console.log('Button clicked!', event.currentTarget);
    const button = event.currentTarget;
    button.disabled = true;
    getHealth()
      .then(setStatus)
      .catch(() => setError("Could not reach the backend. Is it running on port 8000?"));
  };

function MyButton({ title, disabled }: MyButtonProps) {
  return (
    <button disabled={disabled} onClick={handleClick}>{title}</button>
  );
}

  return (
    <div className="app">
      <h1>FastAPI + React (TypeScript) Starter</h1>
      <p>
        Backend status:{" "}
        {error ? (
          <span className="status-error">{error}</span>
        ) : status ? (
          <span className="status-ok">{status.message}</span>
        ) : (
          "checking..."
        )}
      </p>
      <div>
        <MyButton title="Health check" disabled={false}/>
      </div>
    </div>
  );
}

export default App;
