import { useEffect, useState } from "react";
import { RefreshCw, ShoppingCart } from "lucide-react";
import { customerApi } from "../api";
import PurchaseConfirmation from "./PurchaseConfirmation";

export default function CustomerView() {
  const [products, setProducts] = useState([]);
  const [purchase, setPurchase] = useState(null);
  const [pendingProduct, setPendingProduct] = useState(null);
  const [error, setError] = useState("");

  const load = async () => {
    setError("");
    try {
      setProducts(await customerApi.list());
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const buy = async () => {
    setError("");
    try {
      setPurchase(await customerApi.purchase(pendingProduct.id));
      setPendingProduct(null);
      await load();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <section className="workspace">
      <div className="section-heading">
        <div>
          <h2>Available coupons</h2>
          <p>Purchase at the displayed minimum price.</p>
        </div>
        <button className="icon-button" title="Refresh products" onClick={load}>
          <RefreshCw size={18} />
        </button>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="product-grid">
        {products.map((product) => (
          <article className="product-card" key={product.id}>
            <img src={product.image_url} alt="" />
            <div className="product-body">
              <h3>{product.name}</h3>
              <p>{product.description}</p>
              <div className="product-actions">
                <strong>${Number(product.price).toFixed(2)}</strong>
                <button onClick={() => setPendingProduct(product)}>
                  <ShoppingCart size={16} /> Purchase
                </button>
              </div>
            </div>
          </article>
        ))}
      </div>
      {purchase && (
        <div className="result-panel" role="status">
          <div>
            <span className="eyebrow">Purchase complete</span>
            <h2>${Number(purchase.final_price).toFixed(2)}</h2>
          </div>
          {purchase.value_type === "IMAGE" ? (
            <img className="coupon-value-image" src={purchase.value} alt="Purchased coupon" />
          ) : (
            <code>{purchase.value}</code>
          )}
        </div>
      )}
      {pendingProduct && (
        <PurchaseConfirmation
          product={pendingProduct}
          onConfirm={buy}
          onCancel={() => setPendingProduct(null)}
        />
      )}
    </section>
  );
}
