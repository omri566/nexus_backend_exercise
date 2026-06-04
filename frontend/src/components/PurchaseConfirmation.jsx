import { ShoppingCart, X } from "lucide-react";

export default function PurchaseConfirmation({ product, onConfirm, onCancel }) {
  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={onCancel}>
      <section
        aria-labelledby="purchase-confirmation-title"
        aria-modal="true"
        className="confirmation-dialog"
        role="dialog"
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="dialog-heading">
          <div>
            <span className="eyebrow">Confirm purchase</span>
            <h2 id="purchase-confirmation-title">{product.name}</h2>
          </div>
          <button className="icon-button" title="Cancel purchase" onClick={onCancel}>
            <X size={18} />
          </button>
        </div>
        <p>{product.description}</p>
        <div className="confirmation-price">
          <span>Final price</span>
          <strong>${Number(product.price).toFixed(2)}</strong>
        </div>
        <div className="dialog-actions">
          <button className="secondary" onClick={onCancel}>
            Cancel
          </button>
          <button onClick={onConfirm}>
            <ShoppingCart size={16} /> Confirm purchase
          </button>
        </div>
      </section>
    </div>
  );
}
