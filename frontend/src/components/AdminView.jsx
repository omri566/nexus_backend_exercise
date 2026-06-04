import { Edit3, KeyRound, RefreshCw, Trash2 } from "lucide-react";
import { useState } from "react";
import { adminApi } from "../api";
import ProductForm from "./ProductForm";

export default function AdminView() {
  const [token, setToken] = useState("");
  const [products, setProducts] = useState([]);
  const [editing, setEditing] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    setError("");
    try {
      setProducts(await adminApi.list(token));
    } catch (err) {
      setError(err.message);
    }
  };

  const create = async (payload) => {
    try {
      await adminApi.create(token, payload);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const update = async (payload) => {
    try {
      await adminApi.update(token, editing.id, payload);
      setEditing(null);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  const remove = async (id) => {
    try {
      await adminApi.remove(token, id);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="workspace">
      <div className="token-bar">
        <KeyRound size={18} />
        <input
          type="password"
          value={token}
          onChange={(event) => setToken(event.target.value)}
          placeholder="Admin bearer token"
        />
        <button onClick={load}>Connect</button>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="admin-layout">
        <section>
          <div className="section-heading">
            <div>
              <h2>{editing ? "Edit coupon" : "Create coupon"}</h2>
              <p>Coupon secrets are write-only and never shown by the API.</p>
            </div>
          </div>
          <ProductForm
            key={editing?.id || "create"}
            initial={editing}
            sold={Boolean(editing?.sold_at)}
            onSubmit={editing ? update : create}
            onCancel={editing ? () => setEditing(null) : null}
          />
        </section>
        <section>
          <div className="section-heading">
            <h2>Inventory</h2>
            <button className="icon-button" title="Refresh inventory" onClick={load}>
              <RefreshCw size={18} />
            </button>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Minimum</th>
                  <th>Status</th>
                  <th aria-label="Actions" />
                </tr>
              </thead>
              <tbody>
                {products.map((product) => (
                  <tr key={product.id}>
                    <td>
                      <strong>{product.name}</strong>
                      <small>{product.value_type}</small>
                    </td>
                    <td>${Number(product.minimum_sell_price).toFixed(2)}</td>
                    <td>
                      <span className={`status ${product.sold_at ? "sold" : "available"}`}>
                        {product.sold_at ? "Sold" : "Available"}
                      </span>
                    </td>
                    <td className="row-actions">
                      <button title="Edit product" onClick={() => setEditing(product)}>
                        <Edit3 size={16} />
                      </button>
                      <button
                        title="Delete product"
                        disabled={Boolean(product.sold_at)}
                        onClick={() => remove(product.id)}
                      >
                        <Trash2 size={16} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </section>
  );
}
