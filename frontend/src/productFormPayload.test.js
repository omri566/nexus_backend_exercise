import assert from "node:assert/strict";
import test from "node:test";

import { buildProductPayload, createProductFormState } from "./productFormPayload.js";

const adminProduct = {
  id: "product-id",
  type: "COUPON",
  name: "Amazon Coupon",
  description: "Gift card",
  image_url: "https://example.com/original.png",
  cost_price: 80,
  margin_percentage: 25,
  minimum_sell_price: 100,
  value_type: "STRING",
  has_value: true,
  sold_at: null,
  created_at: "2026-06-04T00:00:00Z",
  updated_at: "2026-06-04T00:00:00Z",
};

test("existing coupon edit sends only writable fields", () => {
  const form = createProductFormState(adminProduct);
  form.image_url = "https://example.com/replacement.png";

  const payload = buildProductPayload(form, { editing: true, sold: false });

  assert.deepEqual(payload, {
    name: "Amazon Coupon",
    description: "Gift card",
    image_url: "https://example.com/replacement.png",
    cost_price: 80,
    margin_percentage: 25,
    value_type: "STRING",
  });
});

test("sold coupon edit keeps image URL but removes protected fields", () => {
  const form = createProductFormState({ ...adminProduct, sold_at: "2026-06-04T00:00:00Z" });
  form.image_url = "https://example.com/replacement.png";

  const payload = buildProductPayload(form, { editing: true, sold: true });

  assert.deepEqual(payload, {
    name: "Amazon Coupon",
    description: "Gift card",
    image_url: "https://example.com/replacement.png",
  });
});
