import { expect, test } from "@playwright/test";

const product = {
  id: "product-id",
  name: "Amazon Coupon",
  description: "Gift card",
  image_url: "https://example.com/product.png",
  price: 100,
};

test("customer purchase requires explicit confirmation", async ({ page }) => {
  let purchaseRequests = 0;

  await page.route("**/api/v1/customer/products", (route) =>
    route.fulfill({ json: [product] }),
  );
  await page.route("**/api/v1/customer/products/product-id/purchase", (route) => {
    purchaseRequests += 1;
    return route.fulfill({
      json: {
        product_id: product.id,
        final_price: product.price,
        value_type: "STRING",
        value: "SECRET",
      },
    });
  });

  await page.goto("/");
  await page.getByRole("button", { name: "Purchase" }).click();

  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await expect(dialog.getByText("$100.00")).toBeVisible();
  expect(purchaseRequests).toBe(0);

  await page.getByRole("button", { name: "Cancel", exact: true }).click();
  await expect(page.getByRole("dialog")).toBeHidden();
  expect(purchaseRequests).toBe(0);

  await page.getByRole("button", { name: "Purchase" }).click();
  await page.getByRole("button", { name: "Confirm purchase" }).click();

  await expect(page.getByText("Purchase complete")).toBeVisible();
  expect(purchaseRequests).toBe(1);
});
