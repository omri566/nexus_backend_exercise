import { Save, X } from "lucide-react";
import { useState } from "react";

const emptyForm = {
  type: "COUPON",
  name: "",
  description: "",
  image_url: "",
  cost_price: "",
  margin_percentage: "",
  value_type: "STRING",
  value: "",
};

export default function ProductForm({ initial, sold, onSubmit, onCancel }) {
  const [form, setForm] = useState(initial ? { ...emptyForm, ...initial, value: "" } : emptyForm);

  const update = (event) => setForm({ ...form, [event.target.name]: event.target.value });
  const submit = (event) => {
    event.preventDefault();
    const payload = { ...form };
    if (initial) {
      delete payload.type;
      if (!payload.value) delete payload.value;
      if (sold) {
        delete payload.cost_price;
        delete payload.margin_percentage;
        delete payload.value_type;
        delete payload.value;
      }
    }
    onSubmit(payload);
  };

  return (
    <form className="product-form" onSubmit={submit}>
      <label>
        Name
        <input name="name" value={form.name} onChange={update} required />
      </label>
      <label>
        Description
        <input name="description" value={form.description} onChange={update} />
      </label>
      <label className="wide">
        Image URL
        <input name="image_url" type="url" value={form.image_url} onChange={update} required />
      </label>
      <label>
        Cost price
        <input
          name="cost_price"
          type="number"
          min="0"
          step="0.01"
          value={form.cost_price}
          onChange={update}
          disabled={sold}
          required
        />
      </label>
      <label>
        Margin %
        <input
          name="margin_percentage"
          type="number"
          min="0"
          step="0.0001"
          value={form.margin_percentage}
          onChange={update}
          disabled={sold}
          required
        />
      </label>
      <label>
        Value type
        <select name="value_type" value={form.value_type} onChange={update} disabled={sold}>
          <option value="STRING">String</option>
          <option value="IMAGE">Image URL</option>
        </select>
      </label>
      <label>
        {initial ? "Replace coupon value" : "Coupon value"}
        <input
          name="value"
          value={form.value}
          onChange={update}
          disabled={sold}
          required={!initial}
          placeholder={initial ? "Leave blank to preserve" : ""}
        />
      </label>
      <div className="form-actions wide">
        {onCancel && (
          <button type="button" className="secondary" onClick={onCancel}>
            <X size={16} /> Cancel
          </button>
        )}
        <button type="submit">
          <Save size={16} /> Save
        </button>
      </div>
    </form>
  );
}
