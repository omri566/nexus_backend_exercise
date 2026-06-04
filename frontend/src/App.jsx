import { useState } from "react";
import { Shield, ShoppingBag } from "lucide-react";
import AdminView from "./components/AdminView";
import CustomerView from "./components/CustomerView";

export default function App() {
  const [mode, setMode] = useState("customer");

  return (
    <main>
      <header className="topbar">
        <div>
          <span className="eyebrow">Nexus exercise</span>
          <h1>Coupon Marketplace</h1>
        </div>
        <nav className="segmented" aria-label="Application mode">
          <button
            className={mode === "customer" ? "active" : ""}
            onClick={() => setMode("customer")}
          >
            <ShoppingBag size={16} /> Customer
          </button>
          <button className={mode === "admin" ? "active" : ""} onClick={() => setMode("admin")}>
            <Shield size={16} /> Admin
          </button>
        </nav>
      </header>
      {mode === "customer" ? <CustomerView /> : <AdminView />}
    </main>
  );
}
