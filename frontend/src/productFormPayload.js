const editableFields = [
  "type",
  "name",
  "description",
  "image_url",
  "cost_price",
  "margin_percentage",
  "value_type",
  "value",
];

const protectedSoldFields = ["cost_price", "margin_percentage", "value_type", "value"];

export const emptyProductForm = {
  type: "COUPON",
  name: "",
  description: "",
  image_url: "",
  cost_price: "",
  margin_percentage: "",
  value_type: "STRING",
  value: "",
};

export function createProductFormState(initial) {
  if (!initial) return { ...emptyProductForm };

  return editableFields.reduce(
    (form, field) => {
      if (field in initial && field !== "value") form[field] = initial[field];
      return form;
    },
    { ...emptyProductForm },
  );
}

export function buildProductPayload(form, { editing, sold }) {
  const payload = editableFields.reduce((result, field) => {
    if (field in form) result[field] = form[field];
    return result;
  }, {});

  if (!editing) return payload;

  delete payload.type;
  if (!payload.value) delete payload.value;
  if (sold) {
    protectedSoldFields.forEach((field) => delete payload[field]);
  }
  return payload;
}
