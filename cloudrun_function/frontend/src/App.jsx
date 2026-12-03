// Placeholder. The original React frontend was written by J (teammate)
// and has been removed from this public repository.
import { API_URL } from "./config";

export default function App() {
    return (
        <main style={{ fontFamily: "sans-serif", padding: "2rem" }}>
            <h1>Aussie EcoLens</h1>
            <p>Frontend implementation omitted from this repository.</p>
            <p>API: {API_URL || "(VITE_API_URL not set)"}</p>
        </main>
    );
}
